-- Nguni becomes "Traditional wedding" (a name that fits every culture), unless the admin renamed it,
-- and Terracotta is no longer offered (events already using it keep it; the admin can switch it back on).
UPDATE templates SET name = 'Traditional wedding',
  description = 'A cowhide envelope sealed in gold wax opens, and your invitation card rises out of it, framed by dried pampas and woven baskets. For traditional weddings, lobola, umembeso and family celebrations.'
 WHERE slug = 'nguni' AND name = 'Nguni';
UPDATE templates SET active = 0 WHERE slug = 'terracotta';
