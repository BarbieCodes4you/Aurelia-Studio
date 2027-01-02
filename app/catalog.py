"""Event categories, website templates and packages: defaults, seeding and lookups.

Defaults are inserted once; after that the admin dashboard owns the rows (prices, features,
limits, names, active flags), so nothing here overrides admin edits.
"""
from __future__ import annotations

from typing import Optional

from . import db

GROUPS = {
    "weddings": {"name": "Weddings", "path": "/weddings",
                 "blurb": "White weddings, traditional ceremonies, lobola and engagements, even over several days."},
    "baby": {"name": "Baby celebrations", "path": "/baby-celebrations",
             "blurb": "Baby showers, gender reveals and welcome-baby gatherings, with RSVPs and gift lists."},
    "parties": {"name": "Parties", "path": "/parties",
                "blurb": "Birthdays, anniversaries and private celebrations that deserve more than a group message."},
    "other": {"name": "Other events", "path": "/celebrations",
              "blurb": "Graduations, funerals, corporate functions and family gatherings, with programmes and seating."},
}

# slug, name, group, description, feature hints
CATEGORIES = [
    ("white-wedding", "White wedding", "weddings", "Ceremony and reception with RSVPs, menus, programme and seating.", ["seating", "menu"]),
    ("traditional-wedding", "Traditional wedding", "weddings", "Several ceremonies and venues, with separate family guest lists.", ["family_sides", "multi_function"]),
    ("lobola", "Lobola celebration", "weddings", "Family delegations, arrival times and the celebration that follows.", ["family_sides"]),
    ("engagement", "Engagement celebration", "weddings", "Announce the news and gather everyone in one place.", []),
    ("multi-day-wedding", "Multi-day wedding", "weddings", "Welcome dinner, ceremony, reception and farewell brunch on one link.", ["multi_function"]),
    ("baby-shower", "Baby shower", "baby", "Invitations, RSVPs and the gift registry together.", ["registry"]),
    ("gender-reveal", "Gender reveal", "baby", "Countdown, venue and a guess-the-gender RSVP note.", []),
    ("welcome-baby", "Welcome baby", "baby", "Introduce the newest family member to the people who matter.", []),
    ("birthday", "Birthday", "parties", "Milestone or surprise, with dress code and directions.", []),
    ("anniversary", "Anniversary", "parties", "Celebrate the years together with a programme and menu.", ["menu"]),
    ("private-celebration", "Private celebration", "parties", "Dinners, launches and get-togethers by invitation.", []),
    ("graduation", "Graduation", "other", "Ceremony details, after-party and family seating.", []),
    ("corporate", "Corporate event", "other", "Agenda, catering choices and seating for teams and clients.", ["menu", "seating"]),
    ("family-celebration", "Family celebration", "other", "Reunions, unveilings and milestones, organised in one link.", ["family_sides"]),
    ("funeral", "Funeral or memorial service", "other", "The order of service, venue and directions, and numbers for catering.", []),
]

