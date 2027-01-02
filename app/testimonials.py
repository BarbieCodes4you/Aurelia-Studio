"""Testimonials: real words from hosts, shown on the website only with their permission and once the team approves.

Where they come from:
  * a host with a paid website writes one on /dashboard/review (and can change or take it down there);
  * the team types in words a host sent by email or WhatsApp, after the host agreed to publication, and notes
    where they came from (never shown).
Nothing is invented and nothing shows before an admin approves it. Approve every genuine review, glowing or not:
showing only the best ones would make the rest misleading.
"""
from __future__ import annotations

from typing import Optional

from . import catalog, db
from .web import esc

STATUSES = [("pending", "Waiting for approval"), ("approved", "Shown on the website"), ("hidden", "Not shown")]
QUOTE_MIN, QUOTE_MAX = 20, 600


def short_name(full: str) -> str:
    """'Thandi Mokoena' -> 'Thandi M.': how a review is signed unless the host chooses otherwise."""
    parts = (full or "").split()
    if not parts:
        return ""
    return parts[0] if len(parts) == 1 else f"{parts[0]} {parts[-1][0].upper()}."


def paid_events(user_id: int) -> list:
    """The host's own events with a verified payment, newest event first."""
    return db.q("""SELECT * FROM events WHERE owner_id = ? AND paid_package IS NOT NULL AND is_demo = 0
                   ORDER BY COALESCE(event_date, '') DESC, id DESC""", (user_id,))


def can_review(user) -> bool:
    """Only hosts who paid for a website can write a review, so every one comes from a real customer."""
    return user is not None and bool(paid_events(user["id"]))


def for_user(user_id: int):
    return db.one("SELECT * FROM testimonials WHERE user_id = ? ORDER BY id DESC LIMIT 1", (user_id,))


def shown(limit: Optional[int] = None) -> list:
    """Approved reviews: the ones the team featured first, then the newest."""
    sql = "SELECT * FROM testimonials WHERE status = 'approved' ORDER BY featured DESC, COALESCE(approved_at, created_at) DESC, id DESC"
    return db.q(sql + (" LIMIT ?" if limit else ""), (limit,) if limit else ())


def summary() -> dict:
    """How many reviews show, and the average of those with stars (every approved one counts)."""
    row = db.one("SELECT COUNT(*) AS n, COUNT(rating) AS rated, AVG(rating) AS avg FROM testimonials WHERE status = 'approved'")
    return {"count": row["n"] or 0, "rated": row["rated"] or 0, "average": round(row["avg"], 1) if row["avg"] else None}


def waiting() -> int:
    return db.val("SELECT COUNT(*) FROM testimonials WHERE status = 'pending'", (), 0)


def verified(t) -> bool:
    """Written by the host, in their own account, about a website they paid for."""
    if t["source"] != "customer" or not t["event_id"]:
        return False
    return bool(db.val("SELECT paid_package IS NOT NULL FROM events WHERE id = ?", (t["event_id"],), False))


def occasion_for(ev) -> str:
    """'White wedding' reads better as 'Wedding' under a review; other occasions keep their name."""
    name = catalog.category_name(ev["category"]) if ev else ""
    return "Wedding" if name.lower().endswith("wedding") and name.lower() != "traditional wedding" else name


def stars(rating) -> str:
    if not rating:
        return ""
    r = max(1, min(5, int(rating)))
    return (f'<p class="quote__stars" role="img" aria-label="{r} out of 5 stars">'
            f'{"★" * r}<span aria-hidden="true">{"★" * (5 - r)}</span></p>')


def card(t, reveal: bool = True) -> str:
    """One review, as the website shows it."""
    where = ", ".join(x for x in (t["occasion"], t["city"]) if x)
    tick = ('<span class="quote__verified" title="Written by the host, about a website they paid for">'
            '<i class="i i--check" aria-hidden="true"></i>Verified host</span>') if verified(t) else ""
    long = " quote--long" if len(t["quote"]) > 220 else ""
    return (f'<figure class="card quote{long}"{" data-reveal" if reveal else ""}>{stars(t["rating"])}'
            f'<blockquote>“{esc(t["quote"])}”</blockquote>'
            f'<figcaption><b>{esc(t["name"])}</b>{f"<span>{esc(where)}</span>" if where else ""}{tick}</figcaption></figure>')
