-- Customers can add a profile photo on /account; it shows in the header menu and the dashboard.
-- The file lives in storage under avatars/; this holds its key (NULL = initials are shown instead).
ALTER TABLE users ADD COLUMN avatar_key TEXT;
