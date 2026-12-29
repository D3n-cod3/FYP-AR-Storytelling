"""Generate Susuyan's illustrations: story pages, covers, term icons, avatars and the landing hero.

Characters are drawn in a friendly "chibi" picture-book style (big heads, big eyes) wearing
KadazanDusun traditional dress, based on published descriptions (MySabah.com, Borneo Post,
Sabah Guide):
  * women: black sinuangga blouse with gold trim and a row of gold buttons, black wrap skirt
    (tapi) with woven bands, silver-coin belt (himpogot) and brass-ring belt (tangkong);
  * men: black jacket with gold trim, red sash, and the siga head-cloth folded into a peak
    like Mount Kinabalu;
  * Unduk Ngadau: tall crown with feathers and paddy-gold ornaments;
  * Bobohizan (ritual specialist): tall headdress with bead strings and feathers, long bead
    necklaces and woven cloth crossed over a black blouse;
  * Suminundu: cone-shaped woven hat with flowers and a feather, and a dress with flowered bands.

These are still placeholders for a real illustrator, but consistent and child-friendly.
Run:  python tools/make_placeholder_art.py
"""
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "content" / "images"
STATIC = ROOT / "susuyan" / "static" / "img"

# palette
INK = "#2b2233"          # outline colour for the picture-book look
VELVET = "#1f1d24"       # sinuangga black velvet
VELVET_HI = "#3a3642"
GOLD = "#f2b705"
GOLD_DK = "#c98f00"
RED = "#e2363f"
RED_DK = "#a8202a"
SILVER = "#dfe5ec"
PADDY = "#3e9b4f"
PADDY_LT = "#7cc46a"
FOREST = "#1f5135"
SKY = "#8fd3f4"
SUNNY = "#ffd84d"
CHEEK = "#ff8a8a"
TEAL = "#2a9d8f"
PINK = "#e8467c"
STRAW = "#d9a866"
PURPLE = "#6a45b0"         # Bobohizan: woven cloth and headdress
CLOTH = "#d8b25a"
YELLOW = "#f4dc6a"
LACE = "#c9a24a"
SKINS = ["#f1c197", "#d9a074", "#c68a5e", "#b07650"]
HAIR = "#2a1d17"

O = f'stroke="{INK}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"'
O2 = f'stroke="{INK}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"'


def svg(*parts, w=800, h=600):
    body = "\n".join(p for p in parts if p)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">\n{body}\n</svg>\n'


def g(content, x=0, y=0, s=1.0, flip=False):
    sx = -s if flip else s
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({sx} {s})">{content}</g>'


# ================================================================ backgrounds
def sky(top=SKY, bottom="#e9f8ff", gid="sky", w=800, h=600):
    return (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
            f'<stop offset="1" stop-color="{bottom}"/></linearGradient></defs><rect width="{w}" height="{h}" fill="url(#{gid})"/>')


def night_sky(w=800):
    stars = "".join(
        f'<path d="M{x} {y - 6} L{x + 2} {y - 2} L{x + 6} {y} L{x + 2} {y + 2} L{x} {y + 6} L{x - 2} {y + 2} L{x - 6} {y} L{x - 2} {y - 2}Z" fill="#fff6c9"/>'
        for x, y in [(80, 60), (160, 130), (260, 50), (380, 100), (470, 40), (560, 120), (690, 160), (330, 170), (120, 220)])
    return sky("#24275e", "#6a4f8f") + stars + f'<circle cx="640" cy="100" r="40" fill="#fff3c4" {O2}/><circle cx="626" cy="92" r="8" fill="#f2e3a8"/>'


def sun(x=670, y=105, r=44, rays=True):
    ray = ""
    if rays:
        ray = "".join(
            f'<path d="M{x + math.cos(a) * (r + 12):.0f} {y + math.sin(a) * (r + 12):.0f} L{x + math.cos(a) * (r + 30):.0f} {y + math.sin(a) * (r + 30):.0f}" stroke="{GOLD}" stroke-width="7" stroke-linecap="round"/>'
            for a in [i * math.pi / 6 for i in range(12)])
    face = (f'<circle cx="{x - 14}" cy="{y - 4}" r="4" fill="{INK}"/><circle cx="{x + 14}" cy="{y - 4}" r="4" fill="{INK}"/>'
            f'<path d="M{x - 12} {y + 12} Q{x} {y + 22} {x + 12} {y + 12}" fill="none" {O}/>'
            f'<circle cx="{x - 24}" cy="{y + 8}" r="6" fill="{CHEEK}" opacity=".6"/><circle cx="{x + 24}" cy="{y + 8}" r="6" fill="{CHEEK}" opacity=".6"/>')
    return ray + f'<circle cx="{x}" cy="{y}" r="{r}" fill="{SUNNY}" {O}/>' + face


def cloud(x, y, s=1.0):
    return g(f'<path d="M-62 14 Q-70 -14 -40 -14 Q-36 -40 -6 -36 Q14 -56 38 -34 Q70 -36 66 -6 Q84 10 60 18 Z" fill="#fff" {O2}/>', x, y, s)


def hills(c1="#9ed98a", c2="#6fbf63", y=380):
    return (f'<path d="M0 {y} Q140 {y - 90} 300 {y - 20} Q420 {y - 80} 560 {y - 10} Q680 {y - 70} 800 {y - 30} V600 H0Z" fill="{c1}"/>'
            f'<path d="M0 {y + 50} Q180 {y - 10} 360 {y + 40} Q560 {y - 20} 800 {y + 30} V600 H0Z" fill="{c2}"/>')


def ground(color="#7cc46a", y=440):
    return f'<path d="M0 {y} Q200 {y - 24} 400 {y} T800 {y} V600 H0Z" fill="{color}"/><path d="M0 {y} Q200 {y - 24} 400 {y} T800 {y}" fill="none" stroke="{FOREST}" stroke-width="3" opacity=".25"/>'


def terraces(y=430, golden=False, pid="terr"):
    """Curved rice terraces with paddy tufts (pattern keeps the file small)."""
    tuft = GOLD if golden else "#2f7d3c"
    band = ["#e9c95a", "#d9b347"] if golden else ["#8fd06f", "#77bf5c"]
    pat = (f'<defs><pattern id="{pid}" width="34" height="22" patternUnits="userSpaceOnUse">'
           f'<path d="M17 20 q-5 -12 -10 -15 M17 20 q1 -15 3 -18 M17 20 q7 -10 12 -13" stroke="{tuft}" stroke-width="2.5" fill="none" stroke-linecap="round"/></pattern></defs>')
    rows = []
    for i, yy in enumerate(range(y, 620, 46)):
        d = f"M-20 {yy} Q200 {yy - 22} 400 {yy} T820 {yy} V620 H-20Z"
        rows.append(f'<path d="{d}" fill="{band[i % 2]}"/><path d="{d}" fill="url(#{pid})"/>'
                    f'<path d="M-20 {yy} Q200 {yy - 22} 400 {yy} T820 {yy}" fill="none" stroke="#5b8f3a" stroke-width="3" opacity=".5"/>')
    return pat + "".join(rows)


