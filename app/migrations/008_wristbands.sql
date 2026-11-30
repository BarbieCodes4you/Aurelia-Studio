-- Guest wristbands replace the NFC tap tags among the extras. Wristbands are added on start (catalog.py);
-- the NFC product is removed from the live catalogue here. Quote requests that named it keep their text.
DELETE FROM products WHERE slug = 'nfc-tags';
