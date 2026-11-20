"""Draw the Susuyan AR card (Module 7) as tools/ar/card.svg.

The phone camera recognises this picture, so it needs lots of uneven, high-contrast detail and
no large plain areas: a busy picture-book scene, a linangkit border, and small motifs scattered
with a fixed random seed (so the card comes out the same every time it's generated).
Then open tools/ar/compile.html to turn it into card.png and card.mind.

Run:  python tools/ar/make_card.py
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import make_placeholder_art as art  # noqa: E402  (reuses the same characters and palette)

W, H = 1600, 1131  # A5 landscape proportions
OUT = Path(__file__).resolve().parent / "card.svg"


def border(w, h, band=46):
    """Black velvet frame with a gold-and-red diamond (linangkit) band all the way round."""
    parts = [f'<rect width="{w}" height="{h}" fill="{art.VELVET}"/>']
    step = 40
    for x in range(0, w, step):
        for y in (band / 2, h - band / 2):
            parts.append(_diamond(x + step / 2, y, (x // step) % 2))
    for y in range(step, h - step, step):
        for x in (band / 2, w - band / 2):
            parts.append(_diamond(x, y + step / 2, (y // step) % 2))
    return "".join(parts)


def _diamond(cx, cy, odd):
    r = 15 if odd else 10
    colour = art.RED if odd else art.GOLD
    return f'<path d="M{cx} {cy - r} {cx + r} {cy} {cx} {cy + r} {cx - r} {cy}Z" fill="{colour}"/>'


def scene(w, h):
    """The picture inside the border: Mount Kinabalu, paddy terraces, a longhouse and the children."""
    return art.svg(
        art.sky(gid="cardsky", w=1200, h=760), art.sun(1060, 110, 54), art.cloud(180, 120), art.cloud(560, 80, 0.9),
        art.cloud(860, 170, 0.7),
        art.g(art.kinabalu(0, 0, 1.15), 700, 460),
        '<g transform="translate(0 0) scale(1.5 1.2)">' + art.terraces(420, pid="cardterr") + '</g>',
        art.longhouse(130, 420, 0.95), art.palm(1150, 600, 0.9), art.tree(330, 560, 0.8, nunuk=True),
        art.kinoingan(560, 700, 0.95, arms="wave", mouth="open"),
        art.huminodun(700, 700, 0.95, arms="wave", mouth="open"),
        art.person(840, 702, 0.8, outfit="tunic", skin=art.SKINS[1], hair="short", headwear="siga",
                   accent="#2f6fb5", arms="up", mouth="open"),
        art.bobohizan(990, 704, 0.8),
        art.gong(1080, 680, 0.8), art.jar(420, 690, 0.8), art.sompoton(250, 700, 0.8), art.wakid(1180, 700, 0.7),
        w=1200, h=760,
    )


def scattered_motifs(rng, count, area):
    """Small motifs in random spots and sizes: they give the camera many distinct points to lock onto."""
    makers = [art.rice_stalk, art.gong, art.jar, art.sompoton, art.wakid]
    x0, y0, x1, y1 = area
    parts = []
    for _ in range(count):
        maker = rng.choice(makers)
        parts.append(maker(rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(0.35, 0.6)))
    parts.append(art.sparkles([(rng.uniform(x0, x1), rng.uniform(y0, y1)) for _ in range(count)]))
    return "".join(parts)


def title(w):
    return (
        f'<text x="{w / 2}" y="1040" text-anchor="middle" font-family="Baloo 2, Nunito, sans-serif" '
        f'font-size="104" font-weight="800" fill="{art.GOLD}" stroke="{art.INK}" stroke-width="5" '
        f'paint-order="stroke">Susuyan</text>'
        f'<text x="{w / 2 + 330}" y="1035" text-anchor="start" font-family="Nunito, sans-serif" font-size="40" '
        f'font-weight="800" fill="#fff">AR card</text>'
    )


def card():
    rng = random.Random(2026)
    inner = scene(W, H).replace('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 760">', "").replace("</svg>", "")
    body = (
        border(W, H)
        + '<rect x="70" y="70" width="1460" height="880" rx="28" fill="#fff" stroke="#f2b705" stroke-width="8"/>'
        + f'<g transform="translate(80 80) scale({1440 / 1200} {860 / 760})">{inner}</g>'
        + f'<g transform="translate(0 0)">{scattered_motifs(rng, 26, (110, 120, 1490, 900))}</g>'
        + scattered_motifs(rng, 14, (90, 975, 520, 1075))
        + scattered_motifs(rng, 14, (1180, 975, 1510, 1075))
        + title(W)
    )
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{body}</svg>\n'


if __name__ == "__main__":
    OUT.write_text(card(), encoding="utf-8")
    print(f"Wrote {OUT}")