def kinabalu(x=400, base=440, scale=1.0, color="#6d7fa0", snow=True):
    pts = [(-300, 0), (-210, -120), (-160, -175), (-120, -160), (-80, -245), (-50, -205), (-20, -280), (12, -228),
           (45, -268), (80, -200), (128, -232), (176, -140), (300, 0)]
    d = "M" + " L".join(f"{x + px * scale:.0f} {base + py * scale:.0f}" for px, py in pts) + "Z"
    facet = [(-20, -280), (12, -228), (0, -120), (-60, 0), (-140, 0), (-80, -150)]
    f = "M" + " L".join(f"{x + px * scale:.0f} {base + py * scale:.0f}" for px, py in facet) + "Z"
    out = f'<path d="{d}" fill="{color}" {O}/><path d="{f}" fill="#fff" opacity=".12"/>'
    if snow:
        cap = [(-92, -225), (-80, -245), (-50, -205), (-20, -280), (12, -228), (45, -268), (80, -200), (62, -195),
               (30, -222), (8, -205), (-20, -248), (-50, -190), (-74, -215)]
        out += '<path d="M' + " L".join(f"{x + px * scale:.0f} {base + py * scale:.0f}" for px, py in cap) + f'Z" fill="#fff" {O2}/>'
    return out


def sea(y=420):
    waves = "".join(f'<path d="M{x} {y + 34} q14 -10 28 0 t28 0" stroke="#fff" stroke-width="3" fill="none" opacity=".8"/>'
                    for x in range(10, 800, 110))
    waves2 = "".join(f'<path d="M{x} {y + 90} q14 -10 28 0 t28 0" stroke="#fff" stroke-width="3" fill="none" opacity=".6"/>'
                     for x in range(60, 800, 120))
    return f'<rect y="{y}" width="800" height="{600 - y}" fill="#3aa0d8"/><path d="M0 {y} H800" stroke="{INK}" stroke-width="3"/>' + waves + waves2


def longhouse(x, y, s=1.0):
    """A bamboo house on stilts with a thatched roof."""
    stilts = "".join(f'<rect x="{px}" y="40" width="10" height="56" fill="#8a5a32" {O2}/>' for px in (-80, -30, 20, 70))
    slats = "".join(f'<path d="M{px} -12 V40" stroke="#b07a42" stroke-width="2"/>' for px in range(-84, 90, 14))
    return g(f'{stilts}<rect x="-95" y="-14" width="190" height="56" rx="4" fill="#d9a35b" {O}/>{slats}'
             f'<path d="M-118 -10 L0 -96 L118 -10 Z" fill="#c9923d" {O}/>'
             f'<path d="M-100 -22 L0 -86 L100 -22" fill="none" stroke="#a87428" stroke-width="3"/>'
             f'<path d="M-80 -36 L0 -76 L80 -36" fill="none" stroke="#a87428" stroke-width="3"/>'
             f'<rect x="-16" y="4" width="32" height="38" fill="#6b4423" {O2}/>'
             f'<rect x="38" y="2" width="30" height="20" fill="#6b4423" {O2}/>'
             f'<path d="M-30 96 L-14 42 M-38 82 h20 M-34 66 h18" stroke="#8a5a32" stroke-width="5" stroke-linecap="round"/>', x, y, s)


def tree(x, y, s=1.0, nunuk=False):
    if nunuk:
        roots = "".join(f'<path d="M{dx} -50 q{dx // 4} 30 {dx // 2} 80" stroke="#7a4f2c" stroke-width="7" fill="none" stroke-linecap="round"/>'
                        for dx in (-80, -50, 50, 80))
        return g(f'<rect x="-26" y="-70" width="52" height="100" rx="10" fill="#8a5a32" {O}/>{roots}'
                 f'<ellipse cx="0" cy="-130" rx="140" ry="78" fill="#2f7d3c" {O}/>'
                 f'<ellipse cx="-70" cy="-150" rx="70" ry="48" fill="#3e9b4f" {O2}/><ellipse cx="66" cy="-146" rx="72" ry="48" fill="#3e9b4f" {O2}/>'
                 f'<ellipse cx="0" cy="-176" rx="68" ry="40" fill="#5cb85c" {O2}/>', x, y, s)
    return g(f'<rect x="-9" y="-46" width="18" height="56" rx="6" fill="#8a5a32" {O2}/>'
             f'<circle cx="0" cy="-74" r="44" fill="#3e9b4f" {O}/><circle cx="-16" cy="-86" r="16" fill="#5cb85c"/>', x, y, s)


def palm(x, y, s=1.0):
    leaves = "".join(f'<path d="M0 -150 q{dx} {dy} {dx * 2} {dy * 2 + 30}" stroke="#3e9b4f" stroke-width="16" fill="none" stroke-linecap="round"/>'
                     for dx, dy in [(-50, -10), (50, -10), (-30, 20), (34, 18), (0, -30)])
    return g(f'<path d="M-6 0 Q-14 -80 0 -150 L10 -150 Q-2 -80 8 0Z" fill="#9c6b3c" {O2}/>{leaves}'
             f'<circle cx="-6" cy="-142" r="8" fill="#8a5a32" {O2}/><circle cx="8" cy="-140" r="8" fill="#8a5a32" {O2}/>', x, y, s)


def ship(x, y, s=1.0):
    return g(f'<path d="M-120 0 H120 L88 46 H-88Z" fill="#a0522d" {O}/><path d="M-100 16 H100" stroke="{GOLD}" stroke-width="5"/>'
             f'<rect x="-5" y="-140" width="10" height="140" fill="#6b4423" {O2}/>'
             f'<path d="M8 -130 Q96 -80 8 -20Z" fill="#fdf2d0" {O}/><path d="M-8 -116 Q-70 -70 -8 -30Z" fill="#f4e2b4" {O}/>'
             f'<path d="M5 -140 l30 10 -30 10z" fill="{RED}" {O2}/>', x, y, s)


def sparkles(points, color=SUNNY):
    return "".join(
        f'<path d="M{x} {y - 14} Q{x + 2} {y - 2} {x + 14} {y} Q{x + 2} {y + 2} {x} {y + 14} Q{x - 2} {y + 2} {x - 14} {y} Q{x - 2} {y - 2} {x} {y - 14}Z" fill="{color}" {O2}/>'
        for x, y in points)


# ================================================================ objects
def gong(x, y, s=1.0):
    return g(f'<path d="M-50 -100 H50" stroke="#6b4423" stroke-width="8" stroke-linecap="round"/>'
             f'<path d="M-34 -100 v24 M34 -100 v24" stroke="#6b4423" stroke-width="3"/>'
             f'<circle cx="0" cy="-34" r="48" fill="{GOLD}" {O}/><circle cx="0" cy="-34" r="34" fill="none" stroke="{GOLD_DK}" stroke-width="3"/>'
             f'<circle cx="0" cy="-34" r="14" fill="#ffe27a" {O2}/>', x, y, s)


def jar(x, y, s=1.0):
    return g(f'<path d="M-30 -112 h60 q38 30 32 82 q-6 30 -62 30 q-56 0 -62 -30 q-6 -52 32 -82z" fill="#8b4a2b" {O}/>'
             f'<rect x="-26" y="-126" width="52" height="16" rx="4" fill="#5e2f18" {O2}/>'
             f'<path d="M-52 -62 h104" stroke="{GOLD}" stroke-width="6"/><path d="M-50 -46 h100" stroke="{RED}" stroke-width="4"/>'
             f'<path d="M20 -124 q30 -40 62 -62" stroke="#d9b36a" stroke-width="6" fill="none" stroke-linecap="round"/>', x, y, s)


