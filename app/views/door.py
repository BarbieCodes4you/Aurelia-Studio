"""Door check-in on the day: a phone-sized guest list the hosts, or helpers they trust with a private link,
use to tick guests off as they arrive (walk-ins included), and QR entry passes that open a guest's
check-in card when a phone camera scans them.

Who may check guests in: someone signed in who manages the event, or anyone who opened the hosts'
current door link on that phone (it leaves a cookie, so a scanned pass knows them). Helpers see names,
party sizes and tables only: never emails, phone numbers or answers. A new link, or turning it off,
locks out every phone that had the old one."""
from __future__ import annotations

import hmac
import secrets
from datetime import datetime, timedelta

from .. import auth, catalog, config, db, events
from ..icons import i
from ..services import qr
from ..web import HTTPError, Response, asset, esc, json_response, redirect, router
from .forms import Form, csrf, fmt_date, fmt_time
from .layout import brand, head, toasts
from .shell import locked_panel, organiser_page, page_head

DOOR_COOKIE = "aurelia_door_"          # + event id; holds the door key the helper opened
DOOR_COOKIE_AGE = 3 * 24 * 3600
STATUS_NOTE = {"pending": "No reply yet", "declined": "Declined"}


# --- who may use the door ---------------------------------------------------------------------
def door_open(ev) -> bool:
    return ev["status"] not in ("suspended", "archived") and catalog.has_feature(ev, "guest_management")


def key_ok(ev, key: str) -> bool:
    real = events.door_key(ev)
    return bool(real) and bool(key) and hmac.compare_digest(str(key), real)


def access(req, ev) -> str:
    """'organiser', 'helper' (opened the current door link on this device) or '' for anyone else."""
    if ev is None or not door_open(ev):
        return ""
    if auth.can_manage_event(req.user, ev):
        return "organiser"
    if key_ok(ev, req.cookies.get(DOOR_COOKIE + str(ev["id"]), "")):
        return "helper"
    return ""


def organiser_root(ev) -> str:
    return f"/dashboard/events/{ev['uid']}/door"


def helper_root(ev) -> str:
    return f"/events/{ev['slug']}/door/{events.door_key(ev)}"


def _helper_event(slug: str, key: str):
    ev = events.by_slug(slug)
    if ev is None or not door_open(ev) or not key_ok(ev, key):
        raise HTTPError(404, "This door link isn't active. Ask the hosts for the current link.")
    return ev


# --- data ---------------------------------------------------------------------------------------
def counts(event_id: int) -> dict:
    r = db.one("""SELECT SUM(status = 'attending' OR checked_in_at IS NOT NULL) AS parties,
                         SUM(checked_in_at IS NOT NULL) AS parties_here,
                         SUM(status = 'attending' AND checked_in_at IS NULL) AS to_arrive,
                         SUM(CASE WHEN status = 'attending' OR checked_in_at IS NOT NULL
                                  THEN 1 + plus_ones + children ELSE 0 END) AS people,
                         SUM(CASE WHEN checked_in_at IS NOT NULL THEN 1 + plus_ones + children ELSE 0 END) AS here
                  FROM guests WHERE event_id = ?""", (event_id,))
    return {k: int(r[k] or 0) for k in ("parties", "parties_here", "to_arrive", "people", "here")}


def _rows(event_id: int):
    return db.q("""SELECT g.*, t.name AS table_name FROM guests g
                   LEFT JOIN seat_assignments a ON a.guest_id = g.id LEFT JOIN seating_tables t ON t.id = a.table_id
                   WHERE g.event_id = ? ORDER BY g.first_name COLLATE NOCASE, g.last_name COLLATE NOCASE""", (event_id,))


def _one(event_id: int, gid: int):
    g = db.one("""SELECT g.*, t.name AS table_name FROM guests g
                  LEFT JOIN seat_assignments a ON a.guest_id = g.id LEFT JOIN seating_tables t ON t.id = a.table_id
                  WHERE g.event_id = ? AND g.id = ?""", (event_id, gid))
    if g is None:
        raise HTTPError(404)
    return g


