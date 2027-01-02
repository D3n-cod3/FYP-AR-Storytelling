"""Draw the Susuyan AR card (Module 7) as tools/ar/card.svg.

The phone camera recognises this picture, so it needs lots of uneven, high-contrast detail and
no large plain areas: a detailed picture-book scene, a linangkit border, and rows of cultural
objects in the bottom band. Nothing is drawn over the characters.
The drawings come from make_placeholder_art.py, the same ones the website uses. Changing any of them
and rerunning this script changes the card: open tools/ar/compile.html afterwards to make card.png and
card.mind again, always both together, and print the new card.

Run:  python tools/ar/make_card.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import make_placeholder_art as art  # noqa: E402  (reuses the same characters and palette)

W, H = 1600, 1131  # A5 landscape proportions
SCENE_W, SCENE_H = 1200, 721  # same proportions as the picture frame, so nothing is stretched
OUT = Path(__file__).resolve().parent / "card.svg"


def border(w, h, band=46):
    """Black velvet frame with a gold-and-red diamond (linangkit) band all the way round."""
    parts = [f'<rect width="{w}" height="{h}" fill="{art.VELVET}"/>']
    step = 40
    for x in range(0, w, step):
        for y in (band / 2, h - band / 2):
            parts.append(_diamond(x + step / 2, y, (x // step) % 2))
    rows = 28  # spaces down each side, chosen so the pattern meets the corner diamonds evenly
    for i in range(1, rows):
        y = band / 2 + i * (h - band) / rows
        parts.append(_diamond(step / 2, y, i % 2) + _diamond(w - step / 2, y, (i + 1) % 2))
    return "".join(parts)


def _diamond(cx, cy, odd):
    r = 15 if odd else 10
    colour = art.RED if odd else art.GOLD
    return f'<path d="M{cx} {cy - r:.1f} {cx + r} {cy:.1f} {cx} {cy + r:.1f} {cx - r} {cy:.1f}Z" fill="{colour}"/>'


def scene():
    """The picture inside the border: Mount Kinabalu, paddy terraces, a Dusun house, Nunuk Ragang and the characters."""
    return "".join((
        art.sky(gid="cardsky", w=SCENE_W, h=SCENE_H), art.sun(1085, 95, 48), art.cloud(150, 105), art.cloud(420, 75, 0.9),
        art.cloud(850, 120, 0.8),
        art.kinabalu(610, 512, 1.3),
        '<g transform="scale(1.5 1.2)">' + art.terraces(420, pid="cardterr") + '</g>',
        art.longhouse(160, 440, 1.0), art.tree(1050, 530, 1.0, nunuk=True),
        art.gong(82, 672, 0.85), art.jar(207, 690, 0.8),
        art.village_boy(328, 696, 0.82, arms="up", mouth="open"),
        art.kinoingan(440, 696, 0.98, arms="wave", mouth="open"),
        art.suminundu(565, 696, 0.98),
        art.huminodun(685, 696, 0.88, arms="wave", mouth="open"),
        art.unduk_ngadau(805, 696, 0.92),
        art.bobohizan(918, 696, 0.92),
        art.village_girl(1032, 696, 0.82, arms="up", mouth="open"),
        art.wakid(1142, 692, 0.9),
    ))


# Small sparkles in the open sky (scene coordinates), placed by hand so none touch the
# characters, the mountain, the sun or the clouds.
SKY_SPARKLES = [(50, 45), (285, 45), (300, 190), (60, 215), (620, 60), (960, 50), (930, 215), (1150, 205), (250, 290), (700, 130)]


def motif_row(x, y):
    """A tidy row of cultural objects for the bottom band: paddy, gong, tapai jar, sompoton, wakid."""
    return (art.rice_stalk(x, y, 0.58) + art.gong(x + 98, y - 10, 0.74, stand=False) + art.jar(x + 198, y - 2, 0.6)
            + art.sompoton(x + 300, y - 2, 0.58) + art.wakid(x + 390, y - 6, 0.84))


def title(w):
    return (
        f'<text x="{w / 2}" y="1022" text-anchor="middle" font-family="Arial Black, Arial, sans-serif" '
        f'font-size="86" font-weight="800" fill="{art.GOLD}" stroke="{art.INK}" stroke-width="5" '
        f'paint-order="stroke">Susuyan</text>'
        f'<text x="{w / 2}" y="1068" text-anchor="middle" font-family="Arial, sans-serif" font-size="34" '
        f'font-weight="800" fill="#fff" letter-spacing="2">AR card</text>'
    )


def card():
    body = (
        border(W, H)
        # The scene, clipped to the frame so nothing spills onto the border, with the sky
        # sparkles drawn in the same coordinates so they line up with it.
        + '<clipPath id="frame"><rect x="74" y="74" width="1452" height="872" rx="24"/></clipPath>'
        + f'<g clip-path="url(#frame)"><g transform="translate(74 74) scale({1452 / SCENE_W})">{scene()}{art.sparkles(SKY_SPARKLES)}</g></g>'
        + '<rect x="70" y="70" width="1460" height="880" rx="28" fill="none" stroke="#f2b705" stroke-width="8"/>'
        # Bottom band: objects on either side of the title, nothing on top of the picture.
        + motif_row(122, 1076) + motif_row(1088, 1076)
        + title(W)
    )
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{body}</svg>\n'


if __name__ == "__main__":
    OUT.write_text(card(), encoding="utf-8")
    print(f"Wrote {OUT}")