# slug, name, design key, direction, groups, description, tags
# The invitation collection comes first: each opens like a real invitation and then carries on as the
# full event website. The original eleven designs follow; they are retired from the catalogue
# (RETIRED) but still render for every event that already uses them, and the admin can switch any
# of them back on.
TEMPLATES = [
    ("festive", "Festive", "festive", "Glass baubles and falling snow", ["parties", "other"],
     "A room hung with glass baubles that swing when you brush past, with pine, gifts, candy canes and falling "
     "snow. For Christmas lunches and year-end functions.",
     ["christmas", "snow", "year-end"]),
    ("matcha", "Pilates and matcha", "matcha", "Iced matcha, bubbles and a pilates ball", ["parties", "baby"],
     "An iced strawberry matcha, a pilates ball, a satin bow and bubbles that pop when you touch them. For "
     "pilates mornings, brunches, showers and soft-girl birthdays.",
     ["pilates", "pastel", "brunch"]),
    ("heritage", "Heritage", "heritage", "Glass beadwork, an edition per culture", ["weddings", "other"],
     "A medallion of glass beads that turns like a wheel, in an edition for each culture: Ndebele, Zulu, "
     "Xhosa, Pedi, Venda, Tsonga and Swati, each with its own beadwork and emblem.",
     ["traditional", "7 cultures", "beadwork"]),
    ("nguni", "Traditional wedding", "nguni", "Cowhide envelope, gold wax seal", ["weddings", "other"],
     "A cowhide envelope sealed in gold wax opens, and your invitation rises out of it among pampas grass and "
     "woven baskets. For traditional weddings, lobola and umembeso.",
     ["traditional", "opening envelope", "wax seal"]),
    ("terracotta", "Terracotta", "terracotta", "Beadwork, shield and cattle", ["weddings", "other"],
     "Cream paper, a beadwork border, a crest of a Nguni cow between two shields, and a live countdown on the "
     "invitation itself. Made for lobola.",
     ["lobola", "animated", "countdown"]),
    ("ribbon", "Ribbon", "ribbon", "Satin ribbon and pearls", ["weddings", "baby", "parties", "other"],
     "Your names set like a magazine cover, with a satin ribbon sweeping between them to a full bow, and "
     "pearls. In olive, burgundy, blush or powder blue.",
     ["satin bow", "romantic", "editorial"]),
    ("weave", "Weave", "weave", "Woven hills and silk tassels", ["weddings", "parties", "other"],
     "Hills made of thread, a woven sun rising behind them and silk tassels that swing when you brush past. In "
     "sunset, indigo or earth.",
     ["woven", "tassels", "colourful"]),
    ("teddy", "Teddy", "teddy", "A teddy bear that waves", ["baby", "parties"],
     "A plush teddy waves from behind your invitation and follows you with its eyes, under clouds, a moon and "
     "balloons. For baby showers and first birthdays.",
     ["baby shower", "balloons", "playful"]),
    ("reveal", "Reveal", "reveal", "Team pink or team blue", ["baby"],
     "Boy or girl? The page leans pink or blue with the team you choose, around a glossy question mark, "
     "balloons and confetti. For gender reveals.",
     ["gender reveal", "confetti", "fun"]),
    ("glitter", "Glitter", "glitter", "Mirror ball and foil balloons", ["parties", "baby", "other"],
     "A turning mirror ball throws light around a dark room, with your number up in foil balloons. For 21sts, "
     "30ths and every birthday that deserves a sparkle.",
     ["21st", "chrome", "disco"]),
    ("cheers", "Cheers", "cheers", "Champagne and a golden ticket", ["parties", "other", "weddings"],
     "Two glasses meet with a splash, gold confetti falls and your details sit on a golden ticket. For New "
     "Year's, year-end parties, engagements and anniversaries.",
     ["new year", "champagne", "confetti"]),
    ("memorial", "Memorial", "memorial", "Candlelight and lilies", ["other"],
     "For funerals and memorial services: candles, white lilies and slow petals beside a photo of your loved "
     "one, with the order of service and directions. Calm wording, quiet motion.",
     ["funeral", "memorial service", "candle"]),
    ("atelier", "Atelier", "atelier", "Minimalist luxury", ["weddings", "other", "parties"],
     "Ivory and ink, a fine serif and generous space. A centred monogram leads into one calm column.", ["ivory", "serif", "monogram"]),
    ("folio", "Folio", "folio", "Modern editorial", ["weddings", "parties", "other"],
     "A magazine spread: oversized headline, an index that follows you down the page, and a split layout.", ["editorial", "split", "bold type"]),
    ("bloom", "Bloom", "bloom", "Romantic floral", ["weddings", "baby"],
     "Blush and sage with drawn botanicals, arched frames and a flowing script for your names.", ["floral", "script", "arches"]),
    ("champagne", "Champagne", "champagne", "Champagne and gold", ["weddings", "parties", "other"],
     "Midnight backdrop, gold foil lettering and Art Deco fans. Glass panels catch the light.", ["deco", "dark", "gold"]),
    ("linea", "Linea", "linea", "Contemporary minimalist", ["weddings", "other", "parties"],
     "A strict grid, a clean sans and a horizontal timeline. Quietly modern.", ["grid", "sans", "timeline"]),
    ("confetti", "Confetti", "confetti", "Pastel celebrations", ["baby", "parties"],
     "Soft pastels, rounded type and playful paper shapes for showers, reveals and first birthdays.", ["pastel", "playful", "rounded"]),
    ("pulse", "Pulse", "pulse", "Bold modern celebrations", ["parties", "other"],
     "Big type, strong colour blocks and a scrolling ticker. For birthdays that mean it.", ["bold", "colour block", "ticker"]),
    ("aurora", "Aurora", "aurora", "Glass and light", ["weddings", "parties", "other", "baby"],
     "Frosted glass cards over a slow, iridescent light field. Our most futuristic design.", ["glass", "glossy", "modern"]),
    ("laureate", "Laureate", "laureate", "Classic honours", ["other", "parties"],
     "Navy and gold, a crest monogram and a two-column agenda. Made for graduations and formal functions.", ["formal", "crest", "agenda"]),
    ("cradle", "Cradle", "cradle", "Soft storybook", ["baby"],
     "Cream, sage and hand-drawn moons and stars, laid out like the pages of a picture book.", ["storybook", "soft", "illustrated"]),
]

