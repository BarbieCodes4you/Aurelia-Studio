-- Testimonials: real words from hosts. A host who paid for a website writes one on /dashboard/review, or the team
-- types in one a host sent by email or WhatsApp after the host agreed to publication. Nothing shows on the website
-- until the team approves it, and a host can change or take down their own at any time.
CREATE TABLE testimonials (
  id INTEGER PRIMARY KEY,
  user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,   -- NULL when the team added it
  event_id INTEGER REFERENCES events(id) ON DELETE SET NULL, -- the paid event it is about, if known
  quote TEXT NOT NULL,
  name TEXT NOT NULL,                       -- as the host chose to sign it, e.g. "Thandi M."
  occasion TEXT NOT NULL DEFAULT '',        -- e.g. "Wedding"
  city TEXT NOT NULL DEFAULT '',
  rating INTEGER CHECK (rating IS NULL OR rating BETWEEN 1 AND 5),
  status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','approved','hidden')),
  source TEXT NOT NULL DEFAULT 'customer' CHECK (source IN ('customer','team')),
  source_note TEXT NOT NULL DEFAULT '',     -- team-added: where the words came from (never shown)
  featured INTEGER NOT NULL DEFAULT 0,
  consent_at TEXT NOT NULL,                 -- when the host agreed to the words being shown with their name
  approved_at TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
CREATE INDEX idx_testimonials_status ON testimonials(status, featured);
CREATE INDEX idx_testimonials_user ON testimonials(user_id);

-- The post-event email asks how it went: the request goes under its thank-you button, if an edit hasn't removed it.
UPDATE email_templates
SET body = replace(body, '[button: Send a thank-you | {{comms_url}}]',
  '[button: Send a thank-you | {{comms_url}}]' || char(10) || char(10)
  || 'How did we do? A few words from you help other hosts choose, and we only show them with your permission.'
  || char(10) || char(10) || '[button: Share your experience | {{review_url}}]'),
  updated_at = strftime('%Y-%m-%dT%H:%M:%S+00:00', 'now')
WHERE key = 'post_event' AND body LIKE '%[button: Send a thank-you | {{comms_url}}]%' AND body NOT LIKE '%review_url%';
