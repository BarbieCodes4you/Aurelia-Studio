# Aurelia project log

Decisions, changes and open items, newest first. The baseline is `AURELIA-COMPLETE.md` as shared on
2026-11-16 (67 files, 70 tests passing).

## 2026-12-30: the other 10 templates redesigned, each in its own art direction (for your approval)

**Decisions (from you)**
- Redesign all 10 (Festive, Pilates and matcha, Heritage, Ribbon, Weave, Teddy, Reveal, Glitter, Cheers,
  Memorial) from the research: animated, glossy, colour-matched and illustrated, so the preview sells the
  template. The old Champagne template stays retired.
- Same branch as the Traditional wedding redesign (`claude/kind-euler-k3fl60-redesign`), so nothing goes live
  until you approve it.

**Changes**
- One shared suite below every opening (`app/eventsite/suite.py`, `static/css/suite.css`): the photo edge to
  edge; the invitation as a letter under an emblem; a countdown on a night band in glass tiles whose numbers roll
  over; the venue as a journey with an illustrated map and a dropping pin; the programme on a thread with an
  illustrated stop for each kind of moment; a menu card; dress-code swatches; a reply card with the design's
  emblem pressed on top; a place card; a bento gallery with no holes for 1 to 13 photos; and the notes side by side.
- 26 illustrated section icons in each template's own colours (glossy discs, metal rims, a sparkle), and a set
  of drawn pieces in `app/eventsite/suite_art.py`: glass baubles, fairy lights, a gift, holly, a gold star, a
  matcha whisk, satin ribbons, pearls, a tassel, a spool, a teddy, balloons, a moon, a rainbow, a bow tie, a
  chrome star, mirror-ball light, fireworks, champagne coupes that clink, a golden ticket, a laurel, a lily and
  a dove.
- A skin per template (`static/css/skins/<template>.css`) with its own metal and night colours for each palette:
  Festive (baubles swing, lights glow, candy-stripe satin), Matcha (liquid glass, rising bubbles, a deep matcha
  menu), Heritage (the culture's pattern and beadwork on jewel bands), Ribbon (satin ribbons and pearls; rose gold
  on blush and burgundy, silver on powder), Weave (woven bands, swaying tassels, wax seals), Teddy (a starry night
  with a glowing moon, floating balloons), Reveal (pink-to-blue bands and confetti), Glitter (chrome titles,
  sweeping mirror-ball light), Cheers (fireworks, gold bubbles, foil titles) and Memorial (soft rays and slow motes
  of light, nothing bouncy).
- Each opening gained moving art: baubles and lights over Festive, fireworks behind the Cheers ticket, satin
  ribbons behind Ribbon, tassels either side of the Weave envelope, mirror-ball light in Glitter, bubbles in
  Matcha, stars over Teddy, confetti in Reveal, light rays in Memorial and a slow glow behind the Heritage gate.
- The page carries `pal-<palette>` and, on a dark palette, `ev-dark`, so each skin can tune every palette.
- The old per-template card styling these pages no longer use is removed from `static/css/invites.css`.
- Reveal's "Team pink" and "Team blue" chips are darker, so the white words pass the contrast standard.
- The template descriptions on the templates page describe the new pages. A live description that was never
  reworded in the admin takes the new wording once (`catalog._REFRESH_TEXT`); reworded ones stay.

**Checked**
- 215 tests pass, 8 of them new for the suite (order, art per template, well-formed icons, no repeated id in any
  of the 43 palettes, dark palettes, empty sections left out, motion only for visitors who welcome it, and the
  description refresh).
- In a browser, every palette of all 10 on a phone: no text below the contrast standard (axe), no repeated ids,
  no script errors, no sideways scrolling. Phone and laptop screenshots of all 10, with animations on and off.

**Open**
- Your approval of the look. Then merge this branch after the 18 changes in pull request 1.

## 2026-12-30: Traditional wedding redesigned below the envelope (for your approval)

**Decisions (from you)**
- Redo the templates properly, starting with Traditional wedding so you can approve the look before the other 10.
- Kept apart from the 18 changes: this work is on the branch `claude/kind-euler-k3fl60-redesign`, so it goes live
  only once you approve it.

**Changes**
- Below the cowhide envelope, each part of the day now has its own setting instead of a stack of matching cards:
  the couple's photo edge to edge, with the gold seal pressed onto it; the invitation as a sealed letter; the
  countdown at night in large gold numbers; the ceremonies as a journey on a gold thread, then the venue card; the
  programme on a gold thread that draws itself as you scroll; the menu printed on a card resting on cowhide; the
  dress code between pampas over a string of beads; a reply card sealed like the envelope; a place card for the
  table; a gallery in a close-set pattern; and the stay, gifts and contacts side by side on wide screens.
- The order follows the day: the menu comes before the dress code and the reply, and the gallery before the notes.
- With no photos yet, the sample gallery shows cowhide, baskets, gold pampas, beads and the seal instead of plain
  colour tiles. The gallery fills every row whatever the number of photos (checked for 1 to 13).
- Long names on the envelope's card (for example Nomvuselelo) are set smaller instead of breaking mid-word.
- The words are unchanged: only the setting changed (`invites.nv_body`, and the Traditional wedding block at
  the end of `static/css/invites.css`).

**Checked**
- 207 tests pass, 6 of them new for this layout.
- Phone and laptop screenshots of the sample, of a version with very long names, one ceremony, ten programme
  items, seven real photos and no main photo, and of a version with only the essentials, across the brown, black
  and golden cowhide colours: no sideways scrolling, no text below the contrast standard, every part visible with
  animations switched off, and the reply form's "declines" still hides the questions for guests who are coming.

