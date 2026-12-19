# Aurelia Studios: start here

Everything for Aurelia Studios now lives in this repository, and future work happens here.

## What this is

A platform where clients choose a template, add their event details, pay once through Paystack and get
an event website. It covers RSVPs, the guest list, seating, menus, the programme, WhatsApp invitations,
emails and reports, plus an admin area for us. It runs on Python's standard library, with no packages to
install, and stores data in SQLite on a disk mounted at `/data`.

## Links

| What | Where |
| --- | --- |
| Code (this repository) | https://github.com/BarbieCodes4you/Aurelia-Studio |
| Preview of the marketing site and templates | https://claude.ai/artifact/UNdUTWgjEoM9xw9M4dLCqT |
| What a client sees after paying (walkthrough) | https://claude.ai/artifact/17TyBLy7hTbFn9UbuMPuEi |
| Live site on Railway | https://aurelia-studio-production.up.railway.app |
| Own domain | **aureliastudios.co.za**, registered at GoDaddy (to connect: `DEPLOY-RAILWAY.md`, part 3) |

The two preview links are private until you share them from the page's Share menu.

## Guides in this repository

- `DEPLOY-RAILWAY.md`: **the launch guide**, covering Railway, domain, email and Paystack, step by step
- `PROJECT-LOG.md`: decisions, changes and open items, newest first
- `README.md`: how the code is organised, settings, and business details
- `GO-LIVE-GUIDE.md`: an older, simpler route (static site on Netlify), kept for reference
- `AURELIA-COMPLETE.md`: the whole project bundled into one file

## Launch checklist

**1. Code on GitHub** ✅ done (19 Nov 2026)

**2. Railway: get it running** (see `DEPLOY-RAILWAY.md` Part 2)
- [x] New Project → Deploy from GitHub repo → **Aurelia-Studio**
- [x] Settings → Networking → **Generate Domain**. The domain's port must match `PORT` (8040);
      a mismatch shows "Application failed to respond".
- [x] Add a **Volume** with mount path **`/data`**. Without it, all data is lost on every update.
- [x] Variables → Raw Editor: `PORT=8040`, `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `ALLOW_SANDBOX_PAYMENTS=1`
- [x] Sign in at `/login`, open `/admin` and follow **Launch checks**. `ADMIN_PASSWORD` deleted.
- [ ] Test the full journey with the test checkout: create an event, pay, see it go live, RSVP as a guest

**3. Domain** (Part 3)
- [x] Domain bought: **aureliastudios.co.za** (GoDaddy)
- [x] DNS moved to Cloudflare; `aureliastudios.co.za` and `www.aureliastudios.co.za` added as Custom Domains in Railway
- [x] `BASE_URL=https://aureliastudios.co.za` (the Railway address and www. redirect there)

**4. Email through Resend** (Part 4)
- [x] Domain verified in Resend (account contact2bbgroup, region Ireland, records added through Cloudflare) and API key created (15 Dec 2026)
- [x] `EMAIL_PROVIDER=resend`, `RESEND_API_KEY`, `EMAIL_FROM`, `EMAIL_REPLY_TO` set
- [x] Test email received (`/admin/emails` → open an email → **Send test to me**)

**5. Paystack** (Part 5)
- [x] Test Webhook URL in Paystack (Developers → API configuration → Test → Legacy API keys):
      `https://aureliastudios.co.za/webhooks/payments/paystack`
- [x] `PAYMENT_GATEWAY=paystack`, `PAYSTACK_SECRET_KEY=sk_test_...`; a test-card payment published an event by itself (19 Dec 2026)
- [ ] Go live: Live Webhook URL, `PAYSTACK_SECRET_KEY=sk_live_...` (business must be activated in Paystack)
- [ ] **Delete `ALLOW_SANDBOX_PAYMENTS`** so nobody can publish without paying

**6. Before announcing**
- [x] Company address and information officer set (`VAT_NUMBER` once VAT-registered)
- [ ] Legal pages reviewed by someone qualified: `/privacy`, `/terms`, `/refunds`
- [ ] Package limits checked at `/admin/packages`
- [ ] Optional: `WHATSAPP_NUMBER`, social links, real customer reviews
- [ ] First backup downloaded (`/admin` → **Download a backup**), then weekly

## Known gaps (from README)

- Custom domains for Signature clients are advertised, but connecting a client's domain is still manual.
- Uploads are stored on the Railway volume only. There is no cloud storage yet.