# Designs no longer offered for new events (new databases add them switched off; existing ones are
# switched off once by migrations 004 and 006). Events already using one keep it.
RETIRED = {"atelier", "folio", "bloom", "champagne", "linea", "confetti", "pulse", "aurora", "laureate", "cradle", "terracotta"}

# Products: slug, name, summary, description, unit, art, featured. Prices start "on request"; the admin
# sets them (and can hide or reorder products) in /admin/products.
PRODUCTS = [
    ("camera-sleeves", "Camera-cover phone sleeves",
     "Guests keep their phones; the cameras stay covered.",
     "A slip-on sleeve that covers the cameras on the back and front of a phone. Guests can still take calls, "
     "send messages and open your event website, but there are no photos during the ceremony. Made for "
     "unplugged weddings and private events.", "pack of 10", "sleeve", 1),
    ("lens-stickers", "Lens privacy stickers",
     "Peel-off camera covers with your monogram.",
     "Small stickers that cover the phone camera, printed with your monogram or names. They show if someone "
     "lifts them, so guests can see the request is meant. Hand them out at the door.", "sheet of 50", "sticker", 0),
    ("qr-table-tags", "QR table tags",
     "Table numbers that open your event website.",
     "Standing table cards with the table name and a QR code. Guests scan it to see the menu, the programme "
     "and where they sit, and to RSVP or send a message to the couple.", "each", "qr", 1),
    ("wristbands", "Guest wristbands",
     "Wristbands for your guests, with your names and the date.",
     "Wristbands in your template's colours, printed with your names and the date. Colour-code family, "
     "guests and VIPs so the people at the door know who goes where, and guests keep them as a memento.",
     "each", "wristband", 1),
    ("name-tags", "Name and place tags",
     "Printed tags for place settings, gifts and favours.",
     "Tags printed with each guest's name in your template's colours and fonts, with a ribbon or string. For "
     "place settings, gift bags and favours.", "pack of 20", "tag", 0),
    ("unplugged-sign", "Unplugged ceremony sign",
     "A printed sign asking guests to put their phones away.",
     "A sign for the entrance or the aisle asking guests to keep phones away during the ceremony, in your "
     "template's design. Printed on board, with an easel if you need one.", "each", "sign", 0),
]

FEATURES = {
    # Essential
    "website": "Personalised event website",
    "premium_template": "Premium template",
    "invitation": "Digital invitation",
    "unlimited_sharing": "Unlimited event link sharing",
    "rsvp": "RSVP functionality",
    "maps": "Google Maps directions",
    "countdown": "Countdown timer",
    "basic_dashboard": "Basic guest dashboard",
    "email_notifications": "Email notifications",
    # Premium
    "advanced_design": "Advanced website customisation",
    "guest_management": "Guest management (add, import, edit)",
    "seating": "Seating chart",
    "menu": "Digital menu",
    "programme": "Event programme",
    "dietary": "Dietary requirements",
    "reports": "Downloadable guest reports",
    "personal_invites": "Personalised guest invitations",
    "gallery": "Photo gallery",
    "reminders": "RSVP reminders",
    "multi_functions": "Additional event functions",
    # Signature
    "multi_pages": "Multiple event pages",
    "guest_categories": "Multiple guest categories",
    "advanced_seating": "Advanced seating management",
    "custom_pdf": "Custom PDF invitation designs",
    "co_admins": "Additional administrator access",
    "advanced_comms": "Advanced guest communication",
    "custom_domain": "Custom domain support",
    "detailed_reports": "Detailed event reporting",
    "priority_support": "Priority support",
    "extended_hosting": "Extended hosting period",
}