def hhmm(iso: str) -> str:
    """UTC timestamp → '18:42' in South African time."""
    try:
        return (datetime.fromisoformat(iso) + timedelta(hours=2)).strftime("%H:%M")
    except (TypeError, ValueError):
        return ""


def table_text(name: str) -> str:
    if not name:
        return ""
    return name if "table" in name.lower() else f"Table: {name}"


def set_here(g, here: bool) -> str:
    """Check a guest in (keeping the first arrival time) or out. Returns the stored time or ""."""
    if here:
        when = g["checked_in_at"] or db.now()
        db.run("UPDATE guests SET checked_in_at = COALESCE(checked_in_at, ?), updated_at = ? WHERE id = ?",
               (when, db.now(), g["id"]))
        return when
    db.run("UPDATE guests SET checked_in_at = NULL, updated_at = ? WHERE id = ?", (db.now(), g["id"]))
    return ""


# --- the page -----------------------------------------------------------------------------------
def tool_page(req, title: str, body: str, ev, back: str = "", status: int = 200) -> Response:
    """A full-screen tool for a phone at the door: no dashboard menu, nothing to wander off to."""
    sub = " · ".join(x for x in (fmt_date(ev.get("event_date"), False), fmt_time(ev.get("start_time"))) if x)
    back_link = (f'<a class="btn btn--ghost btn--sm" href="{esc(back)}">{i("arrow-left")}Dashboard</a>' if back else "")
    html = (head(title, "", '<meta name="referrer" content="no-referrer">', True)
            + f'<body class="tool-body"><meta name="csrf" content="{esc(req.csrf)}">'
            f'<header class="tool-bar">{brand("/", "t")}<div class="tool-bar__title"><b>{esc(ev["name"])}</b>'
            f'<span>{esc(sub)}</span></div>{back_link}</header>'
            f'<main id="main" class="tool">{body}</main>{toasts(req)}'
            f'<script src="{asset("js/app.js")}" defer></script></body></html>')
    r = Response(html, status=status)
    r.header("Cache-Control", "no-store")
    r.header("X-Robots-Tag", "noindex, nofollow")
    return r


def row_html(req, root: str, g) -> str:
    here = bool(g["checked_in_at"])
    name = events.guest_name(g)
    n = events.party_size(g)
    meta = [f"Party of {n}" if n > 1 else "1 person"]
    if table_text(g["table_name"] or ""):
        meta.append(table_text(g["table_name"]))
    meta_html = " · ".join(f'<span class="nowrap">{esc(m)}</span>' for m in meta)   # a table name never splits
    note = STATUS_NOTE.get(g["status"], "")
    if g["source"] == "door":
        note = "Walk-in"
    tags = '<span class="pill pill--gold pill--plain">VIP</span>' if g["is_vip"] else ""
    if note:
        tags += f'<span class="door-row__note">{esc(note)}</span>'
    search = " ".join(x for x in (name, g["family_group"], g["category"], g["table_name"] or "") if x).lower()
    action = f"{root}/{g['id']}"
    return (f'<li class="door-row" data-id="{g["id"]}" data-here="{1 if here else 0}" '
            f'data-going="{1 if g["status"] == "attending" else 0}" data-search="{esc(search)}">'
            f'<div class="door-row__who"><b>{esc(name)}</b>{tags}'
            f'<span class="door-row__meta">{meta_html}</span></div>'
            f'<form class="door-row__out" method="post" action="{esc(action)}">{csrf(req)}'
            f'<input type="hidden" name="action" value="in">'
            f'<button class="btn btn--primary" type="submit" aria-label="Check in {esc(name)}">{i("check")}Check in</button></form>'
            f'<form class="door-row__in" method="post" action="{esc(action)}">{csrf(req)}'
            f'<input type="hidden" name="action" value="out">'
            f'<span class="door-row__time">{i("check")}Here <time data-door-time>{esc(hhmm(g["checked_in_at"]) if here else "")}</time></span>'
            f'<button class="btn btn--ghost btn--sm" type="submit" aria-label="Undo check-in for {esc(name)}">Undo</button></form></li>')