**Open**
- Your approval of the look. Then the same depth for the other 10 templates, each in its own style.

## 2026-12-21: your 18 changes (prices, no refunds, set-up, premium templates, reviews, door check-in)

**Decisions (from you)**
- Premium R9,860 with 600 guest emails; Signature R12,670 with 1,500. Essential stays R7,780 with 300.
- No refunds: every payment is final.
- Reviews on the website; ideas from RSVPify, kept to Aurelia's own look.

**Changes**
- Prices and email allowances (`migrations/010_prices_and_emails.sql` updates the live catalogue). The no-refund
  policy is on the terms, refunds page, FAQ, pricing and checkout, where customers tick that payments are final.
- An eye button on every password box. Signed-in customers see their photo or initials in the header, phone
  menu and dashboard, with a menu; they can add a profile photo (`migrations/011_profile_photos.sql`). New
  customers get a welcome with the three steps to a finished website.
- Every email opens with the website's own logo, sharp on phones and safe in Gmail's dark mode. The Gmail profile
  picture beside the sender's name is a manual step: see `DEPLOY-RAILWAY.md` (Google account photo now, BIMI later).
- Venue and address boxes suggest South African places as the customer types; picking one pins the exact spot
  and the website gets "Directions in Waze". Google Places with `GOOGLE_PLACES_API_KEY`, otherwise Photon (free).
- Design step: typography cards in the real fonts with the client's names; the palette blocks and "Try another
  look" are gone (the template sets the colours; Heritage keeps its cultural styles).
- Photos upload the moment they're chosen, made smaller first, show in the live preview and fit every frame;
  the client taps the main photo to choose what stays in view.
- Guests step: "No list yet?" is bold and readable. Sample programme, wording and seating helpers glint in gold.
  Grey suggestions in boxes: Tab takes them (phones get a "Use suggestion" chip).
- Templates: a premium finish on every invitation (light sweep, reading progress, glass sections, tilting
  cards that catch the light, foil names, a signed footer). The review step shows the client's own website on a
  laptop and a phone, with what the package includes, built from their real details. On a phone the finish is
  subtle: the layouts are the same as before. The large numbers behind section titles were taken out on 23
  December because on a phone they ran through the words.
- Reviews (`migrations/012_testimonials.sql`): only hosts with a paid website can write one, with permission to
  show it; nothing shows until approved at `/admin/testimonials`; hosts can change or take theirs down. The team
  can add a review a host sent, with a note of their permission. The thank-you email after the event asks for one.
  Shown on the home page, pricing and `/reviews`. No review is invented.
- From RSVPify: door check-in on the day (`/dashboard/events/<uid>/door`): live counts, search by name, family or
  table, one-tap check-in, walk-ins. A private helper link for people at the door (names, party sizes and tables
  only; a new link locks out the old). QR entry passes, if the hosts switch them on, on the invitation, a
  full-screen pass and the confirmation email; scanning one with a phone camera checks the guest in. After a yes,
  "Add to calendar" and "Google Calendar" buttons.

**Checked**
- 201 tests pass, with the Paystack checkout of 19 December merged in (its test now expects Premium's new
  price, R9,860). Screenshots on desktop and phone of each change, every template at phone size (no sideways
  scrolling), the review flow, and the door, scan and pass screens.

**Open**
- RSVPify's own site blocks automated visits, so its features were taken from its public pages, app listing and
  reviews. Possible next step from it: custom RSVP questions with follow-ups.
- Merge this branch into the branch Railway deploys for the changes to go live.

## 2026-12-19: Paystack checkout; email live through Resend

**Decisions (from you)**
- Payments go through **Paystack** for now (you already have an account), not PayFast.

**Changes**
- New Paystack gateway (`PAYMENT_GATEWAY=paystack`, `PAYSTACK_SECRET_KEY`). Checkout opens Paystack's
  payment page for the order's amount in rand, with the order number as Paystack's reference. An order is
  marked paid only by Paystack's signed webhook (`/webhooks/payments/paystack`, HMAC-SHA512 with the secret
  key) or by our server asking Paystack's verify API when the customer comes back; amount and currency must
  match. Test or live follows the key (`sk_test_` orders are marked sandbox). PayFast stays available.
- Launch checks: a missing key, a public key pasted by mistake, test mode, and the webhook address to set
  in Paystack.
- Guides: `DEPLOY-RAILWAY.md` part 5 is now Paystack; `START-HERE.md` checklist brought up to date.

**Done outside the code (15 Dec)**
- Resend: domain verified in the contact2bbgroup account (records added through Cloudflare), API key in
  Railway, `EMAIL_PROVIDER=resend`. Password reset and a test email arrived; admin sign-in works again.

**Checked**
- 148 tests pass, 7 of them new for Paystack (checkout request, signed webhook, forged and underpaid
  webhooks, return page confirming with Paystack, Paystack unreachable, launch checks).

**Open**
- Paystack keys and webhook URL in Railway and Paystack, a test-card payment on the live site, then live keys.

## 2026-11-30 (night): the logo in the dashboard bar on phones

**Changes**
- The gold rings of the logo were invisible in the dashboard's top bar on phones and tablets: each copy of
  the logo shared one gradient, defined inside the desktop sidebar, which phones hide, and a browser does
  not paint a gradient from a hidden element. Each copy now has its own gradient.
- The top bar's logo no longer breaks onto two lines on phones ("STUDIOS" is left out there below 480 px),
  and on 320 px phones the bar and the event's web address on the overview no longer spill past the edge.
- Emails: long web addresses now wrap. The "your website is live" email was 525 px wide on a 390 px phone
  because its links didn't wrap, so mail apps shrank the whole email and its text.