ESSENTIAL = ["website", "premium_template", "invitation", "unlimited_sharing", "rsvp", "maps",
             "countdown", "basic_dashboard", "email_notifications"]
PREMIUM = ESSENTIAL + ["advanced_design", "guest_management", "seating", "menu", "programme", "dietary",
                       "reports", "personal_invites", "gallery", "reminders", "multi_functions"]
SIGNATURE = PREMIUM + ["multi_pages", "guest_categories", "advanced_seating", "custom_pdf", "co_admins",
                       "advanced_comms", "custom_domain", "detailed_reports", "priority_support", "extended_hosting"]

LIMIT_LABELS = {
    "email_sends": "Guest emails included",
    "hosting_months": "Website hosted for (months)",
    "functions": "Event functions (ceremonies, receptions)",
    "admins": "Administrators",
    "gallery_photos": "Gallery photos",
}

PACKAGES = [
    {"code": "essential", "name": "Essential Experience", "tagline": "A beautiful event website with RSVPs.",
     "price_cents": 778_000, "features": ESSENTIAL, "rank": 1, "highlight": 0,
     "limits": {"email_sends": 300, "hosting_months": 6, "functions": 1, "admins": 1, "gallery_photos": 0},
     "bullets": [FEATURES[k] for k in ESSENTIAL]},
    {"code": "premium", "name": "Premium Experience", "tagline": "Guests, seating, menus and reports, all managed.",
     "price_cents": 986_000, "features": PREMIUM, "rank": 2, "highlight": 1,
     "limits": {"email_sends": 600, "hosting_months": 9, "functions": 3, "admins": 1, "gallery_photos": 40},
     "bullets": ["Everything in Essential"] + [FEATURES[k] for k in PREMIUM if k not in ESSENTIAL]},
    {"code": "signature", "name": "Signature Experience", "tagline": "For multi-day, multi-family and formal events.",
     "price_cents": 1_267_000, "features": SIGNATURE, "rank": 3, "highlight": 0,
     "limits": {"email_sends": 1500, "hosting_months": 18, "functions": 8, "admins": 4, "gallery_photos": 150},
     "bullets": ["Everything in Premium"] + [FEATURES[k] for k in SIGNATURE if k not in PREMIUM]},
]