def door_body(req, ev, root: str, who: str) -> str:
    c = counts(ev["id"])
    rows = _rows(ev["id"])
    share = (c["here"] / c["people"]) if c["people"] else 0
    tally = (f'<section class="door-tally" aria-live="polite"><p class="door-tally__big"><b data-door-here>{c["here"]}</b>'
             f'<span>of <b data-door-people>{c["people"]}</b> guests here</span></p>'
             f'<div class="door-tally__bar" aria-hidden="true"><i data-door-bar style="--p:{share:.4f}"></i></div>'
             f'<p class="small muted"><span data-door-parties-here>{c["parties_here"]}</span> of '
             f'<span data-door-parties>{c["parties"]}</span> invitations checked in</p></section>')
    search = ('<div class="door-find"><label class="sr-only" for="door-q">Find a guest</label>'
              f'{i("search")}<input class="input" id="door-q" type="search" placeholder="Find a guest: name, family or table" '
              'autocomplete="off" autocapitalize="words" spellcheck="false" data-door-search></div>'
              '<div class="door-filters" role="group" aria-label="Show">'
              '<button class="chip" type="button" data-door-filter="all" aria-pressed="true">Everyone</button>'
              f'<button class="chip" type="button" data-door-filter="out" aria-pressed="false">To arrive <b data-door-to-arrive>{c["to_arrive"]}</b></button>'
              f'<button class="chip" type="button" data-door-filter="in" aria-pressed="false">Here <b data-door-parties-here>{c["parties_here"]}</b></button></div>')
    if rows:
        listing = (f'<ul class="door-list" data-door-list>{"".join(row_html(req, root, g) for g in rows)}</ul>'
                   '<p class="door-none" data-door-none hidden>No guest matches that name. If they should be here, '
                   'add them below.</p>')
    else:
        listing = ('<div class="empty"><p>No guests on the list yet. Guests who RSVP, and anyone you add below, '
                   'appear here.</p></div>')
    walk_in = (f'<details class="door-walkin box"><summary>{i("plus")}Someone who isn\'t on the list</summary>'
               f'<form class="form" method="post" action="{esc(root)}/walk-in">{csrf(req)}'
               '<div class="form-row form-row--2">'
               '<div class="field"><label for="w-first">First name</label><input class="input" id="w-first" name="first_name" maxlength="80" required autocomplete="off"></div>'
               '<div class="field"><label for="w-last">Surname</label><input class="input" id="w-last" name="last_name" maxlength="80" autocomplete="off"></div></div>'
               '<div class="field"><label for="w-n">People with them, counting themselves</label>'
               '<select class="select" id="w-n" name="people">'
               + "".join(f'<option value="{n}">{n}</option>' for n in range(1, 11)) +
               '</select></div><button class="btn btn--primary" type="submit">Add and check in</button>'
               '<p class="small muted">They\'re added to the guest list as a walk-in.</p></form></details>')
    data = (f'<div class="door" data-door data-door-root="{esc(root)}" data-door-total="{len(rows)}">'
            f'<p class="door-stale" data-door-stale hidden>New guests were added at the door. '
            f'<a href="{esc(root)}">Refresh the list</a></p>')
    setup = setup_panel(req, ev, req.arg("setup") == "1") if who == "organiser" else ""
    return setup + data + tally + search + listing + walk_in + "</div>"