- Found while recording the real screens for the TikTok, Instagram and Facebook ads.

**Checked**
- 139 tests pass. The top bar at 320, 360, 390 and 430 px: rings showing, one line, nothing wider than
  the screen. Every outgoing email measured at 390 px: none wider than the screen.

## 2026-12-06: confirmed prices, contact email and final legal pages

**Decisions (from you)**
- Prices: Essential R7,780, Premium R12,860, Signature R19,820 (once-off).
- Contact email and POPIA information officer: contactaureliastudioza@gmail.com.

**Changes**
- `migrations/009_prices.sql` sets the new prices once on the live catalogue; new catalogues get them from
  `catalog.py`. Orders already placed keep what they were charged.
- Legal pages (`/privacy`, `/terms`, `/refunds`): the "Draft for legal review" banner is gone, dated
  6 December 2026, each ends with the company and contact email; the privacy notice names the company's
  address as the responsible party.
- The `[TBC]` markers are gone from the settings; README lists the confirmed business details instead.
- Launch checks no longer ask for a VAT number (only once you're registered); they still ask for the
  company address and information officer if missing.
- Launch checks no longer mistake a real `Name <address>` sender for example text.
- Railway: admin login fixed (it was the placeholder `<your email>`), APP_ENV removed (production),
  BASE_URL, EMAIL_FROM and EMAIL_REPLY_TO set, ADMIN_PASSWORD removed; the placeholder admin is suspended.
- Social media kit in `brand/social/`: profile pictures, logos, covers, highlight covers, launch posts, bios.

**Checked**
- 141 tests pass, including the price migration on an existing catalogue and the final legal pages.

**Open**
- Resend (email), then a full client run-through on the live site; PayFast.

## 2026-11-30 (evening): wristbands instead of NFC tags

**Changes**
- Extras: the NFC tap tags are gone; guest wristbands take their place (colour-coded for family, guests and
  VIPs, printed with the couple's names and the date). The phone sleeves and QR table tags stay as they
  were. `migrations/008_wristbands.sql` removes the NFC product from the live catalogue; the wristbands are
  added on start and show on the home page with the sleeves and QR tags.

**Checked**
- 138 tests pass, including the removal on an existing catalogue. Screenshots of the home page strip and
  the Extras page on desktop and phone.

## 2026-11-30 (later): full-HD photos of every background

**Changes**
- New photo set, chosen for the site's light, warm look and to show South Africans of every background,
  each matching its occasion: a white couple at a wedding swing (Weddings tile), a mixed-race
  mother-to-be (Baby), a mixed group round a birthday cake (Parties), an Asian graduate with pink roses
  (Other events); a Black family in matching Christmas pyjamas (Festive), a year-end office party (Festive
  as a corporate function), pilates in a light studio (Pilates and matcha), Zulu maidens in beadwork
  (Traditional wedding) and a Zulu beadwork portrait (Heritage, Zulu edition), a couple under the veil
  (Ribbon), an Indian wedding (Weave), a cream baby shower with teddy bears (Teddy), an outdoor gender
  reveal (Reveal), a 21st with gold balloons (Glitter) and a champagne toast in gold confetti (Cheers).
- All from Pexels (free for commercial use; sources in `app/stock.py`), cropped to full HD (1920 x 1280,
  tiles 1080 x 1440 portrait) with one gentle shared grade. Pinterest images can't be used: they belong to
  their photographers and aren't licensed for a business website.
- A template's own photo now shows only on its main occasion (or `tpl-<template>-<occasion>.jpg` for
  another); elsewhere the occasion's photo is used, so a 21st photo never appears on a baby shower.
- Sample names match the people pictured (Emma & Daniel, Anri & Pieter, Anisha & Rohan, Mia, Megan & Ruan,
  Dr Mei Chen); the traditional and Heritage samples keep Lerato & Sipho.
- Memorial no longer shows a stranger's portrait as the person who has died: it shows its lit candle
  until the family adds their own photo.

**Checked**
- 137 tests pass, including which photo each template shows on each occasion and the matching names.
- Screenshots of every template's photo and of the home page tiles on desktop and phone.

## 2026-11-30: Traditional wedding, Extras, real photos and a finishing pass

**Changes**
- Culture chips are words only; the small tricolour swatches that looked like flags are gone.
- Nguni is now "Traditional wedding" (a generic name for traditional weddings, lobola and umembeso).
  Terracotta is retired. `migrations/006_traditional_wedding.sql` makes both changes on the live
  catalogue once; events that use Terracotta still open.
- Photos of people on the samples and home page tiles, from Pexels (free for commercial use). Sources
  are in `app/stock.py`. Heritage shows a photo only on the edition it belongs to (Zulu for now).
- Extras (`/products`): camera-cover phone sleeves and lens stickers (guests keep their phones but can't
  take photos), QR and NFC table tags, name and place tags, and an unplugged-ceremony sign. Quote requests
  go to Support. Admin → Products sets prices, order, what shows on the home page, and hides products.
  `migrations/007_products.sql` adds the table.
- Finishing pass: home page photo tiles line up and stay readable; the "Finished event websites" row
  stands on one line; numbered "How it works" steps; pricing cards line up their limits; template cards
  put the name above its one-line description; the "Sample content" ribbon no longer shows as a black
  corner on thumbnails; the template page shows three related templates and never shows a local
  address; event-type choices are even in height; no empty band above the footer; tablet-sized phone
  mock-ups are capped; the hero's floating cards no longer cover the names on phones.
- Memorial keeps its candle when a photo of the loved one is added: it stands lit in front of the photo.
- On Railway, links use https://aureliastudios.co.za when BASE_URL isn't set (and Railway gives no address
  of its own) or is set to a local test address such as http://127.0.0.1:8040, which can't work there.
  The live site was found serving that local address in its sitemap and running in test mode, which
  suggests the local example settings were pasted into Railway. Admin launch checks now also warn when
  BASE_URL was a local address and when TRUST_PROXY is off on Railway.

