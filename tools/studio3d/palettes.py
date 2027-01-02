"""The colours each template's art is made in. a, b: the two main colours; metal; w: paper/porcelain; more per design."""
P = {
    "festive": {
        "candy-cane": dict(a="#C8102E", b="#1F5C3A", metal="gold", w="#FFF6EA", finish="lacquer", c="#F7E7CF"),
        "evergreen": dict(a="#B3122B", b="#1F6B4A", metal="gold", w="#FFF6EA", finish="lacquer", c="#E9C877"),
        "frost": dict(a="#2F6FAE", b="#BFD6EC", metal="silver", w="#FFFFFF", finish="lacquer", c="#E6F0FA")},
    "matcha": {
        "matcha-pink": dict(a="#F28BA8", b="#8C9C4A", metal="softgold", w="#FFFBF6", finish="jelly", c="#FFD5DE"),
        "strawberry": dict(a="#E9566C", b="#93A856", metal="softgold", w="#FFF7F4", finish="jelly", c="#FFC7CD"),
        "butter": dict(a="#F2BE45", b="#8C9C4A", metal="softgold", w="#FFFBEF", finish="jelly", c="#FFEDB5")},
    "heritage": {
        "ochre": dict(a="#C0702E", b="#1F3A73", metal="gold", w="#FFF6E6", finish="enamel", m=["#C0702E", "#1F3A73", "#D9A441", "#8E3B22", "#1E2140", "#FFF6E6"]),
        "emerald": dict(a="#B8892F", b="#0E5A43", metal="gold", w="#FFFDF6", finish="enamel", m=["#B8892F", "#0E5A43", "#D9B45F", "#7A2E1E", "#0F2A22", "#FFFDF6"]),
        "royal": dict(a="#C4572F", b="#5B1F63", metal="gold", w="#FFFAF6", finish="enamel", m=["#C4572F", "#5B1F63", "#E0A63C", "#A12A5A", "#2C1430", "#FFFAF6"]),
        "ndebele": dict(a="#D62828", b="#1D5FB8", metal="gold", w="#FFFFFF", finish="enamel", m=["#D62828", "#F2B705", "#1D5FB8", "#2E8B57", "#111111", "#FFFFFF"]),
        "zulu": dict(a="#C1272D", b="#1B3F8B", metal="gold", w="#FFFFFF", finish="enamel", m=["#C1272D", "#F2C200", "#1B3F8B", "#2F8F46", "#151515", "#FFFFFF"]),
        "xhosa": dict(a="#C8642A", b="#1FA6A0", metal="gold", w="#FFFDF6", finish="enamel", m=["#C8642A", "#EFE3C8", "#1FA6A0", "#B23A2E", "#111111", "#FFFFFF"]),
        "pedi": dict(a="#E0338A", b="#19A9B0", metal="gold", w="#FFFFFF", finish="enamel", m=["#E0338A", "#F5B700", "#19A9B0", "#2D4FB0", "#1B2A4A", "#FFFFFF"]),
        "venda": dict(a="#D7262E", b="#2457C5", metal="gold", w="#FFFFFF", finish="enamel", m=["#D7262E", "#F4C20D", "#2457C5", "#229A4C", "#141414", "#FFFFFF"]),
        "tsonga": dict(a="#E8478B", b="#7A3FA0", metal="gold", w="#FFFFFF", finish="enamel", m=["#E8478B", "#F7C531", "#1C6FC2", "#2FA36B", "#7A3FA0", "#FFFFFF"]),
        "swati": dict(a="#C0262D", b="#2B2622", metal="gold", w="#FFFFFF", finish="enamel", m=["#C0262D", "#F2C200", "#2B5CB0", "#2E7D46", "#141414", "#FFFFFF"])},
    "nguni": {
        "brown-hide": dict(a="#8A5230", b="#D9B58A", metal="gold", w="#FFF8EC", finish="leather", hide=("#F3E9DA", "#6B3F22", "#2E1A10")),
        "black-hide": dict(a="#2E2823", b="#BBA98F", metal="gold", w="#FFFDF6", finish="leather", hide=("#F4F0E8", "#2A231E", "#0E0B09")),
        "golden-hide": dict(a="#B6733A", b="#E8C592", metal="gold", w="#FFF8EC", finish="leather", hide=("#F7EBD8", "#B0702F", "#7A4518"))},
    "ribbon": {
        "olive": dict(a="#76864A", b="#DCCFA8", metal="gold", w="#FFFDF5", finish="satin", satin="#7E8F4C"),
        "burgundy": dict(a="#8A2434", b="#EBC9C6", metal="gold", w="#FFFBF8", finish="satin", satin="#8E2536"),
        "blush": dict(a="#E597A9", b="#F6D9DE", metal="rose", w="#FFFFFF", finish="satin", satin="#EFA3B5"),
        "powder": dict(a="#85ABD4", b="#DCE8F4", metal="silver", w="#FFFFFF", finish="satin", satin="#8FB4DC")},
    "weave": {
        "sunset": dict(a="#E4572E", b="#F49BB4", metal="gold", w="#FFF3EC", finish="clay", yarn=["#C8102E", "#E4572E", "#F58A3C", "#F49BB4", "#8E1B3A", "#FFD3C0"]),
        "indigo": dict(a="#2B50AA", b="#9EC1E8", metal="gold", w="#F6F8FF", finish="clay", yarn=["#14213D", "#2B50AA", "#5F8BD6", "#9EC1E8", "#E9C46A", "#E4EAF7"]),
        "earth": dict(a="#B5651D", b="#E3B47A", metal="gold", w="#FFF6E8", finish="clay", yarn=["#5A3118", "#B5651D", "#D98E4A", "#E3B47A", "#7A2E1E", "#F6E4C8"])},
    "teddy": {
        "sage": dict(a="#93AC81", b="#EBD6B4", metal="softgold", w="#FFFDF5", finish="clay", c="#F6E3C6"),
        "baby-blue": dict(a="#8FB8E6", b="#F4E4C4", metal="softgold", w="#FFFFFF", finish="clay", c="#D5E6F8"),
        "blush": dict(a="#F0A6B8", b="#F4E1C6", metal="rose", w="#FFFFFF", finish="clay", c="#FBDCE3")},
    "reveal": {
        "pink-blue": dict(a="#F47FAA", b="#62AEF2", metal="gold", w="#FFFFFF", finish="jelly"),
        "pastel": dict(a="#F8B2CB", b="#A3CEF5", metal="silver", w="#FFFFFF", finish="jelly"),
        "bows-bowties": dict(a="#EC8DAB", b="#2F5288", metal="gold", w="#FFFFFF", finish="jelly")},
    "glitter": {
        "silver": dict(a="#FF5FA8", b="#C9CDD8", metal="chrome", w="#FFFFFF", finish="lacquer", foil="#F0F1F6", foil_low="#3B3A4C"),
        "gold": dict(a="#1F1A12", b="#F2E2BC", metal="gold", w="#FFF8E8", finish="lacquer", foil="#FFCB6B", foil_low="#3A2408"),
        "pink": dict(a="#EE4C98", b="#C9CDD8", metal="chrome", w="#FFFFFF", finish="lacquer", foil="#FF86BC", foil_low="#5A0E34")},
    "cheers": {
        "midnight": dict(a="#2C4BA8", b="#F4E3B8", metal="gold", w="#FFF8E8", finish="lacquer"),
        "burgundy": dict(a="#A3213B", b="#F5DFC0", metal="gold", w="#FFF6EA", finish="lacquer"),
        "emerald": dict(a="#14805C", b="#EAD9A8", metal="gold", w="#FFF8E8", finish="lacquer"),
        "champagne": dict(a="#D9AE5B", b="#F0E2C4", metal="gold", w="#FFFDF6", finish="lacquer")},
    "memorial": {
        "ivory": dict(a="#C9B187", b="#DDE3E8", metal="softgold", w="#FFFFFF", finish="porcelain"),
        "midnight": dict(a="#CDB27C", b="#5B6E8C", metal="softgold", w="#FFFFFF", finish="porcelain"),
        "lavender": dict(a="#A08CC2", b="#E3DDEE", metal="silver", w="#FFFFFF", finish="porcelain"),
        "sage": dict(a="#94A985", b="#DCE3D6", metal="softgold", w="#FFFFFF", finish="porcelain")},
}