def setup_panel(req, ev, opened: bool = False) -> str:
    """Helpers' link and entry passes, folded away above the list once they're set up."""
    base = organiser_root(ev)
    url = events.door_url(ev)
    gs = ev.get("guest_settings") or {}
    if url:
        wa = "https://wa.me/?text=" + _q(f"Door list for {ev['name']}: {url}")
        code = qr.svg(url, size=148).replace('aria-label="QR code"', 'aria-label="QR code for the helpers\' door link"')
        helpers = (f'<p>Anyone with this link can open the list on their phone and tick guests off. They see names, '
                   f'party sizes and tables only: no emails, phone numbers or answers.</p>'
                   f'<div class="door-link"><input class="input mono" readonly value="{esc(url)}" aria-label="Door link" id="door-link">'
                   f'<button class="btn btn--secondary btn--sm" type="button" data-copy-target="#door-link" data-copied="Door link copied">{i("copy")}Copy</button>'
                   f'<a class="btn btn--secondary btn--sm" href="{esc(wa)}" target="_blank" rel="noopener">{i("chat")}WhatsApp</a></div>'
                   f'<div class="door-link__qr">{code}<p class="small muted">Or let a helper scan this with their phone\'s camera.</p></div>'
                   f'<div class="btn-row"><form method="post" action="{base}/settings" data-confirm="Make a new link? Phones with the old link stop working.">{csrf(req)}'
                   f'<input type="hidden" name="action" value="link_new"><button class="btn btn--ghost btn--sm" type="submit">Make a new link</button></form>'
                   f'<form method="post" action="{base}/settings">{csrf(req)}<input type="hidden" name="action" value="link_off">'
                   f'<button class="btn btn--ghost btn--sm" type="submit">Turn the link off</button></form></div>')
    else:
        helpers = (f'<p>Someone else welcoming guests? Give them a private link to this list. It works on any phone, '
                   f'with no account, until you turn it off.</p>'
                   f'<form method="post" action="{base}/settings">{csrf(req)}<input type="hidden" name="action" value="link_on">'
                   f'<button class="btn btn--secondary" type="submit">{i("link")}Create a helper link</button></form>')
    on = bool(gs.get("entry_passes"))
    passes = (f'<p>{"On: guests" if on else "Guests"} who say yes {"get" if on else "can get"} a QR entry pass on their invitation '
              f'and in their confirmation email. Scan a pass with your phone\'s camera to check the guest in with one tap. '
              f'Helpers can too, once they\'ve opened the door link on their phone.</p>'
              f'<form method="post" action="{base}/settings">{csrf(req)}'
              f'<input type="hidden" name="action" value="{"passes_off" if on else "passes_on"}">'
              f'<button class="btn {"btn--ghost" if on else "btn--secondary"}" type="submit">'
              f'{"Turn entry passes off" if on else "Turn on entry passes"}</button></form>')
    status = " · ".join(("Helper link on" if url else "No helper link", "Entry passes on" if on else "Entry passes off"))
    is_open = " open" if (opened or not (url or on)) else ""
    return (f'<details class="door-setup box"{is_open}><summary><span>{i("settings")}Helpers and entry passes</span>'
            f'<span class="small muted">{status}</span></summary>'
            f'<h2>{i("users")}Helpers at the door</h2>{helpers}'
            f'<h2>{i("check")}Entry passes</h2>{passes}</details>')


def _q(s: str) -> str:
    from urllib.parse import quote
    return quote(s)


def door_page(req, ev, root: str, who: str, back: str = "") -> Response:
    return tool_page(req, f"Door check-in · {ev['name']}", door_body(req, ev, root, who), ev, back)


def toggle(req, ev, root: str, gid: int):
    g = _one(ev["id"], gid)
    want = req.get("action")
    if want not in ("in", "out"):
        want = "out" if g["checked_in_at"] else "in"
    when = set_here(g, want == "in")
    name = events.guest_name(g)
    if req.wants_json:
        return json_response({"ok": True, "id": g["id"], "here": bool(when), "time": hhmm(when) if when else "",
                              "counts": counts(ev["id"]),
                              "message": f"{name} checked in." if when else f"{name} is no longer checked in."})
    req.flash("success", f"{name} checked in." if when else f"{name} is no longer checked in.")
    return redirect(root)