# What we used to say. A template whose row still says one of these (the admin has not reworded it) takes the current
# description and tags, and likewise its one-line direction.
_REFRESH_TEXT = {
    "festive": ('Candy-cane stripes, an arched card tied with red ribbon, a tree trimmed with bows and gently falling snow. For Christmas lunches and year-end functions.',
        'Candy-cane satin, glass baubles that swing on their ribbons, fairy lights that glow one by one and snow over a midnight-green countdown. Gifts, holly and stars run all the way down the page. For Christmas lunches and year-end functions.'),
    "matcha": ('Pink cabana stripes, an olive bow, a matcha latte and a bouncing pilates ball. For pilates mornings, brunches, bridal and baby showers and soft-girl birthdays.',
        'Pink cabana stripes, an olive bow and frosted glass cards, with glassy bubbles drifting up the page, a deep matcha menu and a still life of latte, pilates ball and whisk. For pilates mornings, brunches, showers and soft-girl birthdays.'),
    "heritage": ('Rich ochre, indigo and terracotta with geometric beadwork borders. Built for several ceremonies and both families.',
        'A gatefold that opens on a beaded medallion, in an edition for each culture: Ndebele, Zulu, Xhosa, Pedi, Venda, Tsonga and Swati, each with its own pattern, emblem and word for the wedding.',
        "A gatefold that opens on a beaded medallion, in an edition for each culture: Ndebele, Zulu, Xhosa, Pedi, Venda, Tsonga and Swati. Jewel-coloured bands carry the culture's pattern and beadwork, its emblem and its word for the wedding."),
    "nguni": ('A cowhide envelope sealed in gold wax opens, and your invitation card rises out of it, framed by dried pampas and woven baskets. For traditional weddings, lobola, umembeso and family celebrations.',),
    "ribbon": ('A hand-drawn ribbon draws itself around your card and ties into a bow. In olive, burgundy, blush or powder blue.',
        'A hand-drawn ribbon draws itself around your card and ties into a bow, then satin ribbons drift through the page and a pearl wreath crowns the RSVP. In olive, burgundy, blush or powder blue.'),
    "weave": ('A woven chevron envelope in sunset reds, oranges and pinks opens, and a soft pink card slides out.',
        'A woven chevron envelope opens and a soft pink card slides out. Tassels sway, woven bands carry the countdown and wax seals stamp your monogram. In sunset, indigo or earth.'),
    "teddy": ('"We can bearly wait": a teddy bear peeks over your card holding a bunch of balloons that sway in the breeze, under drifting clouds. For baby showers and first birthdays.',
        '"We can bearly wait": a teddy peeks over your card with a bunch of balloons, then the countdown becomes a starry night with a glowing moon and glossy balloons float through the clouds. For baby showers and first birthdays.'),
    "reveal": ('Boy or girl? A big question-mark balloon pops into pink and blue confetti, then pink and blue balloons bob either side of your card. For gender reveals.',
        'Boy or girl? A question-mark balloon pops into pink and blue confetti, the bands drift between pink and blue, and a bow and a bow tie wait on the RSVP. For gender reveals.'),
    "glitter": ('Chrome balloon numbers, a turning disco ball and sequins that catch the light. Made for 21sts, 30ths and every birthday that deserves a sparkle.',
        'Chrome balloon numbers, a turning disco ball and mirror-ball light sweeping across black glass, with chrome lettering and sequins that catch the light. Made for 21sts, 30ths and every birthday that deserves a sparkle.'),
    "cheers": ("A champagne bottle pops, bubbles fizz up the page and gold confetti falls around a golden ticket. For New Year's, year-end parties, engagements and anniversaries.",
        "A champagne bottle pops over a golden ticket, fireworks open over a midnight countdown, gold bubbles rise and two coupes clink over your words. For New Year's, year-end parties, engagements and anniversaries."),
    "memorial": ('For funerals and memorial services: a gently flickering candle, white lilies, a place for a photo of your loved one, the order of service and directions. Calm, respectful wording throughout.',
        'For funerals and memorial services: a gently flickering candle, white lilies and soft rays of light, a place for a photo of your loved one, the order of service and directions. Calm, respectful wording and slow, quiet motion.'),
}
_REFRESH_DIRECTION = {
    "festive": "Christmas stripes and snow", "matcha": "Pink stripes, olive bow, matcha",
    "heritage": "Traditional wedding, an edition per culture", "ribbon": "Hand-drawn ribbon and bow",
    "weave": "Woven chevron envelope", "teddy": "Teddy bear and balloons", "reveal": "Pink or blue balloon pop",
    "glitter": "Chrome balloons and disco", "cheers": "Champagne pop and a golden ticket",
}


def ensure_catalog() -> None:
    have = {r["slug"] for r in db.q("SELECT slug FROM categories")}
    for i, (slug, name, group, desc, feats) in enumerate(CATEGORIES):
        if slug not in have:
            db.insert("categories", {"slug": slug, "name": name, "group_slug": group, "description": desc,
                                     "features": db.dumps(feats), "sort": i})
    existing = {r["slug"] for r in db.q("SELECT slug FROM templates")}
    for i, (slug, name, design, direction, groups, desc, tags) in enumerate(TEMPLATES):
        if slug not in existing:
            db.insert("templates", {"slug": slug, "name": name, "design": design, "direction": direction,
                                    "groups": db.dumps(groups), "description": desc, "tags": db.dumps(tags),
                                    "sort": i, "active": 0 if slug in RETIRED else 1, "updated_at": db.now()})
    for slug, old_texts in _REFRESH_TEXT.items():
        row = next((t for t in TEMPLATES if t[0] == slug), None)
        for old_text in old_texts if row else ():
            db.run("UPDATE templates SET description = ?, tags = ?, updated_at = ? WHERE slug = ? AND description = ?",
                   (row[5], db.dumps(row[6]), db.now(), slug, old_text))
    for slug, old_text in _REFRESH_DIRECTION.items():
        row = next((t for t in TEMPLATES if t[0] == slug), None)
        if row:
            db.run("UPDATE templates SET direction = ?, updated_at = ? WHERE slug = ? AND direction = ?", (row[3], db.now(), slug, old_text))
    have_products = {r["slug"] for r in db.q("SELECT slug FROM products")}
    for i, (slug, name, summary, desc, unit, art, featured) in enumerate(PRODUCTS):
        if slug not in have_products:
            db.insert("products", {"slug": slug, "name": name, "summary": summary, "description": desc, "unit": unit,
                                   "art": art, "featured": featured, "sort": i, "updated_at": db.now()})
    if not db.val("SELECT COUNT(*) FROM packages"):
        for p in PACKAGES:
            db.insert("packages", {"code": p["code"], "name": p["name"], "tagline": p["tagline"],
                                   "price_cents": p["price_cents"], "features": db.dumps(p["features"]),
                                   "bullets": db.dumps(p["bullets"]), "limits": db.dumps(p["limits"]),
                                   "rank": p["rank"], "highlight": p["highlight"], "updated_at": db.now()})