def sompoton(x, y, s=1.0):
    pipes = "".join(f'<rect x="{-26 + i * 9}" y="{-154 + (i % 3) * 8}" width="8" height="{96 + (i % 3) * 16}" rx="3" fill="#e2c97a" {O2}/>' for i in range(6))
    return g(f'{pipes}<ellipse cx="0" cy="-30" rx="40" ry="34" fill="#b07a42" {O}/>'
             f'<path d="M0 4 q10 30 0 52" stroke="#b07a42" stroke-width="14" fill="none" stroke-linecap="round"/>', x, y, s)


def rice_stalk(x, y, s=1.0):
    grains = "".join(f'<ellipse cx="{12 + (i % 2) * 10}" cy="{-150 + i * 11}" rx="6" ry="9" fill="{GOLD}" {O2}/>' for i in range(9))
    return g(f'<path d="M0 0 q0 -100 16 -160" stroke="{FOREST}" stroke-width="6" fill="none" stroke-linecap="round"/>'
             f'<path d="M0 -40 q-40 -20 -52 -62 M0 -70 q36 -20 46 -62" stroke="{PADDY}" stroke-width="8" fill="none" stroke-linecap="round"/>{grains}', x, y, s)


def wakid(x, y, s=1.0):
    weave = "".join(f'<path d="M-30 {yy} h60" stroke="#8a6a32" stroke-width="2"/>' for yy in range(-96, 0, 16))
    return g(f'<path d="M-36 -110 h72 l-10 110 h-52z" fill="#d9b36a" {O}/>{weave}'
             f'<path d="M-36 -110 q36 -16 72 0" fill="none" {O2}/>', x, y, s)


# ================================================================ characters
def _head(skin, hair_style, eyes, headwear, expression):
    """Head centred at (0, -170) in character space; radius 46."""
    parts = []
    if hair_style in ("long", "bun"):
        parts.append(f'<path d="M-50 -176 Q-58 -100 -40 -84 L40 -84 Q58 -100 50 -176Z" fill="{HAIR}" {O}/>')
    parts.append(f'<circle cx="-44" cy="-166" r="10" fill="{skin}" {O2}/><circle cx="44" cy="-166" r="10" fill="{skin}" {O2}/>')
    parts.append(f'<circle cx="0" cy="-170" r="46" fill="{skin}" {O}/>')
    if hair_style in ("long", "bun", "short"):
        parts.append(f'<path d="M-47 -170 Q-50 -224 0 -222 Q50 -224 47 -170 Q34 -194 6 -192 Q-20 -204 -47 -170Z" fill="{HAIR}" {O}/>')
    if hair_style == "bun":
        parts.append(f'<circle cx="0" cy="-226" r="20" fill="{HAIR}" {O}/>')
    if hair_style == "grey":
        parts.append(f'<path d="M-47 -170 Q-50 -224 0 -222 Q50 -224 47 -170 Q34 -194 6 -192 Q-20 -204 -47 -170Z" fill="#cfcfd6" {O}/>')
    if eyes == "closed":
        parts.append(f'<path d="M-24 -166 q8 8 16 0 M8 -166 q8 8 16 0" fill="none" {O}/>')
    else:
        for ex in (-16, 16):
            parts.append(f'<ellipse cx="{ex}" cy="-166" rx="8" ry="10" fill="{INK}"/><circle cx="{ex + 3}" cy="-170" r="3" fill="#fff"/>')
    parts.append(f'<ellipse cx="-30" cy="-150" rx="8" ry="5" fill="{CHEEK}" opacity=".7"/><ellipse cx="30" cy="-150" rx="8" ry="5" fill="{CHEEK}" opacity=".7"/>')
    mouth = {"smile": "M-10 -146 Q0 -136 10 -146", "open": "M-9 -148 Q0 -132 9 -148Z", "sad": "M-9 -140 Q0 -148 9 -140",
             "calm": "M-7 -144 Q0 -140 7 -144"}[expression]
    fill = RED_DK if expression == "open" else "none"
    parts.append(f'<path d="{mouth}" fill="{fill}" {O}/>')
    parts.append(_headwear(headwear))
    return "".join(parts)


def _headwear(kind):
    if kind == "siga":  # woven head-cloth folded into a Kinabalu-like peak
        return (f'<path d="M-50 -186 Q0 -206 50 -186 L46 -204 L30 -214 L22 -236 L8 -222 L-4 -244 L-14 -220 L-30 -230 L-40 -206 Z" fill="{RED}" {O}/>'
                f'<path d="M-48 -192 Q0 -210 48 -192" stroke="{GOLD}" stroke-width="5" fill="none"/>'
                f'<path d="M-30 -214 l6 8 6 -8 M-6 -226 l6 8 6 -8 M16 -218 l6 8 6 -8" stroke="{GOLD}" stroke-width="3" fill="none"/>'
                f'<path d="M46 -196 l18 22 -6 6 -16 -18z" fill="{RED}" {O2}/>')
    if kind == "flower":  # hibiscus in the hair
        petals = "".join(f'<ellipse cx="{36 + math.cos(a) * 9:.1f}" cy="{-208 + math.sin(a) * 9:.1f}" rx="9" ry="7" '
                         f'transform="rotate({math.degrees(a):.0f} {36 + math.cos(a) * 9:.1f} {-208 + math.sin(a) * 9:.1f})" fill="{RED}" {O2}/>'
                         for a in [i * 2 * math.pi / 5 for i in range(5)])
        return petals + f'<circle cx="36" cy="-208" r="4" fill="{SUNNY}"/>'
    if kind == "crown":  # Unduk Ngadau crown: gold band, paddy-gold spikes and feathers
        feathers = "".join(f'<path d="M{fx} -230 Q{fx + d} -280 {fx + d * 2} -298 Q{fx + d * 3} -262 {fx + 4} -230Z" fill="{c}" {O2}/>'
                           for fx, d, c in [(-30, -6, "#fff"), (-14, -3, RED), (0, 0, "#fff"), (14, 3, RED), (28, 6, "#fff")])
        dangles = "".join(f'<path d="M{dx} -206 v10" stroke="{GOLD}" stroke-width="3"/><circle cx="{dx}" cy="-193" r="3" fill="{GOLD}"/>'
                          for dx in range(-36, 40, 12))
        return (feathers + f'<path d="M-46 -206 L-40 -236 L-24 -224 L-12 -244 L0 -226 L12 -244 L24 -224 L40 -236 L46 -206Z" fill="{GOLD}" {O}/>'
                f'<circle cx="0" cy="-218" r="6" fill="{RED}" {O2}/>' + dangles)
    if kind == "topknot":
        return f'<circle cx="0" cy="-228" r="14" fill="{HAIR}" {O}/><rect x="-14" y="-232" width="28" height="7" rx="3" fill="{GOLD}" {O2}/>'
    return ""