def state(ev):
    here = {str(r["id"]): hhmm(r["checked_in_at"]) for r in
            db.q("SELECT id, checked_in_at FROM guests WHERE event_id = ? AND checked_in_at IS NOT NULL", (ev["id"],))}
    total = db.val("SELECT COUNT(*) FROM guests WHERE event_id = ?", (ev["id"],), 0)
    r = json_response({"counts": counts(ev["id"]), "here": here, "total": total})
    r.header("Cache-Control", "no-store")
    return r


def walk_in(req, ev, root: str, who: str):
    if auth.rate_limited(f"walkin:{ev['id']}", 60, 600):
        raise HTTPError(429, "That's a lot of walk-ins at once. Please wait a few minutes.")
    f = Form(req)
    first = f.text("first_name", "First name", required=True, max=80)
    last = f.text("last_name", "Surname", max=80)
    try:
        people = max(1, min(10, int(req.get("people") or 1)))
    except ValueError:
        people = 1
    if not f.ok:
        req.flash("error", next(iter(f.errors.values())))
        return redirect(root)
    now = db.now()
    gid = db.insert("guests", {
        "event_id": ev["id"], "token": events.new_guest_token(), "first_name": first, "last_name": last,
        "status": "attending", "plus_ones_allowed": people - 1, "plus_ones": people - 1, "source": "door",
        "notes": "Added at the door", "checked_in_at": now, "created_at": now, "updated_at": now})
    auth.audit(req.user["id"] if req.user else None, "door.walk_in", f"event:{ev['id']}",
               guest_id=gid, via=who)
    name = f"{first} {last}".strip()
    req.flash("success", f"{name} added and checked in." if people == 1 else f"{name} and {people - 1} more added and checked in.")
    return redirect(root)


# --- organiser routes -----------------------------------------------------------------------------
def _organiser_event(req, uid: str):
    return events.parse(auth.event_for(req, uid))


@router.get("/dashboard/events/<uid>/door")
def organiser_door(req, uid):
    ev = _organiser_event(req, uid)
    if not door_open(ev):
        body = page_head("Door check-in") + locked_panel(ev, "guest_management", "Door check-in")
        return organiser_page(req, ev, "Door check-in", body, "/guests")
    return door_page(req, ev, organiser_root(ev), "organiser", back=f"/dashboard/events/{ev['uid']}/guests")


@router.get("/dashboard/events/<uid>/door/state")
def organiser_state(req, uid):
    ev = _organiser_event(req, uid)
    if not door_open(ev):
        raise HTTPError(403)
    return state(ev)


@router.post("/dashboard/events/<uid>/door/<int:gid>")
def organiser_toggle(req, uid, gid):
    ev = _organiser_event(req, uid)
    if not door_open(ev):
        raise HTTPError(403, "Door check-in isn't included in this event's package.")
    return toggle(req, ev, organiser_root(ev), gid)


@router.post("/dashboard/events/<uid>/door/walk-in")
def organiser_walk_in(req, uid):
    ev = _organiser_event(req, uid)
    if not door_open(ev):
        raise HTTPError(403, "Door check-in isn't included in this event's package.")
    return walk_in(req, ev, organiser_root(ev), "organiser")


@router.post("/dashboard/events/<uid>/door/settings")
def organiser_settings(req, uid):
    ev = _organiser_event(req, uid)
    if not door_open(ev):
        raise HTTPError(403, "Door check-in isn't included in this event's package.")
    gs = dict(ev.get("guest_settings") or {})
    action = req.get("action")
    msg = {
        "link_on": "Helper link ready. Share it with the people at the door.",
        "link_new": "New helper link made. The old one no longer works.",
        "link_off": "Helper link turned off. Phones that had it can no longer open the list.",
        "passes_on": "Entry passes are on. Guests who say yes will see theirs on their invitation.",
        "passes_off": "Entry passes are off.",
    }.get(action)
    if msg is None:
        raise HTTPError(400)
    if action in ("link_on", "link_new"):
        gs["door_key"] = secrets.token_urlsafe(16)
    elif action == "link_off":
        gs.pop("door_key", None)
    else:
        gs["entry_passes"] = action == "passes_on"
    events.save_json(ev["id"], "guest_settings", gs)
    auth.audit(req.user["id"], f"door.{action}", f"event:{ev['id']}")
    req.flash("success", msg)
    return redirect(organiser_root(ev) + "?setup=1")


