-- Package prices confirmed by the owner on 6 December 2026: Essential R7,780, Premium R12,860, Signature R19,820.
-- New catalogues get these from catalog.py; this sets them once on the live catalogue. Orders already placed keep
-- the amount they were charged. Later changes are made in Admin -> Packages.
UPDATE packages SET price_cents = 778000 WHERE code = 'essential';
UPDATE packages SET price_cents = 1286000 WHERE code = 'premium';
UPDATE packages SET price_cents = 1982000 WHERE code = 'signature';