def _arms(pose, sleeve, skin):
    shapes = {
        "down": [("M-34 -112 Q-50 -80 -44 -54", "M34 -112 Q50 -80 44 -54")],
        "up": [("M-34 -112 Q-62 -130 -66 -168", "M34 -112 Q62 -130 66 -168")],
        "wave": [("M-34 -112 Q-50 -80 -44 -54", "M34 -112 Q62 -130 66 -168")],
        "out": [("M-34 -112 Q-64 -110 -86 -120", "M34 -112 Q64 -110 86 -120")],
        "hug": [("M-34 -112 Q-14 -80 6 -88", "M34 -112 Q14 -80 -6 -88")],
        "hold": [("M-34 -112 Q-40 -82 -16 -78", "M34 -112 Q40 -82 16 -78")],
    }[pose][0]
    out = ""
    for d in shapes:
        end = d.split()[-2:]
        out += f'<path d="{d}" stroke="{INK}" stroke-width="20" fill="none" stroke-linecap="round"/>'
        out += f'<path d="{d}" stroke="{sleeve}" stroke-width="14" fill="none" stroke-linecap="round"/>'
        out += f'<circle cx="{end[0]}" cy="{end[1]}" r="9" fill="{skin}" {O2}/>'
    return out


def _outfit(kind, accent=RED):
    """Body from y=-128 (shoulders) to y=0 (feet)."""
    if kind == "sinuangga":  # woman / girl: velvet blouse, gold trim + buttons, banded tapi skirt, coin belt
        buttons = "".join(f'<circle cx="0" cy="{-116 + i * 9}" r="3" fill="{GOLD}" {O2}/>' for i in range(5))
        coins = "".join(f'<circle cx="{cx}" cy="-66" r="5" fill="{SILVER}" {O2}/>' for cx in range(-30, 34, 10))
        return (f'<path d="M-24 0 v-12 M24 0 v-12" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'
                f'<path d="M-40 -66 L-46 -6 Q0 4 46 -6 L40 -66Z" fill="{VELVET}" {O}/>'
                f'<path d="M-44 -30 Q0 -22 44 -30" stroke="{accent}" stroke-width="6" fill="none"/>'
                f'<path d="M-45 -20 Q0 -12 45 -20" stroke="{GOLD}" stroke-width="3" fill="none"/>'
                f'<path d="M-42 -46 l8 6 8 -6 8 6 8 -6 8 6 8 -6 8 6 8 -6 8 6 8 -6" stroke="{GOLD}" stroke-width="2" fill="none"/>'
                f'<path d="M-36 -128 Q0 -136 36 -128 L42 -66 Q0 -58 -42 -66Z" fill="{VELVET}" {O}/>'
                f'<path d="M-20 -130 L0 -104 L20 -130" stroke="{GOLD}" stroke-width="4" fill="none"/>'
                f'<path d="M0 -104 V-70" stroke="{GOLD}" stroke-width="2"/>' + buttons +
                f'<path d="M-42 -68 Q0 -60 42 -68" stroke="#b9c2cc" stroke-width="4" fill="none"/>' + coins)
    if kind == "jacket":  # man / boy: black jacket with gold trim, red sash, trousers
        buttons = "".join(f'<circle cx="6" cy="{-112 + i * 12}" r="3" fill="{GOLD}" {O2}/>' for i in range(4))
        return (f'<path d="M-30 -50 L-30 -4 L-8 -4 L-4 -40 L4 -40 L8 -4 L30 -4 L30 -50Z" fill="{VELVET}" {O}/>'
                f'<path d="M-30 -10 h22 M8 -10 h22" stroke="{GOLD}" stroke-width="3"/>'
                f'<path d="M-36 -128 Q0 -136 36 -128 L40 -50 Q0 -42 -40 -50Z" fill="{VELVET}" {O}/>'
                f'<path d="M-18 -130 L0 -110 L0 -48 M18 -130 L0 -110" stroke="{GOLD}" stroke-width="3" fill="none"/>' + buttons +
                f'<path d="M-40 -66 Q0 -56 40 -66 L40 -54 Q0 -44 -40 -54Z" fill="{accent}" {O2}/>'
                f'<path d="M30 -60 l12 26 -10 2z" fill="{accent}" {O2}/>')
    if kind == "robe":  # foreign prince: long blue robe with gold collar
        return (f'<path d="M-36 -128 Q0 -136 36 -128 L48 -4 Q0 6 -48 -4Z" fill="#2f6fb5" {O}/>'
                f'<path d="M-20 -130 L8 -60 M20 -130 L-4 -100" stroke="{GOLD}" stroke-width="5" fill="none"/>'
                f'<path d="M-40 -70 Q0 -62 40 -70" stroke="{RED}" stroke-width="8" fill="none"/>'
                f'<path d="M-46 -16 Q0 -6 46 -16" stroke="{GOLD}" stroke-width="4" fill="none"/>')
    # "tunic": boy's traditional top: black with gold trim, a woven (linangkit) band in the
    # accent colour, a gold-edged sash, and black knee-length trousers
    band = "".join(f'<path d="M{bx} -84 l5 -5 5 5 -5 5z" fill="{GOLD}"/>' for bx in range(-30, 30, 10))
    return (f'<path d="M-30 -46 L-30 -6 L-8 -6 L-4 -36 L4 -36 L8 -6 L30 -6 L30 -46Z" fill="{VELVET}" {O}/>'
            f'<path d="M-24 0 v-6 M24 0 v-6" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'
            f'<path d="M-36 -128 Q0 -136 36 -128 L40 -46 Q0 -38 -40 -46Z" fill="{VELVET}" {O}/>'
            f'<path d="M-16 -131 Q0 -118 16 -131" stroke="{GOLD}" stroke-width="4" fill="none"/>'
            f'<path d="M-39 -92 Q0 -84 39 -92 L39 -76 Q0 -68 -39 -76Z" fill="{accent}" {O2}/>' + band +
            f'<path d="M-40 -56 Q0 -48 40 -56 L40 -46 Q0 -38 -40 -46Z" fill="{RED}" {O2}/>'
            f'<path d="M-40 -51 Q0 -43 40 -51" stroke="{GOLD}" stroke-width="2" fill="none"/>'
            f'<path d="M-30 -14 h22 M8 -14 h22" stroke="{GOLD}" stroke-width="3"/>')


def person(x, y, s=1.0, outfit="tunic", skin=SKINS[0], hair="short", headwear="", arms="down",
           eyes="open", mouth="smile", accent=RED, basket=False, flip=False, stone=False):
    """A chibi character standing with feet at (x, y). About 300 units tall at s=1."""
    back = wakid(-40, -80, 0.62) if basket else ""
    body = _outfit(outfit, accent)
    sleeve = {"robe": "#2f6fb5"}.get(outfit, VELVET)
    content = back + body + _arms(arms, sleeve, skin) + _head(skin, hair, eyes, headwear, mouth)
    if stone:
        content = f'<g filter="url(#stone)">{content}</g>'
    return g(content, x, y, s, flip)


STONE_FILTER = ('<defs><filter id="stone"><feColorMatrix type="saturate" values="0"/>'
                '<feComponentTransfer><feFuncR type="linear" slope=".7" intercept=".18"/><feFuncG type="linear" slope=".7" intercept=".18"/>'
                '<feFuncB type="linear" slope=".7" intercept=".22"/></feComponentTransfer></filter></defs>')


