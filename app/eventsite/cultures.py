"""Heritage: one traditional wedding invitation, in an edition for each culture.

Each edition opens on a medallion of glass beads in that culture's own pattern, with an emblem from the culture's wedding
dress at its centre, strands that swing, a band of beadwork that runs on down the page and (where a source confirmed it)
the culture's own word for the wedding. The beadwork and the emblems are modelled in tools/studio3d (beads.js draws the
patterns, h2.py threads the beads and shapes the emblems).

What each edition draws on (researched November 2026; colours are motifs, not a fixed code, since
meanings vary by region and family):
- Ndebele: painted geometric walls, bold colour outlined in black; the nguba blanket's broad
  stripes; isigolwani beaded hoops.
- Zulu: beadwork in triangles and diamonds; the isicholo, the wide hat married women wear; umabo,
  the traditional wedding.
- Xhosa: umbhaco cloth, cream or ochre, edged in black braid; beaded collars; umtshato, marriage.
- Pedi: turquoise, bright pink and yellow, with blue and white; ribbon-trimmed cloths; lenyalo.
- Venda: minwenda cloth, stripes of red, yellow, green and blue between bold black lines; the
  ngoma drum; mbingano.
- Tsonga: the xibelani, a gathered skirt in pink, yellow, purple, blue and green that shakes when
  the wearer dances; vukati, marriage.
- Swati: emahiya, red cloth printed in white; the shield and spears; umtsimba, the wedding.
"""
from __future__ import annotations

# word for the wedding (only where a source confirmed it) and the line under it
WORDS = {
    "ndebele": ("", "An Ndebele traditional wedding"),
    "zulu": ("Umabo", "A Zulu traditional wedding"),
    "xhosa": ("Umtshato", "A Xhosa traditional wedding"),
    "pedi": ("Lenyalo", "A Pedi traditional wedding"),
    "venda": ("Mbingano", "A Venda traditional wedding"),
    "tsonga": ("Vukati", "A Tsonga traditional wedding"),
    "swati": ("Umtsimba", "A Swati traditional wedding"),
    "classic": ("", "A traditional wedding"),
}