# --- lookups -------------------------------------------------------------------------------
def categories(active_only: bool = True):
    sql = "SELECT * FROM categories" + (" WHERE active = 1" if active_only else "") + " ORDER BY sort, name"
    return db.q(sql)


def category(slug: str):
    return db.one("SELECT * FROM categories WHERE slug = ?", (slug,))


def category_name(slug: str) -> str:
    c = category(slug)
    return c["name"] if c else slug.replace("-", " ").capitalize()


def category_features(slug: str) -> list:
    c = category(slug)
    return db.loads(c["features"], []) if c else []


def templates(group: Optional[str] = None, active_only: bool = True):
    rows = db.q("SELECT * FROM templates" + (" WHERE active = 1" if active_only else "") + " ORDER BY sort, name")
    if group:
        rows = [r for r in rows if group in db.loads(r["groups"], [])]
    return rows


def template(slug: str):
    return db.one("SELECT * FROM templates WHERE slug = ?", (slug,))


def products(active_only: bool = True, featured: bool = False):
    sql = "SELECT * FROM products WHERE 1 = 1" + (" AND active = 1" if active_only else "") + (" AND featured = 1" if featured else "")
    return db.q(sql + " ORDER BY sort, name")


def product(slug: str):
    return db.one("SELECT * FROM products WHERE slug = ?", (slug,))


def product_price(p) -> str:
    """"R1,200 · pack of 10", or "Price on request" until the admin sets a price."""
    if not p["price_cents"]:
        return "Price on request"
    return money(p["price_cents"]) + (f" · {p['unit']}" if p["unit"] else "")


def packages(active_only: bool = True):
    return db.q("SELECT * FROM packages" + (" WHERE active = 1" if active_only else "") + " ORDER BY rank")


def package(code: Optional[str]):
    if not code:
        return None
    return db.one("SELECT * FROM packages WHERE code = ?", (code,))


def package_features(code: Optional[str]) -> set:
    p = package(code)
    return set(db.loads(p["features"], [])) if p else set()


def package_limits(code: Optional[str]) -> dict:
    p = package(code)
    return db.loads(p["limits"], {}) if p else {}


def limit_text(value) -> str:
    """A package limit for display: 1500 → "1,500"; anything that isn't a number is shown as it is."""
    try:
        return f"{int(value):,}"
    except (TypeError, ValueError):
        return str(value)


def money(cents: int, decimals: bool = False) -> str:
    """R9,860 style; Rand uses a comma as thousands separator here for readability."""
    rands = cents / 100
    if decimals:
        return "R" + f"{rands:,.2f}"
    return "R" + f"{rands:,.0f}"


# --- per-event entitlement --------------------------------------------------------------
def planning_package(event) -> str:
    """Package whose tools the organiser can use: the paid one, else the one being considered."""
    return event["paid_package"] or event["selected_package"] or "premium"


def is_paid(event) -> bool:
    return bool(event["paid_package"])


def has_feature(event, key: str, public: bool = False) -> bool:
    """`public=True` asks whether guests may see it, which needs a verified payment."""
    code = event["paid_package"] if public else planning_package(event)
    return key in package_features(code)


def limit(event, key: str, default: int = 0) -> int:
    return int(package_limits(planning_package(event)).get(key, default))