def huminodun(x, y, s=1.0, **kw):
    kw.setdefault("headwear", "flower")
    return person(x, y, s, outfit="sinuangga", skin=SKINS[0], hair="bun", **kw)


def kinoingan(x, y, s=1.0, **kw):
    return person(x, y, s, outfit="jacket", skin=SKINS[2], hair="short", headwear="siga", **kw)


def widow(x, y, s=1.0, **kw):
    kw.setdefault("headwear", "flower")
    return person(x, y, s, outfit="sinuangga", skin=SKINS[1], hair="long", **kw)


def prince(x, y, s=1.0, **kw):
    kw.setdefault("headwear", "topknot")
    return person(x, y, s, outfit="robe", skin=SKINS[0], hair="short", **kw)


def villager(x, y, s=1.0, i=0, **kw):
    looks = [
        dict(outfit="jacket", skin=SKINS[2], hair="short", headwear="siga"),
        dict(outfit="sinuangga", skin=SKINS[0], hair="bun", headwear="flower"),
        dict(outfit="tunic", skin=SKINS[3], hair="short", headwear="siga", accent="#3e9b4f"),
        dict(outfit="sinuangga", skin=SKINS[1], hair="long", accent="#2f6fb5"),
    ][i % 4]
    looks.update(kw)
    return person(x, y, s, **looks)


# Two characters drawn in more detail than person() allows.
def _flower_band(points):
    """Embroidered flowers along a skirt band."""
    return "".join(f'<circle cx="{x}" cy="{y}" r="3.6" fill="{c}"/><circle cx="{x}" cy="{y}" r="1.4" fill="{SUNNY}"/>'
                   for (x, y), c in zip(points, [PINK, RED] * 20))


def _woven_hat():
    """Cone-shaped woven hat with a patterned panel, red flowers and a feather."""
    rose = lambda x, y, r: (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{RED}" {O2}/>'
                            f'<path d="M{x-r*.5} {y} q{r*.5} {-r*.9} {r} 0 q{-r*.4} {r*.8} {-r*.7} {r*.1}" fill="none" stroke="{RED_DK}" stroke-width="2" stroke-linecap="round"/>')
    weave = "".join(f'<path d="M{x*.16:.1f} -262 L{x} {-197 + (1-abs(x)/72)*9:.0f}" stroke="#a8763a" stroke-width="1.6"/>' for x in (-58, -42, 42, 58))
    dia = "".join(f'<path d="M0 {y-w} L{w} {y} L0 {y+w} L{-w} {y}Z" fill="{INK}"/><circle cx="0" cy="{y}" r="{w*.3:.1f}" fill="{STRAW}"/>' for y, w in ((-243, 5), (-228, 7), (-210, 9)))
    return (f'<path d="M4 -262 Q2 -292 20 -312 Q26 -288 12 -260Z" fill="#5a3d2b" {O2}/><path d="M8 -264 Q12 -290 19 -306" stroke="#a5846a" stroke-width="1.5" fill="none"/>'
            f'<path d="M-10 -262 Q0 -270 10 -262 Q34 -224 76 -196 Q0 -174 -76 -196 Q-34 -224 -10 -262Z" fill="{STRAW}" {O}/>' + weave +
            f'<path d="M-5 -262 L-20 -188 M5 -262 L20 -188" stroke="{INK}" stroke-width="2"/>' + dia +
            f'<path d="M-70 -197 Q0 -178 70 -197" stroke="{INK}" stroke-width="2" stroke-dasharray="4 4" fill="none"/>'
            + rose(-15, -262, 11) + rose(17, -260, 11) + rose(1, -268, 12))


def _embroidered_dress():
    """Black velvet blouse with gold lace, coloured lines and buttons; two coin belts; flowered skirt bands."""
    lines = "".join(f'<path d="M-19 {y} H19" stroke="{c}" stroke-width="2.4"/>' for y, c in
                    ((-104, "#fff"), (-97, "#5b8def"), (-90, "#fff"), (-83, "#e9785a")))
    buttons = "".join(f'<circle cx="0" cy="{y}" r="3" fill="{GOLD}" {O2}/>' for y in (-108, -100, -92, -84))
    coins = "".join(f'<circle cx="{x}" cy="{y + abs(x)*-.05:.1f}" r="4.8" fill="{SILVER}" {O2}/>' for y in (-70, -60) for x in range(-36, 40, 9))
    return (f'<path d="M-24 0 v-12 M24 0 v-12" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'
            f'<path d="M-40 -66 L-47 -6 Q0 4 47 -6 L40 -66Z" fill="{VELVET}" {O}/>'
            f'<path d="M-46 -16 Q0 -7 46 -16" stroke="{GOLD}" stroke-width="15" fill="none"/><path d="M-46 -16 Q0 -7 46 -16" stroke="{TEAL}" stroke-width="10" fill="none"/>'
            f'<path d="M0 -56 V-4" stroke="{GOLD}" stroke-width="16"/><path d="M0 -56 V-4" stroke="{TEAL}" stroke-width="11"/>'
            + _flower_band([(-37, -14), (-26, -13), (-15, -12), (15, -12), (26, -13), (37, -14), (0, -47), (0, -36), (0, -25), (0, -13)]) +
            f'<path d="M-36 -128 Q0 -136 36 -128 L42 -66 Q0 -58 -42 -66Z" fill="{VELVET}" {O}/>'
            f'<path d="M-15 -131 L0 -112 L15 -131Z" fill="#fff"/>'
            + lines + f'<path d="M-24 -131 L-5 -110 M24 -131 L5 -110" stroke="{GOLD}" stroke-width="6" stroke-linecap="round"/>'
            f'<path d="M-21 -110 V-76 M21 -110 V-76" stroke="{GOLD}" stroke-width="4" stroke-dasharray="3 1"/>' + buttons + coins)


def _striped_cuffs():
    """White stripes and gold lace on the sleeves, for arms that hang down."""
    out = ""
    for s in (-1, 1):
        out += (f'<g transform="translate({s*44} -54) rotate({s*-7})"><path d="M-7 -23 h14 M-7 -17 h14" stroke="#eef2f6" stroke-width="3"/>'
                f'<path d="M-7.5 -10.5 h15" stroke="{GOLD}" stroke-width="4"/></g>')
    return out


def _earrings():
    """Gold rings."""
    return "".join(f'<circle cx="{x}" cy="-151" r="4.5" fill="none" stroke="{GOLD}" stroke-width="3"/>' for x in (-46, 46))


def suminundu(x, y, s=1.0, mouth="smile"):
    """Huminodun's mother, in the hat and black-and-gold dress from a photo of KadazanDusun women."""
    c = _embroidered_dress() + _arms("down", VELVET, SKINS[1]) + _striped_cuffs()
    # tied-back hair, so the dress can be seen
    head = _head(SKINS[1], "short", "open", "", mouth)
    return g(c + head + _earrings() + _woven_hat(), x, y, s)


BEAD_COLOURS = ["#3aa66b", "#fff", "#e2363f", "#4a90d9", "#f2b705", "#f0a6b8"]