# --- helper routes (the hosts' private door link) ---------------------------------------------------
@router.get("/events/<slug:slug>/door/<key>")
def helper_door(req, slug, key):
    ev = _helper_event(slug, key)
    r = door_page(req, ev, helper_root(ev), "helper")
    r.set_cookie(DOOR_COOKIE + str(ev["id"]), key, max_age=DOOR_COOKIE_AGE)
    return r


@router.get("/events/<slug:slug>/door/<key>/state")
def helper_state(req, slug, key):
    return state(_helper_event(slug, key))


@router.post("/events/<slug:slug>/door/<key>/<int:gid>")
def helper_toggle(req, slug, key, gid):
    ev = _helper_event(slug, key)
    return toggle(req, ev, helper_root(ev), gid)


@router.post("/events/<slug:slug>/door/<key>/walk-in")
def helper_walk_in(req, slug, key):
    ev = _helper_event(slug, key)
    return walk_in(req, ev, helper_root(ev), "helper")


# --- a scanned entry pass ---------------------------------------------------------------------------
@router.route("/c/<code>", methods=("GET", "POST"))
def scan(req, code):
    g = events.guest_by_pass(code)
    ev = events.by_id(g["event_id"]) if g is not None else None
    if ev is None:
        raise HTTPError(404, "This entry pass isn't valid.")
    who = access(req, ev)
    if not who:
        # a guest, or anyone else, who scanned a pass: say what it is and show nothing personal
        from .public_event import simple_page
        return simple_page(ev, "Entry pass", f'<h1>Entry pass</h1><p>This is an entry pass for <b>{esc(ev["name"])}</b>. '
                                             f'Show it at the door and the hosts\' team will welcome you in.</p>')
    if req.method == "POST":
        here = req.get("action") != "out"
        set_here(g, here)
        return redirect(f"/c/{code}" + ("?ok=1" if here else ""))
    g = _one(ev["id"], g["id"])
    name = events.guest_name(g)
    n = events.party_size(g)
    facts = [f"Party of {n}" if n > 1 else "1 person"]
    if table_text(g["table_name"] or ""):
        facts.append(table_text(g["table_name"]))
    note = STATUS_NOTE.get(g["status"], "")
    note_html = f'<p class="scan__note">{i("info")}{esc(note)}: they\'re not on the yes list. Check with the hosts if unsure.</p>' if note else ""
    if g["checked_in_at"] and req.arg("ok") == "1":
        state_html = (f'<p class="scan__state scan__state--ok">{i("check")}Welcome in! Checked in at {esc(hhmm(g["checked_in_at"]))}.</p>'
                      f'<form method="post">{csrf(req)}<input type="hidden" name="action" value="out">'
                      f'<button class="btn btn--ghost btn--sm" type="submit">Undo</button></form>')
    elif g["checked_in_at"]:
        state_html = (f'<p class="scan__state scan__state--warn">{i("alert")}Already checked in at {esc(hhmm(g["checked_in_at"]))}. '
                      f'If that wasn\'t this guest, the pass may have been shared.</p>'
                      f'<form method="post">{csrf(req)}<input type="hidden" name="action" value="out">'
                      f'<button class="btn btn--ghost btn--sm" type="submit">Undo the check-in</button></form>')
    else:
        state_html = (f'<form method="post">{csrf(req)}<input type="hidden" name="action" value="in">'
                      f'<button class="btn btn--primary btn--lg btn--block" type="submit">{i("check")}Check in {esc(g["first_name"])}</button></form>')
    door = organiser_root(ev) if who == "organiser" else helper_root(ev)
    body = (f'<section class="scan box"><p class="mono small muted">Entry pass</p><h1 class="scan__name">{esc(name)}</h1>'
            f'<p class="scan__facts">{esc(" · ".join(facts))}</p>{note_html}{state_html}</section>'
            f'<p class="scan__next small muted">Point your camera at the next pass, or '
            f'<a class="text-link" href="{esc(door)}">open the door list</a>.</p>')
    return tool_page(req, f"{name} · Entry pass", body, ev, back=f"/dashboard/events/{ev['uid']}/guests" if who == "organiser" else "")


