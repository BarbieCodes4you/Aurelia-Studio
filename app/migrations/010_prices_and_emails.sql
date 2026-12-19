-- Prices and guest-email allowances confirmed by the owner on 19 December 2026:
-- Essential R7,780 (unchanged), Premium R9,860 with 600 guest emails, Signature R12,670 with 1,500 guest emails.
-- New catalogues get these from catalog.py; this sets them once on the live catalogue. Orders already placed keep
-- the amount they were charged. Later changes are made in Admin -> Packages.
UPDATE packages SET price_cents = 986000 WHERE code = 'premium';
UPDATE packages SET price_cents = 1267000 WHERE code = 'signature';
UPDATE packages SET limits = json_set(COALESCE(NULLIF(limits, ''), '{}'), '$.email_sends', 600) WHERE code = 'premium';
UPDATE packages SET limits = json_set(COALESCE(NULLIF(limits, ''), '{}'), '$.email_sends', 1500) WHERE code = 'signature';