def _bead_string(x0, y0, x1, y1, n, off=0, r=3, bend=0):
    """n coloured beads on a string between two points; bend curves it sideways."""
    pts = []
    for i in range(n):
        t = i/(n-1)
        pts.append((x0+(x1-x0)*t+bend*4*t*(1-t), y0+(y1-y0)*t))
    line = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    return (f'<path d="{line}" stroke="{INK}" stroke-width="{2*r+2}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            + "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{BEAD_COLOURS[(i+off)%6]}"/>' for i, (x, y) in enumerate(pts)))


def _bead_loop(depth, width, colours, r=2.8, n=39):
    """A long bead necklace hanging from the headdress in a U shape."""
    pts = []
    for i in range(n):
        t = i / (n - 1); u = 1 - t
        pts.append((-width*u**3 - 3*(width+6)*u*u*t + 3*(width+6)*u*t*t + width*t**3, -204*(u**3+t**3) + 3*depth*u*t))
    line = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    return (f'<path d="{line}" stroke="{INK}" stroke-width="{2*r+1.8:.1f}" fill="none" stroke-linecap="round"/>'
            + "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{colours[i % len(colours)]}"/>' for i, (x, y) in enumerate(pts)))


def _sash(d):
    """A strip of purple and gold woven cloth."""
    return "".join(f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="none"{x}/>' for c, w, x in (
        (INK, 23, ""), (PURPLE, 19, ""), ("#fff", 14, ' stroke-dasharray="2.5 2"'), (PURPLE, 11.5, ""), (CLOTH, 9.5, ""),
        (PURPLE, 4.5, ' stroke-dasharray="2 3.5"'), (CLOTH, 1.6, "")))


def _bobohizan_dress():
    """Black blouse with woven cloth crossing over the chest, silver-coin belt and black skirt."""
    coins = "".join(f'<circle cx="{x}" cy="{-63 + abs(x)*-.05:.1f}" r="5.2" fill="{SILVER}" {O2}/><circle cx="{x}" cy="{-63 + abs(x)*-.05:.1f}" r="2" fill="#aab4bf"/>' for x in range(-36, 40, 12))
    blouse, skirt = "M-36 -128 Q0 -136 36 -128 L42 -62 Q0 -54 -42 -62Z", "M-40 -66 L-47 -6 Q0 4 47 -6 L40 -66Z"
    return (f'<defs><clipPath id="bbl"><path d="{blouse}"/></clipPath></defs>'
            f'<path d="M-24 0 v-12 M24 0 v-12" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'
            f'<path d="{skirt}" fill="{VELVET}"/><path d="{skirt}" fill="none" {O}/>'
            f'<path d="{blouse}" fill="{VELVET}"/><g clip-path="url(#bbl)">' + _sash("M40 -140 L-3 -52") + _sash("M-40 -140 L3 -52") + f'</g><path d="{blouse}" fill="none" {O}/>'
            f'<path d="M-41 -65 Q0 -57 41 -65" stroke="{INK}" stroke-width="5" fill="none"/>' + coins)


def _bobohizan_headdress():
    """Tall yellow headdress: bead fringe, gold beaded band, lace, pink top and feathers."""
    cols = [RED, "#3fa7d6", SUNNY, "#fff", "#f58a42", "#3aa66b", RED, SUNNY, "#3fa7d6", "#a8663f", RED, SUNNY, "#3fa7d6"]
    tufts = ""
    for row, (yy, rr) in enumerate(((-272, 23), (-266, 15))):
        for i in range(13):
            t = i/12; h = rr + (5 if i % 3 == 0 else 0)
            tufts += (f'<path d="M-6 2 Q-9 {-h*.7:.0f} 0 {-h} Q9 {-h*.7:.0f} 6 2Z" transform="translate({-58+116*t:.0f} {yy}) rotate({(t-.5)*70 + (8 if (i+row)%2 else -8):.0f})" '
                      f'fill="{cols[(i+row*4)%13]}" stroke="{INK}" stroke-width="1.6"/>')
    fringe = "".join(_bead_string(x, -236, x*.98, (-197 if i % 2 else -203) - abs(x)*.03, 8, i*2+1, 2.5) for i, x in enumerate(range(-42, 46, 7)))
    lace = "".join(f'<circle cx="{x}" cy="{-254 + abs(x)*.05:.1f}" r="5" fill="{SUNNY}" stroke="{GOLD_DK}" stroke-width="1.2"/>' for x in range(-52, 56, 8))
    beads = "".join(f'<circle cx="{x}" cy="{y}" r="1.7" fill="#fff3c4"/>' for y in (-246, -241) for x in range(-49 + (y == -241)*3, 52, 6))
    return (tufts + f'<path d="M-52 -250 L-63 -270 Q0 -280 63 -270 L52 -250Z" fill="{PINK}" {O}/>'
            f'<path d="M-59 -264 Q0 -274 59 -264" stroke="#fff" stroke-width="2.5" stroke-dasharray="3 4" fill="none"/>'
            f'<path d="M-49 -181 Q0 -201 49 -181 L51 -238 Q0 -244 -51 -238Z" fill="{YELLOW}" {O}/>'
            f'<path d="M-49 -183 Q0 -203 49 -183" stroke="#3aa66b" stroke-width="3" fill="none"/>' + fringe + lace +
            f'<path d="M-51 -237 L-53 -251 Q0 -256 53 -251 L51 -237 Q0 -242 -51 -237Z" fill="{LACE}" {O2}/>' + beads)


def bobohizan(x, y, s=1.0, arms="down", mouth="smile"):
    """An older ritual specialist, drawn from a photo of a Bobohizan in ceremonial dress."""
    skin = SKINS[2]
    c = _bobohizan_dress() + _arms(arms, VELVET, skin)
    if arms == "up":  # gold and red lace on the sleeves
        c += "".join(f'<path d="M{k*57} -150 l{k*14} -5" stroke="{RED}" stroke-width="7"/><path d="M{k*57.5} -152 l{k*14} -5" stroke="{GOLD}" stroke-width="4"/>' for k in (-1, 1))
    head = _head(skin, "grey", "open", "", mouth)
    lines = '<path d="M-27 -151 q-3 7 3 12 M27 -151 q3 7 -3 12" stroke="#8a5a3a" stroke-width="2" fill="none" stroke-linecap="round"/>'
    loops = (_bead_loop(-58, 46, BEAD_COLOURS, 2.6, 41) + _bead_loop(-69, 45, ["#f7ecd2", "#fff"], 2.6, 41)
             + _bead_loop(-80, 47, ["#2f9e5f", "#48b878"], 2.8))
    return g(c + head + lines + loops + _bobohizan_headdress(), x, y, s)


# ================================================================ scenes
def frame(title):
    """Cover frame: gold border with a linangkit-style diamond band and a title ribbon."""
    diamonds = "".join(f'<path d="M{x} 576 l10 -10 10 10 -10 10z" fill="{GOLD}"/>' for x in range(30, 780, 30))
    return (f'<rect x="8" y="8" width="784" height="584" rx="22" fill="none" stroke="{INK}" stroke-width="8"/>'
            f'<rect x="0" y="560" width="800" height="40" fill="{VELVET}"/>{diamonds}'
            f'<rect x="110" y="470" width="580" height="74" rx="37" fill="{VELVET}" {O}/>'
            f'<rect x="120" y="478" width="560" height="58" rx="29" fill="none" stroke="{GOLD}" stroke-width="3"/>'
            f'<text x="400" y="519" text-anchor="middle" font-family="\'Baloo 2\', \'Trebuchet MS\', sans-serif" '
            f'font-weight="800" font-size="34" fill="{GOLD}">{title}</text>')


