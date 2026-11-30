"""Products sold alongside event websites: camera-cover phone sleeves, lens stickers, QR table tags, guest
wristbands, name tags and an unplugged-ceremony sign.

Prices start "on request" and are set by the admin (/admin/products). A request from the form lands in
the support queue with topic "products" and the customer gets the usual acknowledgement email.
"""
from __future__ import annotations

import random

from .. import auth, catalog, db
from ..icons import i
from ..services import email as mail
from ..web import esc, redirect, router
from .forms import Form, csrf, errors_summary, field, honeypot, select
from .layout import page

# --- drawings of each product (line art in the brand's colours) ---------------------------------------
_L = 'class="pa-line"'


def _qr(x0: float, y0: float, size: float, seed: int = 4) -> str:
    """A QR-like pattern for the drawings (decorative; it doesn't encode anything)."""
    rnd = random.Random(seed)
    n, cell = 13, size / 13
    out = []
    for r in range(n):
        for c in range(n):
            finder = any(rr <= r < rr + 4 and cc <= c < cc + 4 for rr, cc in ((0, 0), (0, n - 4), (n - 4, 0)))
            if finder:
                rr, cc = (0 if r < 4 else n - 4), (0 if c < 4 else n - 4)
                inner = 1 <= r - rr <= 2 and 1 <= c - cc <= 2
                edge = r - rr in (0, 3) or c - cc in (0, 3)
                on = edge or inner
            else:
                on = rnd.random() > .55
            if on:
                out.append(f'<rect x="{x0 + c * cell:.1f}" y="{y0 + r * cell:.1f}" width="{cell + .2:.1f}" height="{cell + .2:.1f}"/>')
    return f'<g class="pa-ink">{"".join(out)}</g>'


ART = {
    "sleeve": ('<g transform="rotate(-8 100 72)"><rect x="64" y="12" width="72" height="122" rx="14" class="pa-fill pa-line"/>'
               '<rect x="58" y="18" width="84" height="54" rx="10" class="pa-gold"/>'
               '<path d="M58 30h84M58 60h84" class="pa-stitch"/>'
               '<g class="pa-mark"><rect x="88" y="37" width="24" height="16" rx="3"/><circle cx="100" cy="45" r="4.4"/><path d="M84 57 116 33"/></g>'
               '<rect x="92" y="122" width="16" height="3" rx="1.5" class="pa-ink"/></g>'),
    "sticker": ('<rect x="40" y="16" width="70" height="118" rx="14" class="pa-fill pa-line"/>'
                '<rect x="50" y="26" width="34" height="34" rx="9" class="pa-soft pa-line"/>'
                '<circle cx="67" cy="43" r="14" class="pa-gold"/><text x="67" y="47.5" text-anchor="middle" class="pa-mono">L&amp;S</text>'
                '<rect x="122" y="40" width="48" height="74" rx="6" class="pa-fill pa-line"/>'
                + "".join(f'<circle cx="{134 + c * 12}" cy="{54 + r * 14}" r="5" class="pa-gold"/>' for r in range(4) for c in range(3))),
    "qr": ('<path d="M54 128 70 22h60l16 106Z" class="pa-soft pa-line"/><path d="M62 124 76 30h48l14 94Z" class="pa-fill pa-line"/>'
           '<text x="100" y="48" text-anchor="middle" class="pa-label">Table 7</text>' + _qr(80, 56, 40) +
           '<path d="M84 108h32" class="pa-line"/><path d="M90 116h20" class="pa-line"/>'),
    "wristband": ('<g transform="rotate(12 114 88)">'
                  '<path d="M60 88a54 24 0 1 0 108 0a54 24 0 1 0-108 0ZM69 83a45 16 0 1 0 90 0a45 16 0 1 0-90 0Z" fill-rule="evenodd" class="pa-blush"/>'
                  '<ellipse cx="114" cy="88" rx="54" ry="24" class="pa-line"/><ellipse cx="114" cy="83" rx="45" ry="16" class="pa-line"/>'
                  '<rect x="100" y="101" width="28" height="9" rx="2.5" class="pa-fill pa-line"/>'
                  '<text x="114" y="108.2" text-anchor="middle" class="pa-mono">VIP</text></g>'
                  '<path d="M34 64a62 30 0 1 0 124 0a62 30 0 1 0-124 0ZM45 57a51 20 0 1 0 102 0a51 20 0 1 0-102 0Z" fill-rule="evenodd" class="pa-gold"/>'
                  '<ellipse cx="96" cy="64" rx="62" ry="30" class="pa-line"/><ellipse cx="96" cy="57" rx="51" ry="20" class="pa-line"/>'
                  '<rect x="72" y="80" width="48" height="12" rx="3" class="pa-fill pa-line"/>'
                  '<text x="96" y="89" text-anchor="middle" class="pa-mono">L &amp; S</text>'
                  '<circle cx="150" cy="70" r="3.5" class="pa-fill pa-line"/>'),
    "tag": ('<path d="M46 52h86l22 24-22 24H46a8 8 0 0 1-8-8V60a8 8 0 0 1 8-8Z" class="pa-fill pa-line"/>'
            '<circle cx="136" cy="76" r="5" class="pa-soft pa-line"/><path d="M141 76c14 0 20-10 30-20" class="pa-string"/>'
            '<text x="86" y="73" text-anchor="middle" class="pa-script">Thandi</text><path d="M62 84h48" class="pa-line"/>'
            '<path d="M36 112h70l14 14-14 14H36a6 6 0 0 1-6-6v-16a6 6 0 0 1 6-6Z" class="pa-gold" transform="translate(16 -8) scale(.82)"/>'),
    "sign": ('<path d="M70 120 58 138M130 120l12 18M100 120v18" class="pa-line"/>'
             '<rect x="46" y="12" width="108" height="110" rx="8" class="pa-fill pa-line"/>'
             '<text x="100" y="40" text-anchor="middle" class="pa-script">Unplugged</text>'
             '<text x="100" y="54" text-anchor="middle" class="pa-label">ceremony</text>'
             '<g class="pa-mark"><rect x="88" y="66" width="24" height="38" rx="5"/><path d="M82 108 118 62"/></g>'),
}