# --- the guest's own pass -------------------------------------------------------------------------
def pass_guest(req, slug: str, token: str):
    """(event, guest) when this guest has an entry pass to show; None when they don't (yet)."""
    from .public_event import is_available
    ev = events.by_slug(slug)
    if ev is None:
        raise HTTPError(404)
    g = db.one("SELECT * FROM guests WHERE token = ? AND event_id = ?", (token, ev["id"]))
    if g is None:
        raise HTTPError(404)
    live = is_available(ev)
    if not live and not auth.can_manage_event(req.user, ev):
        raise HTTPError(404)
    if g["status"] != "attending" or not events.entry_passes_on(ev, public=live):
        return ev, g, False
    return ev, g, True


@router.get("/events/<slug:slug>/i/<token>/pass")
def guest_pass(req, slug, token):
    from .public_event import simple_page
    ev, g, ok = pass_guest(req, slug, token)
    invite = f"/events/{ev['slug']}/i/{g['token']}"
    if not ok:
        return redirect(invite + "#rsvp")
    name = events.guest_name(g)
    code = qr.svg(events.pass_scan_url(g), size=260).replace(
        'aria-label="QR code"', f'aria-label="Entry pass QR code for {esc(name)}"')
    when = " · ".join(x for x in (fmt_date(ev.get("event_date")), " – ".join(
        x for x in (fmt_time(ev.get("start_time")), fmt_time(ev.get("end_time"))) if x)) if x)
    venue = (ev.get("venue") or {}).get("name") or ""
    body = (f'<div class="ev-ticket"><p class="ev-kicker">Entry pass</p><h1>{esc(ev["name"])}</h1>'
            + (f'<p class="ev-ticket__when">{esc(when)}</p>' if when else "")
            + (f'<p class="ev-ticket__where">{esc(venue)}</p>' if venue else "")
            + f'<div class="ev-ticket__qr">{code}</div>'
            f'<p class="ev-ticket__name"><b>{esc(name)}</b><span>Admits {events.party_size(g)}</span></p>'
            f'<p class="ev-small">Show this at the door. A screenshot works too if the signal is weak. '
            f'Please keep it to yourself: it\'s your personal pass.</p>'
            f'<p><a class="ev-btn ev-btn--ghost" href="{esc(invite)}">Back to the invitation</a></p></div>')
    r = simple_page(ev, f"Entry pass · {ev['name']}", body)
    r.header("Cache-Control", "no-store")
    return r


@router.get("/events/<slug:slug>/i/<token>/pass.png")
def guest_pass_png(req, slug, token):
    ev, g, ok = pass_guest(req, slug, token)
    if not ok:
        raise HTTPError(404)
    r = Response(qr.png(events.pass_scan_url(g), scale=8), content_type="image/png")
    r.header("Cache-Control", "private, max-age=3600")
    return r


def email_block(ev, g) -> str:
    """The entry pass in a guest's RSVP confirmation (HTML; the plain-text copy keeps the words)."""
    if g["status"] != "attending" or not events.entry_passes_on(ev):
        return ""
    src = f"{config.BASE_URL}/events/{ev['slug']}/i/{g['token']}/pass.png"
    return ("<table role='presentation' cellpadding='0' cellspacing='0' style='margin:0 0 18px'><tr>"
            f"<td style='padding:0 16px 0 0;vertical-align:top'><img src='{esc(src)}' width='132' height='132' "
            "alt='Your entry pass QR code' style='display:block;border:0;border-radius:8px'></td>"
            "<td style='vertical-align:middle'><b>Your entry pass</b><br>Show this QR code at the door and you'll be "
            "welcomed straight in. It's also on your invitation page.</td></tr></table>")