HUMINODUN = {
    "cover": [sky(), sun(), cloud(150, 110), kinabalu(560, 400, 0.7), terraces(400, golden=True),
              huminodun(400, 470, 1.15, arms="wave", mouth="open"), rice_stalk(150, 470, 1.1), rice_stalk(650, 470, 1.1),
              frame("The Legend of Huminodun")],
    "p1": [sky(), sun(), cloud(170, 100), hills(), ground(), longhouse(620, 330, 0.95),
           kinoingan(250, 520, 0.9), suminundu(380, 520, 0.9), huminodun(490, 525, 0.72, arms="wave", mouth="open")],
    "p2": [sky("#f6c56e", "#fde8c2"), sun(640, 100, 54), ground("#c9a865"),
           '<path d="M60 600 Q160 520 120 470" stroke="#9c7a43" stroke-width="5" fill="none"/>', tree(150, 450, 1.1),
           '<path d="M480 600 Q520 520 620 480 T790 440" stroke="#8fc6de" stroke-width="12" fill="none" stroke-linecap="round"/>',
           villager(340, 540, 0.85, i=2, arms="out", mouth="sad")],
    "p3": [night_sky(), ground("#5d6b4a"), longhouse(580, 360, 1.0),
           villager(230, 550, 0.8, i=1, mouth="sad", arms="hug"), villager(330, 555, 0.6, i=2, mouth="sad"),
           kinoingan(450, 555, 0.85, mouth="sad")],
    "p4": [sky("#ffcf9e", "#fff0dc"), hills("#b5dc95", "#93c978"), ground(),
           kinoingan(270, 540, 0.95, mouth="calm"), huminodun(400, 540, 0.8, arms="hug", mouth="smile"),
           suminundu(530, 540, 0.95, mouth="sad")],
    "p5": [sky("#ffb27a", "#ffe2c0"), sun(400, 330, 70, rays=False), ground("#86b363", 450),
           huminodun(330, 545, 0.85, eyes="closed", mouth="calm"), kinoingan(480, 545, 0.92, mouth="sad")],
    "p6": [night_sky(), ground("#4d6b3a"), '<ellipse cx="300" cy="510" rx="150" ry="32" fill="#3d5a2c" stroke="#2b2233" stroke-width="3"/>',
           sparkles([(240, 470), (310, 440), (380, 476), (300, 400)]), kinoingan(580, 560, 0.95, mouth="calm")],
    "p7": [sky(), sun(), terraces(390), rice_stalk(200, 520, 1.2), rice_stalk(330, 545, 1.45), rice_stalk(470, 520, 1.2),
           palm(690, 430, 1.0), sparkles([(260, 320), (430, 300), (370, 230)])],
    "p8": [sky("#d4f0fb", "#fff8e6"), terraces(380, golden=True), rice_stalk(400, 580, 1.9),
           '<circle cx="400" cy="250" r="96" fill="#fff6c9" opacity=".75"/>', huminodun(400, 330, 0.55, eyes="closed", mouth="smile"),
           sparkles([(290, 210), (510, 230), (400, 130)])],
    "p9": [sky(), sun(), terraces(420, golden=True),
           villager(180, 560, 0.75, i=1, basket=True), villager(320, 565, 0.75, i=0, arms="up", mouth="open"),
           villager(470, 560, 0.75, i=3, basket=True), villager(620, 565, 0.75, i=2, arms="up", mouth="open")],
    "p10": [sky("#ffe08a", "#fff4d6"), ground("#b38a4f"), gong(130, 430, 1.1), jar(680, 530),
            bobohizan(400, 550, 0.95, arms="up", mouth="open"),
            villager(250, 555, 0.78, i=1, arms="out"), villager(545, 555, 0.78, i=0, arms="out")],
    "p11": [sky(), sun(), hills(), ground(), huminodun(400, 555, 1.05, headwear="crown", arms="wave", mouth="open"),
            villager(235, 560, 0.72, i=1, arms="up"), villager(565, 560, 0.72, i=3, arms="up"),
            rice_stalk(100, 570), rice_stalk(710, 570)],
}

KINABALU = {
    "cover": [sky(), cloud(160, 120), cloud(600, 90, 0.8), kinabalu(400, 470, 1.15), hills(),
              widow(250, 520, 1.0, basket=True, arms="wave", mouth="open"), prince(560, 520, 0.95, arms="wave"),
              frame("The Legend of Mount Kinabalu")],
    "p1": [sky(), sun(), kinabalu(420, 410, 0.9), hills(), longhouse(200, 380, 0.85), tree(690, 460, 1.0),
           widow(470, 560, 0.95, basket=True, arms="wave", mouth="open")],
    "p2": [sky("#c5e8f7", "#f4fbff"), cloud(200, 110), cloud(560, 80, 0.8), kinabalu(400, 470, 1.2),
           villager(200, 570, 0.72, i=0, mouth="calm"), villager(600, 570, 0.72, i=1, mouth="calm"),
           '<path d="M400 150 q-34 -44 0 -64 q34 20 0 64z" fill="#fff" opacity=".8" stroke="#2b2233" stroke-width="2"/>'],
    "p3": [sky(), sun(), kinabalu(620, 360, 0.6), sea(380), ship(320, 440, 1.1),
           '<path d="M560 150 q30 -30 60 0 q-10 20 -30 10" stroke="#2f7d3c" stroke-width="7" fill="none"/>',
           f'<circle cx="640" cy="138" r="12" fill="#fff" stroke="{GOLD}" stroke-width="4"/>', sparkles([(668, 120)])],
    "p4": [sky("#f6c56e", "#fde8c2"), tree(110, 460, 1.2), ground(),
           widow(290, 545, 0.9, mouth="smile"), prince(420, 545, 0.9, mouth="smile"),
           villager(580, 545, 0.85, i=0, arms="hold"), sompoton(580, 470, 0.45)],
    "p5": [sky(), sun(), ground(), gong(110, 420),
           widow(320, 545, 0.95, headwear="crown", mouth="open"), prince(440, 545, 0.95, headwear="siga", mouth="open"),
           villager(590, 555, 0.72, i=1, arms="up"), villager(690, 555, 0.72, i=2, arms="up")],
    "p6": [sky("#ffcf9e", "#fff0dc"), sea(400), ship(570, 420, 0.9), ground("#d9b97a", 470),
           widow(250, 575, 0.9, arms="wave", mouth="sad")],
    "p7": [sky(), kinabalu(400, 600, 1.6, snow=False, color="#7d8ca8"), tree(570, 470, 0.85, nunuk=True),
           widow(330, 470, 0.7, basket=True, mouth="calm"), sea(560)],
    "p8": [sky("#9aa7b4", "#d9dee3"), '<rect width="800" height="600" fill="#fff" opacity=".25"/>',
           kinabalu(400, 600, 1.6, snow=False, color="#6b7685"), widow(400, 360, 0.6, mouth="sad"),
           "".join(f'<path d="M{x} {y} l-10 30" stroke="#e3eaf2" stroke-width="4" stroke-linecap="round"/>' for x, y in
                   [(100, 80), (220, 140), (330, 60), (480, 120), (600, 70), (700, 150), (160, 260), (650, 260), (420, 220)])],
    "p9": [sky("#cbbfd8", "#f5ead8"), STONE_FILTER, kinabalu(400, 600, 1.6, snow=False, color="#777e8a"),
           widow(400, 380, 0.7, eyes="closed", mouth="calm", stone=True), sea(560), sparkles([(320, 170), (480, 190)])],
    "p10": [sky(), sun(620, 90, 40), cloud(200, 120), kinabalu(400, 480, 1.3), hills("#8fd06f", "#5cb85c"),
            villager(250, 570, 0.62, i=0, basket=True), villager(340, 575, 0.62, i=1, arms="wave"),
            villager(520, 575, 0.62, i=2, arms="wave", mouth="open")],
}