def art(key: str) -> str:
    return (f'<svg class="product__art-svg" viewBox="0 0 200 144" aria-hidden="true" focusable="false">'
            f'{ART.get(key, ART["tag"])}</svg>')


def product_card(p, heading: str = "h3") -> str:
    return (f'<article class="product card" id="p-{esc(p["slug"])}" data-reveal><div class="product__art">{art(p["art"])}</div>'
            f'<div class="product__body"><{heading} class="product__name">{esc(p["name"])}</{heading}>'
            f'<p class="product__summary">{esc(p["summary"])}</p><p class="card__text">{esc(p["description"])}</p>'
            f'<div class="product__foot"><span class="product__price">{esc(catalog.product_price(p))}</span>'
            f'<a class="btn btn--secondary btn--sm" href="/products?want={esc(p["slug"])}#request">Ask for a quote</a></div></div></article>')


def home_section() -> str:
    """The home page strip: the featured products and a link to the rest."""
    items = catalog.products(featured=True)[:3]
    if not items:
        return ""
    from .marketing import section_head
    cards = "".join(product_card(p) for p in items)
    side = f'<a class="arrow-link" href="/products"><span>All extras</span>{i("arrow")}</a>'
    return (f'<section class="section"><div class="container">'
            f'{section_head("Extras for the day", "Sleeves that cover phone cameras so the ceremony stays unplugged, wristbands for your guests, and table tags that open your event website.", side, "split")}'
            f'<div class="grid grid--3" data-stagger>{cards}</div></div></section>')


# --- the page and the request form --------------------------------------------------------------------
def _qty_fields(items, f: Form, want: str) -> str:
    rows = []
    for p in items:
        name = f"qty_{p['slug']}"
        val = f.data.get(name, "1" if p["slug"] == want else "")
        unit = f" ({p['unit']})" if p["unit"] else ""
        rows.append(f'<div class="qty-row"><label for="f-{name}"><b>{esc(p["name"])}</b><span class="tiny muted">{esc(catalog.product_price(p))}</span></label>'
                    f'<input class="input qty-row__input" id="f-{name}" name="{name}" type="number" min="0" max="5000" inputmode="numeric" '
                    f'value="{esc(val)}" aria-describedby="f-{name}-unit"><span class="tiny muted" id="f-{name}-unit">{esc(unit.strip(" ()") or "each")}</span></div>')
    return f'<fieldset class="qty-list"><legend>What would you like?</legend>{"".join(rows)}</fieldset>'