**Checked**
- 134 tests pass, including the rename and retirement on an existing catalogue, the Extras form and
  admin pricing, thumbnails without the ribbon, and each culture showing only its own photo.
- Screenshots of the home page, templates, a template page, pricing, create, Extras, Memorial and a
  category page on desktop and phone; no page scrolls sideways.

**Open**
- Prices for the Extras (Admin → Products).
- Railway → Variables: set BASE_URL=https://aureliastudios.co.za, and delete APP_ENV and TRUST_PROXY if
  they hold the local example values (development, 0). Check EMAIL_PROVIDER and PAYMENT_GATEWAY too.

## 2026-11-24 (later): cultural editions, funeral, baby shower and gender reveal

**Changes**
- Heritage rebuilt after the owner's feedback that the cultural styles were basic: each of the seven
  cultures now has its own invitation, a gatefold whose doors (in that culture's pattern) open on a
  beaded medallion. Inside, the card carries the same pattern, an emblem from the culture's wedding dress
  and, where a source confirmed it, the culture's own word for the wedding. Researched for each culture
  (sources in `app/eventsite/cultures.py`):
  - Ndebele: painted geometry, isigolwani hoops. No source confirmed the word, so it shows none.
  - Zulu: beadwork diamonds, the isicholo; Umabo.
  - Xhosa: umbhaco with black braid, a beaded collar; Umtshato.
  - Pedi: turquoise, pink and yellow ribbons; Lenyalo.
  - Venda: minwenda stripes, the ngoma drum; Mbingano.
  - Tsonga: the xibelani, which sways; Vukati.
  - Swati: red emahiya, the shield; Umtsimba.
- Order: the catalogue and home page lead with Festive, Pilates and matcha (renamed from Matcha) and
  Heritage. The home page sample of Heritage has a chip for each culture that switches it in place;
  Heritage's card lists the editions.
- Home page phone: the lobola invitation now arrives in a sealed Nguni cowhide envelope with a gold
  "L | S" wax seal that opens on load; the cow on its crest is bigger.
- New templates: Teddy (a bear peeking over the card with balloons; baby showers and first birthdays),
  Reveal (a question balloon that pops into pink and blue confetti; gender reveals) and Memorial
  (candle and lilies; funerals and memorial services).
- Funerals: a new occasion, "Funeral or memorial service". Its wording is calm throughout: "Celebrating
  the life of", "I will attend / I can't attend" instead of "Joyfully accepts", no countdown, "Order of
  service", "In lieu of flowers". Events are named "Funeral service for ...".
- Cheers redesigned so it no longer looks like Festive: a midnight background, a champagne bottle that
  pops its cork, fizzing bubbles, falling gold confetti and a golden "Admit one" ticket.
- `migrations/005_names_and_order.sql` renames and reorders the live catalogue once; new templates and
  the funeral occasion are added on start.

**Checked**
- 126 tests pass, including the funeral wording, each culture's pattern, emblem and word, and the
  upgrade of an existing catalogue.
- Screenshots of every new design and every cultural edition on desktop and phone, and the home page
  envelope frame by frame.

## 2026-11-24: animated invitation templates replace the basic ones

**Changes**
- New template collection (`app/eventsite/invites.py`, `static/css/invites.css`), from the owner's
  Pinterest and TikTok references and current invitation trends (wax seals, envelope reveals, bows,
  chrome balloons, hand-drawn illustration). Each design opens like a real invitation, then carries on
  as the full event website:
  - **Nguni**: a Nguni cowhide envelope with a gold wax seal (the couple's initials) opens and the card
    rises out, with dried pampas and woven baskets. Made for traditional weddings, lobola and umembeso.
  - **Terracotta**: the homepage lobola invitation as a full website, with beadwork, a crest of a Nguni
    cow between two shields, a live countdown, a basket and a clay pot.
  - **Ribbon**: a hand-drawn ribbon draws itself round the card and ties into a bow.
  - **Weave**: a woven chevron envelope in sunset colours opens to a pink card.
  - **Glitter**: chrome balloon numbers (the age comes from the event title), a turning disco ball,
    sequins.
  - **Matcha**: pink cabana stripes, an olive bow, a matcha latte and a bouncing pilates ball.
  - **Festive**: candy-cane stripes, an arched card in red ribbon, a tree with bows, falling snow.
  - **Cheers**: retro stripes and a hand-drawn champagne toast with rising bubbles.
- Sections drift in as guests scroll. All motion is CSS and is off for visitors who choose reduced
  motion; the finished invitation is the default, so nothing depends on the animation or on JavaScript.
- The catalogue now offers these eight plus Heritage. The original ten basic designs are switched off
  once by `migrations/004_invitation_collection.sql`. They stay in the database, every event already
  using one keeps it (the design step still shows it), and an admin can switch any back on.
- Home page: "Finished event websites" shows Nguni, Ribbon and Glitter; "Templates with their own
  character" leads with Nguni, Ribbon, Weave, Terracotta, Glitter and Matcha. The phone's lobola
  invitation now has a cow, in a crest between the two shields (the floating tiles cover the bottom
  of the phone, so it sits at the top).
- Samples suited to each design: a traditional wedding with umembeso (Nguni), a lobola (Terracotta),
  a 21st (Glitter), a matcha brunch (Matcha), a family Christmas lunch and a company year-end
  (Festive), New Year's Eve and an engagement (Cheers).
- `PHOTO-PROMPTS.md` lists prompts for the new templates.

**Checked**
- 123 tests pass, including new ones: only the new collection is offered, retired designs keep working
  for existing events, every animation sits behind the reduced-motion check, and the upgrade path on a
  copy of an existing database.
- Screenshots of every design on desktop and phone, mid-animation and finished, and the home page.

**Waiting on**
- Railway variables: BASE_URL=https://aureliastudios.co.za and APP_ENV=production.
- Photos for the new templates (optional; prompts in PHOTO-PROMPTS.md).

## 2026-11-23: lobola invite, cultural styles, photos of people

**Changes**
- Home page: the phone (Lerato & Sipho) shows a lobola celebration invitation in a cream,
  terracotta and beadwork style, after the owner's references: shield and spears, script names, date,
  time and venue, countdown, RSVP, woven basket and clay pot. The glow, orbit and floating tiles stay.
- Heritage template: seven cultural styles customers can choose (Ndebele, Zulu, Xhosa, Pedi, Venda,
  Tsonga, Swati), each with its own palette (contrast-checked), border pattern and patterned hero. They
  show as "Cultural style" in the design step, can be previewed on the template page, and a style
  picked there carries into the new event.
- Template samples can each have their own photo of people (`static/img/stock/tpl-<template>.jpg`);
  `tools/add_photos.py` files photos named after a template. `PHOTO-PROMPTS.md` has a prompt per
  template for an AI image tool that allows commercial use.

**Checked**
- 118 tests pass. Screenshots of all seven cultural styles, the design step, the template page and the
  home page on desktop, phone and dark mode.

**Waiting on**
- The photos (generated by the owner from PHOTO-PROMPTS.md).
- Railway variables: BASE_URL=https://aureliastudios.co.za and APP_ENV=production.

## 2026-11-23: settings copied from the example file

**Found**
- The live site runs with BASE_URL=http://127.0.0.1:8040 and a non-production APP_ENV: robots.txt
  names that address, static files are served with no-cache, and cookies lack the Secure flag. The
  Railway variables were likely pasted from `.env.example`, which is meant for a local computer.

**Changes**
- An empty or blank variable now counts as not set, so its default applies. Before, `SECURE_COOKIES=`
  (empty, as in `.env.example`) switched secure cookies off.
- On Railway, APP_ENV defaults to production.
- Launch checks warn when cookies aren't secure on an https address.
- `.env.example` says it's for running on a computer, not for pasting into Railway, and no longer
  has an empty SECURE_COOKIES line.

**Checked**
- 114 tests pass.

**Waiting on**
- In Railway: BASE_URL=https://aureliastudios.co.za, APP_ENV=production (or delete it), then the
  launch checks screenshot.

## 2026-11-23: domain live, safer launch checks

**Changes**
- aureliastudios.co.za is live on Railway through Cloudflare DNS (CNAME at the root, DNS only) and
  www redirects to it with a Cloudflare redirect rule (the Railway trial allows one custom domain).
- Launch checks on /admin now also catch settings pasted from the guides with example text still in
  them (`<...>`, `...`, `your-domain`), Resend or SMTP chosen without its keys, PayFast chosen without a
  merchant ID or key, APP_ENV other than production on Railway, and an http:// BASE_URL. They name the
  setting but never show its value, so the box is safe to screenshot.

**Checked**
- 113 tests pass.

**Waiting on**
- BASE_URL=https://aureliastudios.co.za in Railway (edit the existing variable), then a look at the
  launch checks to tidy the other variables.

## 2026-11-23: Aurelia Studios, GoDaddy domain

**Changes**
- The name is now **Aurelia Studios**, to match the domain. It comes from `BRAND_NAME`, so page titles,
  the wordmark ("Aurelia STUDIOS"), emails, receipts and reports all follow.
- The domain is registered at GoDaddy and showing GoDaddy's parked page. GoDaddy's DNS can't point the
  bare domain at Railway, so the deploy guide (part 3) now moves its DNS to Cloudflare (free) with
  GoDaddy-specific steps; the registration stays at GoDaddy.
- The redirect works both ways: whichever of `aureliastudios.co.za` and `www.aureliastudios.co.za` BASE_URL
  names, the other one (and the Railway address) leads there.

**Checked**
- 112 tests pass. The wordmark fits at 320px, 390px and desktop widths without sideways scrolling.

**Open question: PayShap**
- The platform takes payments through PayFast (cards and Instant EFT). No PayFast documentation found
  mentions PayShap. If PayShap is wanted, Ozow, Peach Payments and Stitch offer PayShap payment requests;
  adding one means a new gateway in `services/payments.py` once there is a merchant account with it.

## 2026-11-23: golden-moment colours, new logo, aureliastudios.co.za

**Changes**
- Colours follow the name (Aurelia, the golden moment): warm white and ivory with charcoal text, and a
  classic light gold for the calls to action (glossy, dark text, a soft gold glow). Gold accents stay
  restrained: links and small labels in deeper gold, lines and rings in light metallic gold. Dark mode
  is espresso with gold. The liquid-glass shapes (glass, capsule header, glossy buttons) stay.
- On pricing, only the recommended package's button is gold, so it is the obvious choice.
- Logo: the two rings are light gold, with a sparkle where they meet (the moment) and a small glint;
  "STUDIO" is set in gold. The browser icon shows the mark in gold on a dark tile.
- Emails, notifications and PDF reports use the same palette; the email header shows a gold sparkle.
- Domain: aureliastudios.co.za everywhere (guides, admin launch checks, previews). Once BASE_URL is set
  to it, page views on www. or on the Railway address redirect there (301); payment notifications,
  forms and the health check are never redirected. CANONICAL_REDIRECT=0 turns this off.
- The deploy guide's part 3 lists the exact Railway and Cloudflare records for this domain.

**Checked**
- 111 tests pass (new: redirects to the domain, and nothing redirected before BASE_URL is set).
  Contrast meets WCAG AA in light and dark mode. Checked on desktop and phone, light and dark.

**Waiting on**
- The domain doesn't answer yet. Connect it with the deploy guide, part 3, then set BASE_URL.

## 2026-11-23: liquid-glass look

**Changes**
- The site and the app take an iOS-style "liquid glass" look: a pearl-grey base with white cells
  and soft shadows, frosted glass with a bright rim, and graphite capsule buttons with a glossy top
  edge and a light sweep on hover. Dark mode is near-black with luminous glass and pearl buttons.
- Gold is now a thread rather than a fill: the logo (champagne and silver), the line under section
  headings, the seating and RSVP rings, and a few small icons and links. The serif keyword has a
  champagne-steel-rose sheen.
- The header turns into a floating glass capsule when you scroll. Heroes have a soft pearl light
  field with a fine grain, and the glow drifts slowly (still when reduced motion is on).
- Checkboxes, radios and switches are graphite (pearl in dark mode), with stronger outlines when off.
- Emails and PDF reports follow the new palette.
- Fixed: the hidden "Skip to content" link took 48px at the top of every page.
- Layout, pages and behaviour are unchanged. Event-website templates keep their own designs.

**Checked**
- 108 tests pass. Text contrast meets WCAG AA in light and dark mode. Checked on desktop and phone,
  light and dark: home, pricing, templates, FAQ, sign-up, wizard, dashboard, guests, seating, admin,
  mobile menu and a sample email.

## 2026-11-23: golden-thread colours

**Changes**
- The site's colours move from lilac and pastel to a "golden thread": warm ivory and ink, with a muted
  antique gold used sparingly (logo, links, checked controls, the serif keyword, the thin line under
  headings). Buttons have a pale champagne sheen with dark text. Dark mode is warm charcoal with gold.
- The same palette is applied to the logo, favicon, emails, notifications and PDF reports.
- The home page now features Champagne, Atelier and Heritage first; the large sample is Champagne.
- Layout, pages, behaviour and phone layouts are unchanged. Event-website templates keep their own
  palettes.

**Checked**
- 108 tests pass. Text contrast meets WCAG AA in light and dark mode.

## 2026-11-19 (evening): sign-up, previews, VAT, honest claims

**Changes**
- Sign-up asks for a password, both on `/register` and on the "Create your event" page. Sign-in links
  stay as a second way in.
- Unpaid previews (shared draft links and the organiser's own preview) show a striped "Preview only:
  not published" strip and a watermark across the page, also when printed. The organiser's strip has
  a "Pay to publish" button.
- VAT is only mentioned once `VAT_NUMBER` is set. Until then, prices don't say "VAT incl." and receipts
  are titled "Receipt", not "Tax invoice". Only VAT-registered businesses may charge VAT.
- "Most chosen" became "Recommended" (no sales yet), and "Ten distinct designs" became "Eleven".
- `/robots.txt` and `/sitemap.xml` added. Event websites, dashboards and admin are kept out of search.

**Checked**
- 108 tests pass.

**Waiting on**
- Stock photos for the templates. Fetching them from Unsplash was blocked in the cloud session.
  Either allow it, or download photos and add them with `tools/add_photos.py`.

## 2026-11-19 (later): moved into the GitHub repository

**Changes**
- The project and its full history are now on GitHub at `BarbieCodes4you/Aurelia-Studio`, and work
  continues from there. `START-HERE.md` lists the links, the guides and the launch checklist.

**Checked**
- 106 tests pass after the move.

**Waiting on**
- Railway: deploy from the repository (`DEPLOY-RAILWAY.md`, Part 2).

## 2026-11-19: fewer Railway settings, launch checks

**Changes**
- On Railway the app takes its web address from Railway's generated domain (`RAILWAY_PUBLIC_DOMAIN`)
  and trusts Railway's proxy by itself; the secret key is created once on the `/data` volume. The
  Railway variables come down to `PORT`, `ADMIN_EMAIL`, `ADMIN_PASSWORD` and `ALLOW_SANDBOX_PAYMENTS`.
  `BASE_URL` is only needed once your own domain is connected.
- The client address behind a proxy is now the last `X-Forwarded-For` entry (the one the proxy adds),
  so a visitor can't fake their address to get around rate limits.
- `/admin` shows **Launch checks**: missing volume, web address, `ADMIN_PASSWORD` still set, emails
  not connected, test-mode payments, company details. Each says what to do.
- `DEPLOY-RAILWAY.md` updated: connect GitHub to Claude, generate the domain before adding the volume
  and variables, the shorter variable list.

**Checked**
- 106 tests pass on Python 3.12 and 3.11.
- The production image run the way Railway runs it (volume at `/data`, Railway variables): health
  check ok, the app runs as the `aurelia` user, the secret key is created on the volume, admin sign-in
  works and the launch checks list the remaining steps. Without a volume, the first check warns.

**Waiting on**
- GitHub: connect it to Claude (https://claude.ai/connect-github, install the Claude GitHub App on the
  repository) and send the repository name; then the code goes up and Railway can deploy it.

## 2026-11-17 (later): what the client sees after paying

**Question (from you)**: what does the client face after purchasing? Answered with a walkthrough page
of real screens (pay, confirmation, emails, My events, dashboard, sharing, guest replies, next-morning
email, RSVPs, seating, the guest's table, reports), captured from the full platform in test mode.

**Changes made while walking through it**
- Checkout: Pay buttons sit right under the price on every package card; "VAT incl." no longer splits.
- Emails after paying: the receipt plus one "is live" email (link, Send your invitations, dashboard),
  instead of three overlapping emails at once. "Next steps" goes out the morning after publishing, only
  when something is left to do, using the same list as the dashboard (`scheduler._next_steps`).
  The Share page has "Email me this link" (sends the "Event website link" template on request).
- Invitation counts: guests who replied, or opened their personal link, count as having their
  invitation; reminders count only invited guests who haven't replied; the WhatsApp queue skips
  guests who replied.
- Guest list paste: "Thabo & Lindi Mokoena" becomes one invitation for two. The details step suggests
  an RSVP deadline, and changing it updates the invitation wording.
- Seating floor plan: `pos_y` is now pixels from the top (migration `003_floor_pixels.sql`); tables sit
  three across under the top table, new tables take free places, the floor grows to fit the lowest
  table (no more cut-off rows on big events), cards align by their tops, long names stay on one line
  inside the card (full name on hover), dragging keeps the card under the pointer. Auto-seat gives
  each family its own table first and creates the number of tables chosen during set-up.

**Checked**
- 104 tests pass on Python 3.12 and 3.11.
- Walkthrough in a browser with no script errors; a 60-party event seats into 17 tables with no
  overlapping or cut-off cards.

## 2026-11-17: full platform on Railway

**Decisions (from you)**
- Launch the full platform (not the Netlify static site) on **Railway**, code in a **private GitHub repo**.
- Template gallery photos from free sources.

**Changes**
- Railway-ready: no `VOLUME` line (Railway refuses it), `deploy/entrypoint.py` fixes ownership of the
  root-owned `/data` disk and then runs the app as a normal user, `railway.json` (Dockerfile build,
  `/healthz` health check, restart on failure), `/healthz` endpoint.
- Admin: **Download a backup** (database + uploaded photos in one zip).
- Sample galleries and main photos use real photos once added (`tools/add_photos.py` resizes and files
  them); the static bundle skips image files.
- Fixed: on the create page, changing the occasion caused a script error (data escaped twice).
- `DEPLOY-RAILWAY.md`: GitHub → Railway → domain via Cloudflare DNS → Resend email → PayFast → checklist.

**Checked**
- Production Docker image built and run like Railway (PORT from Railway, root-owned `/data`): health
  check ok, app runs as uid 1000, admin created from variables, client can create an event, payments stay
  in test mode until PayFast is set. 97 tests pass.

**Open**
- GitHub repo name from you → I push the code.
- Photos: Unsplash and Wikimedia both refuse automated downloads from this session's shared address;
  photos from you (zip) go in with `tools/add_photos.py`.

## 2026-11-16 (night): why digital, seating how-to, booking view, photo slots

**Changes**
- Home page: "Why send your invitations this way", just above "Finished event websites": printed
  cards versus one link for 300 guests (printing at about R30 to R50 a card, Bridebook ZA 2025).
- Seating step: "How you'll seat your guests" (replies come in → "Seat everyone automatically" →
  drag or tap to adjust, print or download).
- Full platform, event overview: "Your booking" card (package, amount and date paid, receipt,
  website link and status, online until).
- Photo slots (`app/stock.py`, `static/img/stock/`): weddings, traditional, baby, parties, other.
  Used on the home page occasion tiles and as the main photo in the template samples; the line
  drawings stay until photos are added.

**Open**
- Photos: Unsplash downloads are behind an anti-bot check from this session. Waiting on photos from
  you (see conversation). Unsplash hosts were added to the Default environment's network allowlist.
- 96 tests pass.

## 2026-11-16 (evening): smoother create-your-event, checkout on the site, Aurelia Studio

**Decisions (from you)**
- Name: **Aurelia Studio** (logo shows "Aurelia" with "Studio" set small beside it).
- Packages back at the end; the create page asks occasion, template and names.
- Fewer clicks, and checkout on the website itself, with no "send us your booking" step.
- Seating: keep the "Most hosts plan seating once replies are in…" note, add drawn table types.
- Programme: no "Type" or "Part of"; events over several days get a simple Day 1 / Day 2.
- Gallery: also for photos from the day, added after the event.

**Changes (app and website)**
- Set-up is 8 steps: Details (names, date, venue, extras folded away) · Design · Guests · Programme ·
  Food and drinks · Seating · Extras · Review and pay. Old links to steps 9 and 10 still work.
- No "Save draft" button: the website saves as you type; one "Continue" button per step.
- Guests: type a name and press Enter; add from phone contacts (Chrome on Android); upload Excel or
  CSV (Name/Surname/Mobile/Email/Family columns, or none); paste with "Mokoena family:" headings;
  remove with one tap; or skip and let guests add themselves when they reply.
- Programme: one list for a one-day event; "Add another day" for lobola, traditional and multi-day
  events, each day with its own date, optional venue and items. Item types are worked out from the
  wording (e.g. "Dinner" counts as a meal). The event website shows each day's date.
- Seating: drawn choices for the top table (sweetheart, head table, none) and guest tables (round,
  long, mix), a live room sketch, and the app builds tables from the layout (top table at the front,
  left out of automatic seating).
- Extras: "Someone guests can call on the day" explained and folded away; gallery framed for photos
  now or after the event; dashboard prompts "Share photos from the day" after the event.
- Review and pay: checklist, your details, a Pay button on each package (terms accepted by paying),
  draft link for family, everything else folded away. Website: Pay saves the booking in the background
  and goes straight to PayFast; without PayFast connected yet, a thank-you page says you'll be in touch.
- Bug fixed: spreadsheets with separate Name and Surname columns kept only the first name.

**Checked**
- 93 tests pass (Python 3.11 and 3.13). Website: full browser run-through of all 8 steps (Excel import,
  days, seating, pay with and without PayFast), phone widths for every step, no script errors. App:
  110 page loads on desktop and phone, no errors.

**Open**
- PayFast buttons (until then the website ends on the thank-you page).
- Hosting decision: real checkout that confirms payment and publishes automatically needs the full
  platform on a server (see the recommendation in this conversation).

## 2026-11-16 (later): making it as easy as possible for the client

The 21 pain points from the journey review, fixed in both the hosted app and the Netlify site unless noted.

**Decisions (from you)**
- Hosting: a site never goes offline before one month after the event date (package months still count
  from publishing).
- "We'll set it up for you": a free request; the team replies with a quote. No price on the site yet.
- WhatsApp support button: built, hidden until a number is set (`WHATSAPP_NUMBER`).
- Payments: PayFast.

**Changes**
- Booking on the Netlify site sends itself (details, guest list, photos) through Netlify Forms, shows
  "Sent", and offers "Send my changes" after edits. Falls back to "copy and email" if sending fails.
  Contact and set-up help forms send for real too.
- "Pay now" per package from a PayFast link or a pasted PayFast "Pay Now" button (PayFast addresses only).
- Continue on another device (link carries the draft; photos stay on the first device) and a shareable
  preview link for family (no contact details or guest list). App: signed draft preview link.
- Package chosen on the first screen, "Planning with" switcher on every step, locked steps marked,
  and warnings on the review and package steps when a package wouldn't show something already filled in.
- Quick path: steps 4 to 8 optional with "Skip for now" and "Save and go to review".
- First screen: occasion, matching templates only (a matching one pre-selected), package. No name box;
  the event name fills in from the names ("Lerato & Sipho's wedding").
- Ready-made wording (2 per occasion), "Try another look", sample programme per occasion timed from the
  start time, paste a caterer's menu, paste a guest list (Excel/Sheets/notes; duplicates skipped).
  Guest list options folded under "More options".
- Seating: "Set up my tables now" is optional; the seating editor seats everyone automatically, keeping
  families and groups together, and reports anyone who doesn't fit.
- Review step: checklist (needed vs nice to have) with links.
- App sign-up: name and email on the create page, no password needed; sign-in links by email; password
  optional on registration (migration `002_login_links.sql`).
- App: WhatsApp invitation and reminder queue (one guest at a time, progress, skip, broadcast-list guide);
  "Next steps" cards on the event overview; reminders on WhatsApp from the RSVPs page.
- Trust: demo testimonials removed (section hidden until real reviews exist), social links and WhatsApp
  shown only when set, "We'll set it up for you" page linked from home, create, pricing, package step and
  footer.
- Bug fixes found on the way: blank starter rows in Programme and Menu counted as items and blocked
  saving (app and static); a contact form button stayed disabled after a validation error (static); a
  test used SQL syntax older SQLite rejects.
- `GO-LIVE-GUIDE.md`: Netlify (forms, email notifications) and PayFast (account, buttons, requests).

**Checked**
- 89 tests pass on Python 3.11 and 3.13.
- Static site, in a browser against a stand-in for Netlify Forms: 25 checks covering the whole journey,
  booking with photo and guest list received, continue and preview links on a second device, broken
  link message, both forms, "Pay now" button. No script errors.
- App: 110 page loads (marketing, sign-in, wizard steps, share, WhatsApp queue, seating, guests, RSVPs)
  on desktop and phone, no errors, no sideways scrolling.

**Open**
- PayFast account and buttons (see `GO-LIVE-GUIDE.md`), then rebuild with them.
- On Netlify: enable form detection and add an email notification (guide, part 1).
- WhatsApp number and social links, when you have them.
- Legal review, company details, real reviews (unchanged from before).

## 2026-11-16: first public hosting (static site on Netlify)

**Decisions**
- Host the **newer static site** built from the project (`tools/export_preview.py`), not the older
  brochure-only zip (`aurelia-website.zip`), whose "Create your event" only said "email us". The static
  site includes the full 10-step create journey, package choice and booking request.
- Host on **Netlify Drop** (free, https, own domain can be added later).
- The full platform app (accounts, RSVPs, dashboards, emails, PayFast) stays for a later phase on a
  paid host with a disk (Railway, Render or a VPS).

**Changes**
- `tools/export_preview.py`: new `--standalone` option writes `index.html` as a complete HTML
  document (doctype, charset, viewport, description, favicon, `<body class="site">`). Without it the
  page was a fragment meant for a Claude Artifact, and on a normal host the `site` body class was
  never set (script ran before `<body>` existed).
- `tools/make_bundle.py`: skips `dist/` and `preview_build/` so build output never enters the bundle.
- `.gitignore`: `dist/`. `README.md`: how to build for a static host.
- Added this log.

**Checked**
- 70 tests pass.
- Static build: all main pages load with no script errors on desktop and phone (no sideways scroll);
  the create journey runs from step 1 to "Booking request ready".

**Open**
- Payment link per package (`preview_site/payment_links.json`): empty, so the booking page says
  "Online payment opens soon". Add the links and rebuild to show "Pay now".
- Items listed under "Still to confirm before launch" in `README.md` (brand, domain, company
  details, legal review, testimonials, social links, package limits).