# ================================================================ term icons
def icon(*parts, bg="#fff4d6"):
    return svg(f'<rect x="4" y="4" width="192" height="192" rx="34" fill="{bg}" stroke="{INK}" stroke-width="4"/>',
               *parts, w=200, h=200)


def fit(part, s=0.5, dx=100, dy=190):
    return f'<g transform="translate({dx} {dy}) scale({s})">{part}</g>'


TERMS = {
    "kinoingan": icon(fit(kinoingan(0, 0), 0.62, 100, 196), bg="#ffe9a8"),
    "suminundu": icon(fit(suminundu(0, 0), 0.57, 100, 192), bg="#e7defc"),
    "parai": icon(fit(rice_stalk(0, 0), 0.95, 92, 182), bg="#e3f5d6"),
    "bambazon": icon('<circle cx="100" cy="96" r="62" fill="#fff6c9"/>', fit(rice_stalk(0, 0), 0.85, 92, 186),
                     sparkles([(54, 54), (152, 74), (150, 150)]), bg="#e3f5d6"),
    "kaamatan": icon(fit(gong(0, 0), 0.75, 70, 150), fit(rice_stalk(0, 0), 0.7, 148, 186), bg="#ffe9a8"),
    "bobohizan": icon(fit(bobohizan(0, 0, arms="up"), 0.6, 100, 194), bg="#fde0e0"),
    "magavau": icon(fit(rice_stalk(0, 0), 0.65, 46, 188), fit(bobohizan(0, 0, arms="up"), 0.52, 126, 194), bg="#fde0e0"),
    "tapai": icon(fit(jar(0, 0), 0.9, 90, 176), bg="#fde9d6"),
    "sumazau": icon(fit(villager(0, 0, i=1, arms="out", mouth="open"), 0.6, 100, 196), bg="#e7defc"),
    "unduk-ngadau": icon(fit(huminodun(0, 0, headwear="crown"), 0.55, 100, 196), bg="#ffe9a8"),
    "wakid": icon(fit(wakid(0, 0), 1.25, 100, 172), bg="#fde9d6"),
    "aki-nabalu": icon(fit(kinabalu(0, 0), 0.3, 100, 156), '<path d="M100 64 q-16 -22 0 -32 q16 10 0 32z" fill="#fff" stroke="#2b2233" stroke-width="2"/>', bg="#dbeefa"),
    "sompoton": icon(fit(sompoton(0, 0), 0.9, 100, 156), bg="#fde9d6"),
    "sinuangga": icon(fit(widow(0, 0, mouth="smile"), 0.6, 100, 196), bg="#ffe9a8"),
    "siga": icon(fit(_headwear("siga"), 1.4, 100, 340), bg="#fde0e0"),
    "nunuk": icon(fit(tree(0, 0, nunuk=True), 0.55, 100, 176), bg="#e3f5d6"),
    "sogit": icon(f'<ellipse cx="100" cy="154" rx="62" ry="15" fill="#d9b36a" {O2}/>', fit(jar(0, 0), 0.45, 72, 152),
                  f'<circle cx="132" cy="136" r="14" fill="{GOLD}" {O2}/>', sparkles([(100, 56)]), bg="#e7defc"),
    "kinabalu": icon(fit(kinabalu(0, 0), 0.32, 100, 166), bg="#dbeefa"),
}


# ================================================================ avatars and hero
AVATARS = [  # background, character
    ("#ffe9a8", lambda: huminodun(0, 0, mouth="open")),
    ("#fde0e0", lambda: kinoingan(0, 0, mouth="open")),
    ("#e7defc", lambda: huminodun(0, 0, headwear="crown")),
    ("#dbeefa", lambda: person(0, 0, outfit="jacket", skin=SKINS[3], hair="short", headwear="siga")),
    ("#e3f5d6", lambda: widow(0, 0, mouth="open", headwear="")),
    ("#fde9d6", lambda: person(0, 0, outfit="tunic", skin=SKINS[1], hair="short", headwear="siga", accent=PADDY, mouth="open")),
]


def avatar(bg, who):
    return svg(f'<defs><clipPath id="c"><circle cx="64" cy="64" r="60"/></clipPath></defs>'
               f'<circle cx="64" cy="64" r="62" fill="{bg}" stroke="{INK}" stroke-width="4"/>'
               f'<g clip-path="url(#c)">{fit(who(), 0.58, 64, 176)}</g>', w=128, h=128)


def hero():
    """Wide landing-page illustration."""
    return svg(sky(gid="hsky", w=1200, h=520), sun(1040, 100, 50), cloud(220, 110), cloud(760, 80, 0.8),
               g(kinabalu(0, 0, 1.0), 760, 360),
               '<g transform="translate(0 -40) scale(1.5 1)">' + terraces(400, pid="hterr") + '</g>',
               longhouse(150, 310, 0.8), palm(1130, 430, 0.85),
               kinoingan(690, 480, 0.85, arms="wave", mouth="open"), huminodun(810, 480, 0.85, arms="wave", mouth="open"),
               person(930, 482, 0.7, outfit="tunic", skin=SKINS[1], hair="short", headwear="siga", accent="#2f6fb5", arms="up", mouth="open"),
               gong(1040, 460, 0.7), rice_stalk(575, 505, 0.9),
               w=1200, h=520)


def main():
    for folder, scenes in (("huminodun", HUMINODUN), ("kinabalu", KINABALU)):
        (OUT / folder).mkdir(parents=True, exist_ok=True)
        for name, parts in scenes.items():
            (OUT / folder / f"{name}.svg").write_text(svg(*parts), encoding="utf-8")
    (OUT / "terms").mkdir(parents=True, exist_ok=True)
    for slug, content in TERMS.items():
        (OUT / "terms" / f"{slug}.svg").write_text(content, encoding="utf-8")
    (STATIC / "avatars").mkdir(parents=True, exist_ok=True)
    for i, (bg, who) in enumerate(AVATARS, 1):
        (STATIC / "avatars" / f"a{i}.svg").write_text(avatar(bg, who), encoding="utf-8")
    (STATIC / "hero.svg").write_text(hero(), encoding="utf-8")
    print(f"Wrote {len(HUMINODUN) + len(KINABALU)} scenes, {len(TERMS)} term icons, {len(AVATARS)} avatars and the hero")


if __name__ == "__main__":
    main()