@router.route("/products", methods=("GET", "POST"))
def products_page(req):
    from .marketing import page_hero, section_head
    items = catalog.products()
    f = Form(req)
    sent = None
    user = req.user
    want = req.arg("want") or ""
    if req.method == "POST":
        if req.get("website"):                      # honeypot
            return redirect("/products")
        if auth.rate_limited(f"products:{req.ip}", 6, 3600):
            f.error("message", "You've sent several requests already. Please wait a little before sending another.")
        name = f.text("name", "Your name", required=True, max=120)
        email_addr = f.email("email", required=True)
        phone = f.text("phone", "Phone", max=40)
        event_date = f.date("event_date", "Event date")
        guests = f.integer("guests", "Number of guests", min=0, max=20000) if req.get("guests") else 0
        notes = f.text("message", "Anything else", max=2000)
        chosen = []
        for p in items:
            raw = (req.get(f"qty_{p['slug']}") or "").strip()
            f.data[f"qty_{p['slug']}"] = raw
            if not raw:
                continue
            try:
                q = int(raw)
            except ValueError:
                f.error(f"qty_{p['slug']}", f"Enter a whole number for {p['name']}.")
                continue
            if q < 0 or q > 5000:
                f.error(f"qty_{p['slug']}", f"Enter a number from 0 to 5,000 for {p['name']}.")
            elif q:
                chosen.append((p, q))
        if not chosen and not notes:
            f.error("message", "Choose at least one product, or tell us what you need.")
        event_id = None
        if user and req.get("event"):
            row = db.one("SELECT id FROM events WHERE uid = ? AND owner_id = ?", (req.get("event"), user["id"]))
            event_id = row["id"] if row else None
        if f.ok:
            lines = ["Products requested:"] + [f"- {p['name']}: {q} ({p['unit'] or 'each'})" for p, q in chosen]
            extra = [x for x in (f"Event date: {event_date}" if event_date else "", f"Guests: {guests}" if guests else "",
                                 f"Phone: {phone}" if phone else "") if x]
            if extra:
                lines += ["", " · ".join(extra)]
            if notes:
                lines += ["", notes]
            message = "\n".join(lines)
            sid = db.insert("support_requests", {"user_id": user["id"] if user else None, "event_id": event_id, "name": name,
                                                 "email": email_addr, "topic": "products", "message": message, "priority": 0,
                                                 "created_at": db.now(), "updated_at": db.now()})
            sent = f"S-{sid:05d}"
            mail.send(email_addr, "support_received", {"name": mail.first_name(name), "ref": sent, "message": message,
                                                       "priority_note": ""},
                      user_id=user["id"] if user else None, event_id=event_id)
    cards = "".join(product_card(p, "h2") for p in items)
    steps = ('<ol class="steps steps--3 list-plain">'
             '<li class="step"><h3>Tell us what you need</h3><p>Choose the extras and quantities, and when your event is.</p></li>'
             '<li class="step"><h3>We confirm the quote</h3><p>We reply with the price, the design proof and the delivery date.</p></li>'
             '<li class="step"><h3>Printed and delivered</h3><p>Everything arrives before your event, in your template\'s colours.</p></li></ol>')
    if sent:
        form_html = (f'<div class="notice notice--success" role="status">{i("check")}<div><b>Thank you. Your reference is {esc(sent)}.</b>'
                     f'<p class="small" style="margin-top:4px">We\'ve emailed you a copy and usually reply with a quote within one working day.</p></div></div>')
    else:
        d = f.data
        ev_select = ""
        if user:
            evs = db.q("SELECT uid, name FROM events WHERE owner_id = ? ORDER BY created_at DESC", (user["id"],))
            if evs:
                ev_select = select("event", "Which event is this for? (optional)", [(e["uid"], e["name"]) for e in evs],
                                   req.get("event") or req.arg("event"), blank="Not linked to an event")
        form_html = f"""<form class="form box" method="post" action="/products#request" novalidate>{csrf(req)}{honeypot()}{errors_summary(f.errors)}
{_qty_fields(items, f, want)}
<div class="form-row form-row--2">{field("name", "Your name", d.get("name", user["name"] if user else ""), required=True, errors=f.errors, attrs={"autocomplete": "name"})}
{field("email", "Email", d.get("email", user["email"] if user else ""), type="email", required=True, errors=f.errors, attrs={"autocomplete": "email"})}</div>
<div class="form-row form-row--3">{field("phone", "Phone (optional)", d.get("phone", ""), type="tel", errors=f.errors, attrs={"autocomplete": "tel"})}
{field("event_date", "Event date (optional)", d.get("event_date", ""), type="date", errors=f.errors)}
{field("guests", "Guests (optional)", d.get("guests", ""), type="number", errors=f.errors, attrs={"min": 0, "max": 20000})}</div>
{ev_select}{field("message", "Anything else (optional)", d.get("message", ""), type="textarea", errors=f.errors, attrs={"rows": 3, "maxlength": 2000})}
<div class="btn-row"><button class="btn btn--primary" type="submit">{i("send")} Ask for a quote</button></div>
<p class="tiny muted">We only use your details to reply about this request.</p></form>"""
    body = (page_hero('Extras for the <span class="serif grad">day</span>',
                      "Printed and physical pieces that work with your event website: sleeves that cover phone cameras so the "
                      "ceremony stays unplugged, wristbands for your guests, and tags that open your website at every table.", [("Extras", "")])
            + f'<section class="section"><div class="container"><div class="grid grid--3 products-grid">{cards}</div></div></section>'
            + f'<section class="section section--surface" id="request"><div class="container container--narrow">'
              f'{section_head("Ask for a quote", "Tell us what you need and when. We confirm the price, the design and the delivery date before you pay anything.")}'
              f'{steps}{form_html}</div></section>')
    return page(req, "Extras: phone sleeves, wristbands and table tags", body, "/products",
                description="Camera-cover phone sleeves for unplugged ceremonies, guest wristbands, QR table tags that open your event website, name tags and signs.")
