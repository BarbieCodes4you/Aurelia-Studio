-- Products sold alongside event websites (camera-cover phone sleeves, QR and NFC table tags...).
-- Rows are added by catalog.ensure_catalog(); after that the admin owns names, prices and visibility.
-- Requests for products arrive in support_requests with topic 'products'.
CREATE TABLE IF NOT EXISTS products (
  id INTEGER PRIMARY KEY,
  slug TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  summary TEXT NOT NULL DEFAULT '',
  description TEXT NOT NULL DEFAULT '',
  price_cents INTEGER NOT NULL DEFAULT 0,      -- 0 = price on request
  unit TEXT NOT NULL DEFAULT '',               -- what the price buys, e.g. "pack of 10"
  art TEXT NOT NULL DEFAULT '',                -- which drawing to show
  sort INTEGER NOT NULL DEFAULT 0,
  featured INTEGER NOT NULL DEFAULT 0,         -- shown on the home page
  active INTEGER NOT NULL DEFAULT 1,
  updated_at TEXT
);
