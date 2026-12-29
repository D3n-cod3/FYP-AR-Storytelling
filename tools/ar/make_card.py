"""Draw the Susuyan AR card (Module 7) as tools/ar/card.svg.

The phone camera recognises this picture, so it needs lots of uneven, high-contrast detail and
no large plain areas: a detailed picture-book scene, a linangkit border, and rows of cultural
objects in the bottom band. Nothing is drawn over the characters.
Then open tools/ar/compile.html to turn it into card.png and card.mind.

Run:  python tools/ar/make_card.py
"""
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
        # The printed card still shows the older Bobohizan drawing. Rerunning this script changes the card,
        # so card.mind must then be compiled again and the new card printed.
        art.bobohizan(990, 704, 0.8),
        art.gong(1080, 680, 0.8), art.jar(420, 690, 0.8), art.sompoton(250, 700, 0.8), art.wakid(1180, 700, 0.7),
        w=1200, h=760,
    )


# Small sparkles in the open sky (scene coordinates), placed by hand so none touch the
# characters, the mountain, the sun or the clouds.
SKY_SPARKLES = [(60, 60), (330, 40), (420, 220), (260, 250), (90, 290), (960, 40), (1150, 260), (1000, 270)]


def motif_row(xs, y, scale=0.5):
    """A tidy row of cultural objects for the bottom band: rice, gong, jar, sompoton, wakid."""
    makers = [art.rice_stalk, art.gong, art.jar, art.sompoton, art.wakid]
    return "".join(make(x, y, scale) for make, x in zip(makers, xs))


def title(w):
    return (
        f'<text x="{w / 2}" y="1022" text-anchor="middle" font-family="Arial Black, Arial, sans-serif" '
        f'font-size="86" font-weight="800" fill="{art.GOLD}" stroke="{art.INK}" stroke-width="5" '
        f'paint-order="stroke">Susuyan</text>'
        f'<text x="{w / 2}" y="1068" text-anchor="middle" font-family="Arial, sans-serif" font-size="34" '
        f'font-weight="800" fill="#fff" letter-spacing="2">AR card</text>'
    )


def card():
    inner = scene(W, H).replace('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 760">', "").replace("</svg>", "")
    sky = art.sparkles(SKY_SPARKLES)
    body = (
        border(W, H)
        + '<rect x="70" y="70" width="1460" height="880" rx="28" fill="#fff"/>'
        # The scene, clipped to the white frame so nothing spills onto the border, with the sky
        # sparkles drawn in the same coordinates so they line up with it.
        + '<clipPath id="frame"><rect x="74" y="74" width="1452" height="872" rx="24"/></clipPath>'
        + f'<g clip-path="url(#frame)"><g transform="translate(80 80) scale({1440 / 1200} {860 / 760})">{inner}{sky}</g></g>'
        + '<rect x="70" y="70" width="1460" height="880" rx="28" fill="none" stroke="#f2b705" stroke-width="8"/>'
        # Bottom band: objects on either side of the title, nothing on top of the picture.
        + motif_row([150, 240, 330, 420, 500], 1078)
        + motif_row([1100, 1190, 1280, 1370, 1450], 1078)
        + title(W)
    )
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{body}</svg>\n'


if __name__ == "__main__":
    OUT.write_text(card(), encoding="utf-8")
    print(f"Wrote {OUT}")
