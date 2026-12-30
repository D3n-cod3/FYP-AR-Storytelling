"""Generate Susuyan's illustrations: story pages, covers, term icons, avatars and the landing hero.

Characters are drawn in a friendly "chibi" picture-book style (big heads, big eyes) wearing
KadazanDusun traditional dress, based on published descriptions (MySabah.com, Borneo Post,
Sabah Guide):
  * women: black sinuangga blouse with gold trim and a row of gold buttons, black wrap skirt
    (tapi) with woven bands, silver-coin belt (himpogot) and brass-ring belt (tangkong);
  * Kinoingan: long black jacket with red and gold lace, and the siga (black woven head cloth with
    a pointed front and gold lace edges);
  * village children: boys in a black and gold peaked cap and short-sleeved shirt, girls in a
    sleeveless black blouse with gold buttons and a long skirt;
  * Unduk Ngadau: small jewelled crown, orange and white beads and silver coins;
  * Bobohizan (ritual specialist): tall headdress with bead strings and feathers, long bead
    necklaces and woven cloth crossed over a black blouse;
  * Suminundu: cone-shaped woven hat with flowers and a feather, and a dress with flowered bands.

These are still placeholders for a real illustrator, but consistent and child-friendly.
Run:  python tools/make_placeholder_art.py
"""
import math
import re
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
ORANGE_LACE = "#eda035"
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


def _mix(a, b, t):
    """The colour t of the way (0 to 1) from a to b."""
    parts = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(p + (q - p) * t):02x}" for p, q in zip(parts(a), parts(b)))


def kinabalu(x=400, base=440, scale=1.0, mood=None):
    """Mount Kinabalu in flat colours: its real outline, traced from a photo, with forest beneath it.

    mood tints all of it, e.g. for a storm.
    """
    tint = (lambda c: _mix(c, mood, .55)) if mood else (lambda c: c)
    pt = lambda px, py: f"{x + px * scale:.1f} {base + py * scale:.1f}"

    def soft(points, cut=.3):
        """A line through the points with its corners rounded off."""
        d = f"M{pt(*points[0])}"
        for (ax, ay), (bx, by), (cx, cy) in zip(points, points[1:], points[2:]):
            d += f" L{pt(bx + (ax - bx) * cut, by + (ay - by) * cut)} Q{pt(bx, by)} {pt(bx + (cx - bx) * cut, by + (cy - by) * cut)}"
        return d + f" L{pt(*points[-1])}"

    outline = [(-300, 0), (-284, -34), (-252, -66), (-222, -98), (-204, -116), (-180, -112), (-162, -138), (-143, -180), (-128, -216), (-112, -213), (-98, -226), (-78, -242),
               (-66, -231), (-50, -230), (-35, -240), (-20, -226), (-6, -236), (5, -225), (18, -230), (30, -218), (48, -236), (61, -239), (72, -219), (88, -216),
               (107, -207), (129, -183), (150, -160), (170, -147), (192, -151), (214, -133), (240, -116), (268, -80), (288, -40), (300, 0)]
    # Soft streaks where water runs down the rock: each is a start, a bend and an end
    streaks = "".join(f'<path d="M{pt(*a)} Q{pt(*b)} {pt(*c)}" stroke="{tint(col)}" stroke-width="{w * scale:.1f}" stroke-linecap="round" fill="none"/>' for a, b, c, w, col in
                      (((-112, -190), (-122, -158), (-150, -118), 8, "#868c9d"), ((-62, -214), (-60, -176), (-84, -110), 10, "#868c9d"), ((-16, -200), (-20, -170), (-14, -146), 6, "#868c9d"),
                       ((36, -212), (50, -168), (40, -112), 10, "#868c9d"), ((98, -176), (110, -150), (116, -126), 7, "#868c9d"), ((168, -132), (178, -118), (182, -104), 6, "#868c9d"),
                       ((-88, -222), (-98, -190), (-104, -168), 5, "#a0a6b4"), ((8, -210), (10, -160), (-4, -116), 6, "#a0a6b4"), ((74, -204), (84, -178), (82, -150), 5, "#a0a6b4")))

    def trees(points, c, step, up):
        """A forested ridge: the line is made of round treetops."""
        tops = []
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            n = max(1, round(math.hypot(bx - ax, by - ay) / step))
            tops += [(ax + (bx - ax) * i / n, ay + (by - ay) * i / n) for i in range(n)]
        tops.append(points[-1])
        d = f"M{pt(*tops[0])}" + "".join(f" Q{pt((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - up)} {pt(*b)}" for a, b in zip(tops, tops[1:]))
        return f'<path d="{d} L{pt(300, 4)} L{pt(-300, 4)}Z" fill="{tint(c)}"/>'

    back = [(-300, -2), (-272, -40), (-222, -70), (-160, -82), (-90, -96), (-20, -84), (50, -98), (120, -86), (190, -92), (246, -66), (300, -2)]
    middle = [(-300, -2), (-250, -34), (-180, -52), (-100, -46), (-20, -60), (70, -48), (150, -56), (230, -40), (300, -2)]
    front = [(-300, -4), (-210, -20), (-110, -16), (0, -26), (100, -16), (200, -22), (300, -4)]
    golden = "".join(f'<ellipse cx="{x + cx * scale:.1f}" cy="{base + cy * scale:.1f}" rx="{r * 1.1 * scale:.1f}" ry="{r * scale:.1f}" fill="{tint(c)}"/>' for cx, cy, r, c in
                     ((-226, -29, 13, "#d9bd4a"), (-206, -32, 11, "#b9c04a"), (-104, -26, 13, "#b9c04a"), (-86, -29, 11, "#d9bd4a"), (84, -28, 12, "#d9bd4a"),
                      (152, -30, 12, "#b9c04a"), (172, -33, 13, "#d9bd4a"), (244, -26, 11, "#b9c04a")))   # trees catching the sun
    return (f'<path d="{soft(outline)}Z" fill="{tint("#9399a9")}"/>{streaks}{trees(back, "#2f7f55", 20, 12)}{trees(middle, "#4a9f50", 25, 15)}{golden}{trees(front, "#7fbf4d", 32, 19)}')


def sea(y=420):
    waves = "".join(f'<path d="M{x} {y + 34} q14 -10 28 0 t28 0" stroke="#fff" stroke-width="3" fill="none" opacity=".8"/>'
                    for x in range(10, 800, 110))
    waves2 = "".join(f'<path d="M{x} {y + 90} q14 -10 28 0 t28 0" stroke="#fff" stroke-width="3" fill="none" opacity=".6"/>'
                     for x in range(60, 800, 120))
    return f'<rect y="{y}" width="800" height="{600 - y}" fill="#3aa0d8"/><path d="M0 {y} H800" stroke="{INK}" stroke-width="3"/>' + waves + waves2


def longhouse(x, y, s=1.0):
    """A traditional Dusun house, from photos: shaggy thatched roof, bamboo walls, verandah, ladder and many stilts."""
    thatch, straw, dark_straw, wood, post = "#a98f68", "#cdb78d", "#7f6847", "#8b4f2d", "#6b4a30"

    def fringe(x0, y0, x1, y1, n, drop=7):
        """The uneven bottom edge of the thatch, as path steps from one end to the other."""
        steps = ""
        for i in range(n):
            a, b = i / n, (i + 1) / n
            steps += f" L{x0 + (x1 - x0) * (a + b) / 2:.1f} {y0 + (y1 - y0) * (a + b) / 2 + drop + i * 5 % 4:.1f} L{x0 + (x1 - x0) * b:.1f} {y0 + (y1 - y0) * b:.1f}"
        return steps
    back_posts = "".join(f'<path d="M{px} 42 V86" stroke="#4a3322" stroke-width="5"/>' for px in range(-88, 100, 22))
    posts = "".join(f'<rect x="{px - 4}" y="40" width="8" height="56" fill="{post}" {O2}/>' for px in (-102, -68, -34, 34, 68, 102))
    bamboo = "".join(f'<path d="M{px} -16 V36" stroke="#b98242" stroke-width="1.6"/>' for px in range(-34, 106, 7))
    frame = f'<path d="M-40 10 H108 M22 -16 V36 M50 -16 V36 M86 -16 V36" stroke="{wood}" stroke-width="3.2"/>'
    walls = (f'<rect x="-108" y="-16" width="68" height="52" fill="#4a3322"/><rect x="-40" y="-16" width="148" height="52" fill="#dba95f" {O2}/>{bamboo}{frame}'
             f'<rect x="56" y="-6" width="24" height="22" fill="#4a3322" {O2}/><path d="M68 -6 V16" stroke="{wood}" stroke-width="2.4"/>')
    rail = (f'<path d="M-108 14 H-40" stroke="{INK}" stroke-width="6.5"/><path d="M-108 14 H-40" stroke="{wood}" stroke-width="3.5"/>'
            + "".join(f'<path d="M{px} 14 V38" stroke="{wood}" stroke-width="3"/>' for px in range(-102, -40, 10)) + f'<path d="M-106 -14 V38" stroke="{post}" stroke-width="5"/>')
    floor = f'<rect x="-114" y="35" width="228" height="9" rx="2" fill="{wood}" {O2}/>'
    roof = f"M-134 -2 L-4 -116 Q0 -119 4 -116 L134 -2" + fringe(134, -2, -134, -2, 30) + "Z"
    straws = ""
    for row, ry in enumerate(range(-98, -8, 11)):
        half = (ry + 116) * 1.13 - 8
        n = max(1, int(half * 2 / 15))
        straws += "".join(f'<path d="M{-half + (i + .5) * 2 * half / n:.1f} {ry + (i * 7 + row * 3) % 5} l{(i * 5 + row) % 5 - 2} 10" stroke="{straw if (i + row) % 3 else dark_straw}" stroke-width="2" stroke-linecap="round"/>' for i in range(n))
    boards = "M-140 6 L4 -122 M140 6 L-4 -122"                                    # roof boards that cross at the top
    gable = (f'<path d="{roof}" fill="{thatch}" {O}/>{straws}<path d="{boards}" stroke="{INK}" stroke-width="10" stroke-linecap="round" fill="none"/><path d="{boards}" stroke="{wood}" stroke-width="5.5" stroke-linecap="round" fill="none"/>'
             f'<path d="M-13 -62 L0 -76 L13 -62 V-46 H-13Z" fill="#4a3322" {O2}/><path d="M0 -74 V-46" stroke="{wood}" stroke-width="2.4"/>')
    ladder = (f'<rect x="-18" y="4" width="32" height="33" fill="#4a3322" {O2}/>'
              f'<path d="M-15 38 L-24 98 M13 38 L22 98" stroke="{INK}" stroke-width="9" stroke-linecap="round"/><path d="M-15 38 L-24 98 M13 38 L22 98" stroke="#a5713f" stroke-width="5" stroke-linecap="round"/>'
              + "".join(f'<path d="M{-15 - i * 1.7:.1f} {46 + i * 11} H{13 + i * 1.7:.1f}" stroke="{INK}" stroke-width="7.5"/><path d="M{-15 - i * 1.7:.1f} {46 + i * 11} H{13 + i * 1.7:.1f}" stroke="#c08a52" stroke-width="4"/>' for i in range(5)))
    cover = (f'<path d="M-22 -20 H18 L32 8{fringe(32, 8, -36, 8, 9, 6)}Z" fill="#b89d74" {O2}/>'
             + "".join(f'<path d="M{px} {py} l{(px % 3) - 1} 8" stroke="{straw if (px + py) % 4 else dark_straw}" stroke-width="2" stroke-linecap="round"/>' for py, xs in ((-15, range(-18, 18, 8)), (-4, range(-24, 26, 9))) for px in xs))
    return g(back_posts + posts + walls + rail + floor + ladder + gable + cover, x, y, s)


def tree(x, y, s=1.0, nunuk=False, dry=False):
    if nunuk:  # Nunuk Ragang, the red banyan: a wide red trunk of joined roots under a huge round crown
        bark, dark, light = "#b5532e", "#7e3419", "#d67a4c"
        leaf = lambda blobs: "".join(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{c}" {O2}/>' for cx, cy, rx, ry, c in blobs)
        back = leaf(((-88, -118, 52, 38, "#2c6e37"), (88, -116, 54, 38, "#2c6e37"), (0, -140, 96, 62, "#2c6e37"), (-104, -152, 42, 34, "#347d40"), (104, -150, 42, 34, "#347d40"),
                     (-62, -186, 52, 38, "#3e9b4f"), (62, -186, 52, 38, "#3e9b4f"), (0, -204, 58, 36, "#4aa95a")))
        branches = "".join(f'<path d="{d}" stroke="{INK}" stroke-width="{w + 5}" fill="none" stroke-linecap="round"/><path d="{d}" stroke="{bark}" stroke-width="{w}" fill="none" stroke-linecap="round"/>'
                           for d, w in (("M-14 -78 Q-34 -112 -84 -122", 9), ("M14 -78 Q36 -110 88 -120", 9), ("M-10 -84 Q-26 -138 -58 -170", 9), ("M10 -84 Q28 -138 60 -168", 9), ("M0 -84 Q-4 -140 4 -184", 9)))
        front = leaf(((-114, -120, 24, 16, "#4aa95a"), (112, -116, 26, 17, "#4aa95a"), (-76, -160, 24, 17, "#5cb85c"), (80, -158, 24, 17, "#5cb85c"), (-26, -196, 26, 17, "#6cc46a"), (30, -200, 26, 17, "#6cc46a"), (0, -160, 22, 14, "#4aa95a")))
        roots = "".join(f'<path d="{d}" stroke="{INK}" stroke-width="{w + 5}" fill="none" stroke-linecap="round"/><path d="{d}" stroke="{bark}" stroke-width="{w}" fill="none" stroke-linecap="round"/>'
                        for d, w in (("M-36 4 Q-62 18 -100 20", 7), ("M36 4 Q64 18 102 20", 7), ("M-30 12 Q-46 28 -72 34", 7), ("M30 12 Q48 28 74 34", 7), ("M-12 16 Q-16 30 -30 40", 6), ("M12 16 Q16 30 32 40", 6)))
        trunk = "M-22 -88 Q-24 -30 -52 14 Q-34 24 -18 18 Q0 28 18 18 Q34 24 52 14 Q24 -30 22 -88 Q0 -98 -22 -88Z"
        folds = (f'<path d="M-12 -86 Q-14 -30 -30 14 M2 -90 Q-4 -30 -6 18 M12 -86 Q12 -30 24 14" stroke="{dark}" stroke-width="4" fill="none" stroke-linecap="round"/>'
                 f'<path d="M-17 -82 Q-20 -30 -40 10 M-5 -86 Q-9 -30 -18 14 M8 -86 Q6 -30 10 16 M17 -80 Q19 -30 38 10" stroke="{light}" stroke-width="3" fill="none" stroke-linecap="round"/>')
        return g(back + roots + branches + f'<path d="{trunk}" fill="{bark}" {O}/>{folds}{front}', x, y, s)
    if dry:  # a thirsty tree in the drought: thin brown leaves, bare branches and leaves on the ground
        twigs = "M0 -40 L-24 -78 M0 -48 L22 -84 M-2 -44 L0 -98 M-14 -62 L-34 -64 M12 -68 L32 -66 M0 -78 L-10 -96"
        clumps = "".join(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{c}" {O2}/>' for cx, cy, rx, ry, c in
                         ((-32, -80, 17, 12, "#a9793f"), (30, -86, 18, 12, "#b98a4a"), (-10, -106, 19, 12, "#c79a58"), (18, -108, 13, 9, "#a9793f"), (-38, -62, 11, 7, "#c79a58"), (38, -64, 11, 7, "#a9793f")))
        fallen = "".join(f'<ellipse cx="{cx}" cy="{cy}" rx="5" ry="2.6" fill="{c}" stroke="{INK}" stroke-width="1.2" transform="rotate({a} {cx} {cy})"/>' for cx, cy, a, c in
                         ((-34, 10, 20, "#a9793f"), (-20, 16, -25, "#c79a58"), (24, 13, 15, "#b98a4a"), (40, 8, -20, "#a9793f"), (28, -34, 60, "#c79a58")))
        return g(f'<path d="{twigs}" stroke="{INK}" stroke-width="9" fill="none" stroke-linecap="round"/><path d="{twigs}" stroke="#8a6440" stroke-width="5" fill="none" stroke-linecap="round"/>'
                 f'<path d="M-9 10 L-6 -46 H6 L9 10Z" fill="#8a6440" {O2}/><path d="M-1 4 L1 -20 M4 -8 L3 -34" stroke="#5e4128" stroke-width="2"/>{clumps}{fallen}', x, y, s)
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
def gong(x, y, s=1.0, stand=True):
    """A dark bronze gong on a rope, with a raised boss. stand=True hangs it from a wooden frame."""
    frame = (f'<path d="M-62 32 V-104 M62 32 V-104" stroke="{INK}" stroke-width="12" stroke-linecap="round"/><path d="M-62 32 V-104 M62 32 V-104" stroke="#8a5a32" stroke-width="7" stroke-linecap="round"/>'
             f'<path d="M-74 -104 H74" stroke="{INK}" stroke-width="14" stroke-linecap="round"/><path d="M-74 -104 H74" stroke="#a06a3a" stroke-width="9" stroke-linecap="round"/>') if stand else ""
    rope = "M-22 -72 Q-14 -106 0 -106 Q14 -106 22 -72"
    specks = "".join(f'<circle cx="{math.cos(a) * r:.0f}" cy="{-34 + math.sin(a) * r:.0f}" r="{z}" fill="#a9843f" opacity=".7"/>'
                     for a, r, z in [(i * 2.4, 21 + (i * 7) % 24, 1.4 + i % 3 * 0.6) for i in range(22)])
    return g(f'{frame}<path d="{rope}" stroke="{INK}" stroke-width="9" fill="none"/><path d="{rope}" stroke="#b08a55" stroke-width="5" fill="none"/>'
             f'<path d="{rope}" stroke="#7a5a30" stroke-width="5" stroke-dasharray="2 4" fill="none"/>'
             f'<circle cx="0" cy="-34" r="49" fill="#5d4a2c" {O}/><circle cx="0" cy="-34" r="43" fill="#7a6138"/>'
             f'<circle cx="0" cy="-34" r="29" fill="#685230" stroke="#4a3a21" stroke-width="2.5"/>{specks}'
             f'<path d="M-37 -50 Q-28 -70 -8 -74" stroke="#c9a65c" stroke-width="3.5" fill="none" stroke-linecap="round" opacity=".8"/>'
             f'<circle cx="0" cy="-34" r="13" fill="#c1913f" {O2}/><circle cx="-4" cy="-38" r="4.5" fill="#f0cf86"/>', x, y, s)


def jar(x, y, s=1.0):
    """A tapai jar: honey-brown glaze, small loops on the shoulder, wire round the neck and a bamboo straw."""
    glaze, dark, light = "#c17f24", "#8a5413", "#e5ab4d"
    body = "M-33 -112 Q-34 -102 -40 -97 Q-68 -82 -66 -54 Q-63 -20 -38 -2 Q0 8 38 -2 Q63 -20 66 -54 Q68 -82 40 -97 Q34 -102 33 -112Z"
    loop = lambda lx, ly, r: (f'<circle cx="{lx}" cy="{ly}" r="{r}" fill="none" stroke="{INK}" stroke-width="8"/><circle cx="{lx}" cy="{ly}" r="{r}" fill="none" stroke="{light}" stroke-width="4.5"/>')
    straw = "M4 -112 L20 -178"
    return g(loop(-50, -92, 7) + loop(50, -92, 7) + f'<path d="{body}" fill="{glaze}" {O}/>'
             f'<path d="M38 -96 Q64 -80 62 -54 Q59 -22 36 -5 Q20 0 6 1 Q44 -22 46 -56 Q47 -82 38 -96Z" fill="{dark}" opacity=".45"/>'
             f'<path d="M-63 -46 Q0 -32 63 -46 M-57 -26 Q0 -12 57 -26 M-46 -11 Q0 0 46 -11" stroke="{dark}" stroke-width="2" fill="none" opacity=".7"/>'
             f'<path d="M-50 -72 Q-56 -50 -46 -32" stroke="#ffdf9a" stroke-width="7" fill="none" stroke-linecap="round"/><circle cx="-41" cy="-22" r="3.5" fill="#ffdf9a"/>'
             + loop(0, -82, 7.5) +
             f'<path d="M-35 -101 Q0 -91 35 -101" stroke="{INK}" stroke-width="6.5" fill="none" stroke-linecap="round"/><path d="M-35 -101 Q0 -91 35 -101" stroke="{SILVER}" stroke-width="3.5" fill="none" stroke-linecap="round"/>'
             f'<path d="M-46 -90 Q-22 -78 -6 -79 M6 -79 Q24 -78 46 -90" stroke="{SILVER}" stroke-width="2.4" fill="none"/>'
             f'<ellipse cx="0" cy="-114" rx="40" ry="11" fill="{light}" {O}/><ellipse cx="0" cy="-114" rx="31" ry="7" fill="#3b2411" {O2}/>'
             f'<path d="M-26 -111 Q0 -104 26 -111 Q12 -107 0 -107 Q-14 -107 -26 -111Z" fill="#f3e3bd"/>'
             f'<path d="{straw}" stroke="{INK}" stroke-width="11" stroke-linecap="round"/><path d="{straw}" stroke="#ead08c" stroke-width="6.5" stroke-linecap="round"/><path d="M8 -146 l8 2" stroke="#a98436" stroke-width="2.5"/>'
             f'<path d="M-29 -110 Q0 -101 29 -110 L31 -113 Q34 -106 24 -104 Q0 -98 -24 -104 Q-34 -106 -31 -113Z" fill="{light}"/><path d="M-30 -111 Q0 -101 30 -111" stroke="{INK}" stroke-width="2" fill="none"/>', x, y, s)


def sompoton(x, y, s=1.0):
    """A gourd with a blowing neck on the left and bamboo pipes standing in it, tied with dark cord."""
    def pipe(px, top, w=10.5):
        return (f'<rect x="{px}" y="{top}" width="{w}" height="{-44 - top}" rx="2" fill="#e3bd74" {O2}/>'
                f'<path d="M{px + 3} {top + 5} V-50" stroke="#f6dfa8" stroke-width="2.2"/><ellipse cx="{px + w / 2}" cy="{top + 1}" rx="{w / 2 - 1}" ry="2.4" fill="#7a5426"/>')
    tall = pipe(-9, -166) + pipe(2, -186) + pipe(13, -180) + pipe(24, -138)
    short = "".join(pipe(px, top) for px, top in ((-9, -112), (2, -116), (13, -113), (24, -110)))
    cord = lambda cy, x0, x1: f'<path d="M{x0} {cy} H{x1}" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>'
    return g(f'<g transform="rotate(5 14 -40)">{tall}{cord(-154, -9, 24)}{short}{cord(-100, -9, 35)}{cord(-66, -9, 35)}</g>'
             f'<path d="M-62 -22 Q-34 -26 -16 -44 Q-2 -58 18 -58 A33 33 0 1 1 6 5 Q-20 0 -34 -6 Q-48 -9 -62 -8Z" fill="#c98a3f" {O}/>'
             f'<ellipse cx="-62" cy="-15" rx="4" ry="7.5" fill="#6b4423" {O2}/><path d="M-6 -46 q8 -7 22 -7 M-10 -12 q18 14 38 6" stroke="#eab968" stroke-width="5" fill="none" stroke-linecap="round" opacity=".85"/>', x, y, s)


def rice_stalk(x, y, s=1.0):
    """A clump of ripe paddy: pointed green leaves and golden ears that bend over with the weight of the grain."""
    leaves = "".join(f'<path d="M{b - 3} 0 Q{b + dx * .22 - 5:.0f} {-h * .62:.0f} {b + dx} {-h} Q{b + dx * .5 + 6:.0f} {-h * .45:.0f} {b + 5} 0Z" fill="{c}" stroke="{FOREST}" stroke-width="2" stroke-linejoin="round"/>'
                     for b, dx, h, c in ((-4, -62, 128, PADDY), (4, 64, 132, PADDY), (-3, -34, 158, PADDY_LT), (3, 36, 160, "#5cb85c"), (0, -8, 176, PADDY),
                                         (2, 14, 170, PADDY_LT), (-6, -74, 74, "#5cb85c"), (6, 76, 78, PADDY)))
    ears = ""
    for dx, top, end in ((-46, 176, -96), (48, 180, -98), (-68, 146, -56), (70, 148, -58), (-34, 126, -40), (36, 128, -42)):
        p = [(0, -14), (dx * .1, -top * .85), (dx * .75, -top * 1.12), (dx, end)]
        def at(t):
            u = 1 - t
            return tuple(u**3 * p[0][i] + 3 * u * u * t * p[1][i] + 3 * u * t * t * p[2][i] + t**3 * p[3][i] for i in (0, 1))
        ears += f'<path d="M0 -14 C{p[1][0]:.0f} {p[1][1]:.0f} {p[2][0]:.0f} {p[2][1]:.0f} {dx} {end}" stroke="#8a9a3a" stroke-width="3.5" fill="none"/>'
        for i in range(11):
            t = .52 + i * .048
            (ax, ay), (bx, by) = at(t), at(min(t + .02, 1.02))
            a = math.degrees(math.atan2(by - ay, bx - ax)) + (24 if i % 2 else -24)
            off = 3.6 if i % 2 else -3.6
            ears += (f'<ellipse rx="7" ry="4" fill="{GOLD if i % 3 else "#ffd35a"}" stroke="#8a5f10" stroke-width="1.5" '
                     f'transform="translate({ax:.1f} {ay:.1f}) rotate({a:.0f}) translate(3 {off})"/>')
    return g(leaves + ears + f'<path d="M-8 2 Q0 -14 8 2Z" fill="{PADDY}" stroke="{FOREST}" stroke-width="2"/>', x, y, s)


def wakid(x, y, s=1.0):
    """A carrying basket: slim bamboo strips, wider at the top, tied with dark rattan, with one woven strap for each shoulder."""
    # half-width of the basket at each height
    half = lambda h: 27 + 17 * max(0.0, (h - 42) / 58) ** 1.5
    side = "M-27 0 L-27 -42 Q-29 -76 -44 -100 L44 -100 Q29 -76 27 -42 L27 0 Q0 9 -27 0Z"
    strips = "".join(f'<path d="M{27 * k / 5:.1f} 3 L{27 * k / 5:.1f} -42 Q{29 * k / 5:.1f} -76 {44 * k / 5:.1f} -100" stroke="#a97c3c" stroke-width="1.8" fill="none"/>' for k in range(-4, 5))
    ties = "".join(f'<path d="M{-half(h):.0f} {-h} Q0 {-h + 11} {half(h):.0f} {-h}" stroke="#4a2f1c" stroke-width="3.6" fill="none" stroke-dasharray="5 1"/>' for h in (84, 68, 52))
    strap = "M-17 -92 Q-34 -44 -15 -2 M17 -92 Q34 -44 15 -2"
    return g(f'<path d="{side}" fill="#e6c07c" {O}/>{strips}{ties}<path d="M-27 -10 Q0 -1 27 -10 L27 0 Q0 9 -27 0Z" fill="#5e3a20" {O2}/>'
             f'<path d="{strap}" stroke="{INK}" stroke-width="12" fill="none"/><path d="{strap}" stroke="#c2965a" stroke-width="8" fill="none"/><path d="{strap}" stroke="#7d5a2c" stroke-width="8" stroke-dasharray="1.6 4" fill="none"/>'
             f'<ellipse cx="0" cy="-100" rx="45" ry="12" fill="#6b4a26" {O}/><ellipse cx="0" cy="-99" rx="36" ry="7" fill="#3d2917"/>'
             f'<ellipse cx="0" cy="-100" rx="41" ry="9.5" fill="none" stroke="#e6c07c" stroke-width="5"/><ellipse cx="0" cy="-100" rx="41" ry="9.5" fill="none" stroke="#a97c3c" stroke-width="5" stroke-dasharray="1.5 5"/>', x, y, s)


def _sogit_things():
    """The things used in a sogit: a chicken, a small gong, a basket with a gourd and rice, bamboo and a parang (200 x 200)."""
    chicken = (f'<path d="M60 66 l-5 15 m0 0 l-7 3 m7 -3 l2 6 m-2 -6 l7 4 M76 66 l0 15 m0 0 l-7 3 m7 -3 l2 6 m-2 -6 l7 4" stroke="#e0a030" stroke-width="3.2" fill="none" stroke-linecap="round"/>'
               f'<path d="M36 44 Q22 34 24 16 Q34 22 40 30 Q38 18 44 12 Q52 24 52 36 Q66 42 78 34 Q82 24 88 20 Q100 18 103 28 Q104 36 98 42 Q98 62 78 69 Q50 74 36 44Z" fill="#a8562a" {O}/>'
               f'<path d="M48 48 Q62 40 78 50 Q72 62 56 60 Q48 56 48 48Z" fill="#7c3a1c" {O2}/><path d="M28 20 Q34 30 42 38 M45 18 Q48 28 48 36" stroke="#4a2a1a" stroke-width="3" fill="none" stroke-linecap="round"/>'
               f'<path d="M84 21 q0 -9 6 -6 q2 -8 7 -2 q6 -3 5 7 q-9 -4 -18 1z" fill="{RED}" {O2}/><path d="M102 28 l10 4 -10 4z" fill="{SUNNY}" {O2}/>'
               f'<path d="M98 38 q6 1 4 9 q-7 0 -6 -8z" fill="{RED}" {O2}/><circle cx="94" cy="28" r="2.8" fill="{INK}"/><path d="M80 38 q8 6 16 4" stroke="#d98a4a" stroke-width="3" fill="none" stroke-linecap="round"/>')
    bamboo = (f'<g transform="rotate(8 160 70)"><rect x="146" y="26" width="28" height="84" rx="5" fill="#5f9e3f" {O}/><path d="M152 32 V104" stroke="#9fd07a" stroke-width="4" stroke-linecap="round"/>'
              f'<path d="M146 76 q14 6 28 0" stroke="{FOREST}" stroke-width="3" fill="none"/><ellipse cx="160" cy="27" rx="14" ry="6" fill="#e9dca0" {O2}/>'
              f'<path d="M144 40 Q160 48 176 40 Q184 54 178 72" stroke="{RED}" stroke-width="4" fill="none" stroke-linecap="round"/><circle cx="178" cy="76" r="4" fill="{SUNNY}" {O2}/><circle cx="178" cy="84" r="3.4" fill="#4a90d9" {O2}/></g>')
    small_gong = (f'<path d="M117 140 Q113 172 128 178 Q155 186 182 178 Q196 172 192 140Z" fill="#2f2a2e" {O}/><ellipse cx="154.5" cy="140" rx="38" ry="13" fill="#4a4348" {O}/>'
                  f'<ellipse cx="154.5" cy="142" rx="30" ry="8.5" fill="#201c20"/><ellipse cx="154.5" cy="143" rx="11" ry="4" fill="#4a4348"/><path d="M124 154 q2 14 8 18" stroke="#7d747b" stroke-width="3" fill="none" stroke-linecap="round"/>')
    rim = "M17 138 Q62 156 108 138"
    basket = (f'<path d="M22 138 Q20 82 62 82 Q104 82 102 138" stroke="{INK}" stroke-width="11" fill="none"/><path d="M22 138 Q20 82 62 82 Q104 82 102 138" stroke="#d9a95a" stroke-width="7" fill="none"/>'
              f'<path d="M22 138 Q20 82 62 82 Q104 82 102 138" stroke="#9c6f30" stroke-width="7" stroke-dasharray="2 5" fill="none"/><ellipse cx="62" cy="138" rx="45" ry="11" fill="#7a5426" {O2}/>'
              f'<ellipse cx="42" cy="137" rx="19" ry="7" fill="{SUNNY}" {O2}/><path d="M33 135 h.1 M40 133 h.1 M47 136 h.1 M38 138 h.1 M52 134 h.1" stroke="#b98a20" stroke-width="3" stroke-linecap="round"/>'
              f'<path d="M64 140 Q50 108 70 104 H88 Q106 110 92 140Z" fill="#6d5b48" {O}/><ellipse cx="79" cy="105" rx="11" ry="4.5" fill="#2f261d" {O2}/>'
              + "".join(f'<circle cx="{cx}" cy="{cy}" r="1.6" fill="#d8c9ac"/>' for cx, cy in ((66, 116), (74, 122), (84, 115), (92, 121), (70, 130), (81, 131), (89, 130), (62, 124))) +
              f'<path d="M17 138 Q24 176 38 180 Q62 186 88 180 Q102 174 108 138 Q62 156 17 138Z" fill="#dcae62" {O}/>'
              f'<path d="M22 154 Q62 170 104 154 M27 167 Q62 180 98 167" stroke="#9c6f30" stroke-width="3" fill="none"/>'
              + "".join(f'<path d="M{34 + i * 11.5:.0f} {146 + (3 - abs(i - 2.5)) * 1:.0f} L{40 + i * 9:.0f} 180" stroke="#9c6f30" stroke-width="2"/>' for i in range(6)) +
              f'<path d="{rim}" stroke="{INK}" stroke-width="9" fill="none" stroke-linecap="round"/><path d="{rim}" stroke="#ecc680" stroke-width="5.5" fill="none" stroke-linecap="round"/><path d="{rim}" stroke="#9c6f30" stroke-width="5.5" stroke-dasharray="2 5" fill="none"/>')
    parang = (f'<path d="M48 170 Q84 166 128 146 L134 150 Q122 170 52 180Z" fill="{SILVER}" {O2}/><path d="M56 175 Q94 170 126 153" stroke="#fff" stroke-width="2" fill="none"/>'
              f'<path d="M22 176 L50 168 L53 181 L26 188Z" fill="#4a2f1c" {O2}/><path d="M44 170 l3 13" stroke="{GOLD}" stroke-width="4"/>')
    return bamboo + chicken + small_gong + basket + parang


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
    if kind == "siga":
        return _siga()
    if kind == "flower":  # hibiscus in the hair
        petals = "".join(f'<ellipse cx="{36 + math.cos(a) * 9:.1f}" cy="{-208 + math.sin(a) * 9:.1f}" rx="9" ry="7" '
                         f'transform="rotate({math.degrees(a):.0f} {36 + math.cos(a) * 9:.1f} {-208 + math.sin(a) * 9:.1f})" fill="{RED}" {O2}/>'
                         for a in [i * 2 * math.pi / 5 for i in range(5)])
        return petals + f'<circle cx="36" cy="-208" r="4" fill="{SUNNY}"/>'
    if kind == "crown":
        return _jewelled_crown()
    if kind == "topknot":
        return f'<circle cx="0" cy="-228" r="14" fill="{HAIR}" {O}/><rect x="-14" y="-232" width="28" height="7" rx="3" fill="{GOLD}" {O2}/>'
    return ""


ARM_POSES = {  # each arm is one curve: shoulder, elbow, hand
    "down": ("M-34 -112 Q-50 -80 -44 -54", "M34 -112 Q50 -80 44 -54"),
    "up": ("M-34 -112 Q-62 -130 -66 -168", "M34 -112 Q62 -130 66 -168"),
    "wave": ("M-34 -112 Q-50 -80 -44 -54", "M34 -112 Q62 -130 66 -168"),
    "out": ("M-34 -112 Q-64 -110 -86 -120", "M34 -112 Q64 -110 86 -120"),
    "hug": ("M-34 -112 Q-14 -80 6 -88", "M34 -112 Q14 -80 -6 -88"),
    "hold": ("M-34 -112 Q-40 -82 -16 -78", "M34 -112 Q40 -82 16 -78"),
}


def _arms(pose, sleeve, skin):
    out = ""
    for d in ARM_POSES[pose]:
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


def widow(x, y, s=1.0, **kw):
    kw.setdefault("headwear", "flower")
    return person(x, y, s, outfit="sinuangga", skin=SKINS[1], hair="long", **kw)


def prince(x, y, s=1.0, **kw):
    kw.setdefault("headwear", "topknot")
    return person(x, y, s, outfit="robe", skin=SKINS[0], hair="short", **kw)


# Characters drawn in more detail than person() allows, from reference photos.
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


def _lace(d, color=GOLD, w=3.5):
    """Lace trim along a path: a line with small round scallops."""
    return (f'<path d="{d}" stroke="{color}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" stroke="{color}" stroke-width="{w + 2.4:.1f}" stroke-dasharray="0.1 5.5" fill="none" stroke-linecap="round"/>')


def _arm_point(d, t):
    """How far along an arm's curve t (0 to 1) is: the curve up to there, that point, and the direction across the arm."""
    x0, y0, x1, y1, x2, y2 = (float(n) for n in re.findall(r"-?[0-9.]+", d))
    qx, qy = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
    rx, ry = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
    ex, ey = qx + (rx - qx) * t, qy + (ry - qy) * t
    size = math.hypot(rx - qx, ry - qy)
    return f"M{x0:g} {y0:g} Q{qx:.1f} {qy:.1f} {ex:.1f} {ey:.1f}", (ex, ey), (-(ry - qy) / size, (rx - qx) / size)


def _arm_band(d, t, color, w=4.5, half=9):
    """A line across the arm at t."""
    _, (x, y), (nx, ny) = _arm_point(d, t)
    return (f'<path d="M{x - nx * half:.1f} {y - ny * half:.1f} L{x + nx * half:.1f} {y + ny * half:.1f}" '
            f'stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>')


def _sleeves(pose, skin, length, trim):
    """Arms with sleeves that stop part of the way down (length 0 to 1), edged with trim."""
    out = ""
    for d in ARM_POSES[pose]:
        x0, y0 = d.split()[0][1:], d.split()[1]
        hx, hy = d.split()[-2:]
        out += (f'<path d="{d}" stroke="{INK}" stroke-width="20" fill="none" stroke-linecap="round"/>'
                f'<path d="{d}" stroke="{skin}" stroke-width="14" fill="none" stroke-linecap="round"/>'
                f'<circle cx="{hx}" cy="{hy}" r="9" fill="{skin}" {O2}/>')
        if length > 0.2:
            sleeve = _arm_point(d, length)[0]
            out += (f'<path d="{sleeve}" stroke="{INK}" stroke-width="22" fill="none"/><path d="{sleeve}" stroke="{VELVET}" stroke-width="17" fill="none"/>'
                    f'<circle cx="{x0}" cy="{y0}" r="8.5" fill="{VELVET}"/>')
        out += _arm_band(d, length, trim)
    return out


def _trousers(trim):
    """Long black trousers with lace down the outside of each leg."""
    return (f'<path d="M-22 0 v-8 M22 0 v-8" stroke="{INK}" stroke-width="13" stroke-linecap="round"/>'
            f'<path d="M-37 -56 L-38 -7 L-7 -7 L-2 -38 L2 -38 L7 -7 L38 -7 L37 -56Z" fill="{VELVET}" {O}/>'
            + _lace("M-32 -46 L-33 -10", trim, 2.5) + _lace("M32 -46 L33 -10", trim, 2.5))


def _siga(worn=True):
    """The siga from a reference photo: black cloth woven with coloured patterns, a pointed front and gold lace edges.

    worn=False rounds the bottom edge, for showing the siga on its own.
    """
    dip = -205 if worn else -169                                               # curve of the bottom edge
    band = f"M-49 -183 Q0 {dip} 49 -183 L51 -211 Q0 {dip - 25} -51 -211Z"
    front = f"M-54 -234 L-7 -275 Q0 -280 7 -275 L54 -234 Q53 -218 48 -204 Q0 {dip - 21} -48 -204 Q-53 -218 -54 -234Z"
    maroon, white, lime, coral, green = "#a3343a", "#eceae4", "#c3c655", "#ef7f5e", "#4c8a57"
    # white bud in the middle, leaves and dark red corners on both sides
    motif = (f'<path d="M-50 -226 L0 -268 L50 -226" stroke="{green}" stroke-width="3" fill="none"/>'
             f'<path d="M0 -260 L7.5 -247 L3.5 -240 V-198 H-3.5 V-240 L-7.5 -247Z" fill="{white}"/>' + "".join(
        f'<path d="M{k * 6} -212 L{k * 9} -241 L{k * 15} -232 L{k * 22} -240 L{k * 24} -229 L{k * 35} -231 L{k * 28} -218 L{k * 32} -211Z" fill="{lime}"/>'
        f'<path d="M{k * 10} -213 L{k * 17} -227 L{k * 24} -214Z" fill="{green}"/>'
        f'<path d="M{k * 10} -254 L{k * 27} -242 L{k * 14} -243Z M{k * 31} -238 L{k * 50} -224 L{k * 46} -213 L{k * 37} -222Z" fill="{maroon}"/>'
        f'<path d="M{k * 6} -209 L{k * 28} -211 L{k * 47} -217 L{k * 44} -205 L{k * 24} -201 L{k * 6} -196Z" fill="{white}"/>' for k in (-1, 1)))
    mid = lambda x: (dip + 183) / 2 * (1 - (x / 49) ** 2)                       # how far the band bends at x
    cloth = "".join(f'<path d="M{x} {-187 + mid(x):.1f} l9 -20 l9 20Z" fill="{c}"/><path d="M{x + 9.5} {-208 + mid(x + 9):.1f} l8 18 l8 -18Z" fill="{c2}"/>'
                    for x, c, c2 in zip(range(-54, 50, 17), [maroon, coral, lime, maroon, coral, maroon, lime], [lime, white, maroon, white, lime, white, maroon]))
    # thin dark lines across everything make the colours look stitched
    weave = "".join(f'<path d="M-60 {y} H60" stroke="{VELVET}" stroke-width="0.9"/>' for y in range(-270, -166, 3))
    name = "worn" if worn else "flat"
    strip = f"M50 -207 Q34 {-197 + mid(34):.0f} 6 {-187 + mid(6):.0f}"
    lace = lambda d: (f'<path d="{d}" stroke="{GOLD_DK}" stroke-width="9.5" stroke-dasharray="0.1 4" stroke-linecap="round" fill="none"/>'
                      f'<path d="{d}" stroke="{GOLD}" stroke-width="8" stroke-dasharray="0.1 4" stroke-linecap="round" fill="none"/>'
                      f'<path d="{d}" stroke="{GOLD}" stroke-width="6" stroke-linejoin="round" fill="none"/>'
                      f'<path d="{d}" stroke="{GOLD_DK}" stroke-width="1.8" stroke-dasharray="1.4 2" fill="none"/>')
    return (f'<defs><clipPath id="siga-band-{name}"><path d="{band}"/></clipPath><clipPath id="siga-front"><path d="{front}"/></clipPath></defs>'
            f'<path d="{band}" fill="{VELVET}"/><g clip-path="url(#siga-band-{name})">{cloth}{weave}'
            f'<path d="{strip}" stroke="{RED}" stroke-width="7" fill="none" transform="translate(0.8 1.8)"/>{lace(strip)}</g><path d="{band}" fill="none" {O}/>'
            f'<path d="{front}" fill="{VELVET}"/><g clip-path="url(#siga-front)">{motif}{weave}'
            f'<path d="M-54 -230 L-5 -273 Q0 -277 5 -273 L54 -230" stroke="{RED}" stroke-width="8" fill="none"/></g><path d="{front}" fill="none" {O}/>'
            + lace("M-53 -234 L-6 -275 Q0 -280 6 -275 L53 -234"))


def _red_gold_lace(d):
    """Yellow scalloped lace with a red line through it."""
    return _lace(d, GOLD, 3.6) + f'<path d="{d}" stroke="{RED}" stroke-width="1.8" fill="none" stroke-linecap="round"/>'


def kinoingan(x, y, s=1.0, arms="down", mouth="smile"):
    """Huminodun's father, from a photo of a man in a long black jacket with red and gold lace and a woven siga."""
    skin = SKINS[2]
    buttons = "".join(f'<circle cx="0" cy="{by}" r="3" fill="{SUNNY}" {O2}/>' for by in (-112, -99, -86, -73, -60, -47))
    body = (f'<path d="M-20 0 v-8 M20 0 v-8" stroke="{INK}" stroke-width="13" stroke-linecap="round"/>'
            f'<path d="M-34 -50 L-34 -7 L-6 -7 L-2 -32 L2 -32 L6 -7 L34 -7 L34 -50Z" fill="#34313b" {O}/>'
            f'<path d="M-36 -128 Q0 -136 36 -128 L42 -36 Q0 -28 -42 -36Z" fill="{VELVET}" {O}/>'
            + "".join(_red_gold_lace(d) for d in ("M-31 -126 Q-31 -105 -11 -99", "M31 -126 Q31 -105 11 -99", "M-38 -66 L-12 -63", "M38 -66 L12 -63",
                                                  "M-10 -126 V-35", "M10 -126 V-35", "M-17 -129 Q0 -119 17 -129")) + buttons)
    bands = "".join(_arm_band(d, t, c, w) for d in ARM_POSES[arms] for t in (0.5, 0.84) for c, w in ((GOLD, 5.5), (RED, 1.8)))
    head = _head(skin, "short", "open", "", mouth)
    return g(body + _sleeves(arms, skin, 0.84, GOLD) + bands + head + _siga(), x, y, s)


def _boy_cap():
    """Tall black cap, pointed like a mountain, edged with gold lace."""
    return (f'<path d="M-49 -183 Q0 -205 49 -183 L51 -210 Q42 -246 0 -268 Q-42 -246 -51 -210Z" fill="{VELVET}" {O}/>'
            + _lace("M-51 -210 Q-42 -246 0 -268 Q42 -246 51 -210", GOLD, 4) +
            f'<path d="M-36 -214 L-27 -224 L-22 -224 L-15 -236 L-9 -237 L0 -250 L9 -237 L15 -236 L22 -224 L27 -224 L36 -214" stroke="{GOLD}" stroke-width="2.4" fill="none" stroke-linejoin="round"/>'
            + _lace("M-49 -204 Q0 -225 49 -204", GOLD, 4) +
            f'<path d="M-47 -190 q5 -7 9 -3 t9 -3 t9 -2 t10 -1 t10 0 t10 1 t9 2 t9 3 t9 3" stroke="{GOLD}" stroke-width="2.4" fill="none"/>')


def village_boy(x, y, s=1.0, arms="down", mouth="smile", skin=SKINS[2], basket=False):
    """A boy in a short-sleeved black shirt and trousers with gold lace."""
    body = (_trousers(GOLD) + f'<path d="M-36 -128 Q0 -136 36 -128 L41 -46 Q0 -38 -41 -46Z" fill="{VELVET}" {O}/>'
            + _lace("M-32 -126 Q-32 -104 -11 -98", GOLD, 3) + _lace("M32 -126 Q32 -104 11 -98", GOLD, 3)
            + _lace("M-10 -126 V-46", GOLD, 3.5) + _lace("M10 -126 V-46", GOLD, 3.5)
            + _lace("M-37 -66 L-12 -63", GOLD, 2.5) + _lace("M37 -66 L12 -63", GOLD, 2.5) + _lace("M-17 -129 Q0 -119 17 -129", GOLD, 3.5))
    back = wakid(-40, -80, 0.62) if basket else ""
    return g(back + body + _sleeves(arms, skin, 0.5, GOLD) + _head(skin, "short", "open", "", mouth) + _boy_cap(), x, y, s)


def village_girl(x, y, s=1.0, arms="down", mouth="smile", skin=SKINS[0], hair="bun", basket=False):
    """A girl in a sleeveless black blouse with gold buttons and a long black skirt. hair: "bun" or "plaits"."""
    lace = ORANGE_LACE
    buttons = "".join(f'<circle cx="{k * bx}" cy="{by}" r="3.1" fill="{GOLD}" {O2}/>' for k in (-1, 1)
                      for bx, by in ((17, -122), (12.5, -114), (8, -106), (6, -97), (6, -88), (6, -79), (6, -70)))
    body = (f'<path d="M-20 0 v-10 M20 0 v-10" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'
            f'<path d="M-38 -66 L-41 -6 Q0 3 41 -6 L38 -66Z" fill="{VELVET}" {O}/>'
            + _lace("M0 -58 V-3", lace, 2.2) + _lace("M-39 -38 Q0 -31 39 -38", lace, 2.2) + _lace("M-40 -9 Q0 0 40 -9", lace, 2.2) +
            f'<path d="M-36 -128 Q0 -136 36 -128 L41 -62 Q18 -50 0 -60 Q-18 -50 -41 -62Z" fill="{VELVET}" {O}/>'
            f'<path d="M-14 -132 L0 -107 L14 -132Z" fill="{skin}"/>'
            + _lace("M-22 -129 L-2 -101 V-61", lace, 2.4) + _lace("M22 -129 L2 -101 V-61", lace, 2.4)
            + _lace("M-39 -62 Q-18 -52 -1 -61", lace, 2.4) + _lace("M39 -62 Q18 -52 1 -61", lace, 2.4) + buttons)
    behind = f'<circle cx="0" cy="-226" r="20" fill="{HAIR}" {O}/>' if hair == "bun" else ""
    plaits = "" if hair == "bun" else "".join(
        f'<path d="M{k * 42} -160 Q{k * 58} -140 {k * 49} -112" stroke="{INK}" stroke-width="17" fill="none" stroke-linecap="round"/>'
        f'<path d="M{k * 42} -160 Q{k * 58} -140 {k * 49} -112" stroke="{HAIR}" stroke-width="12" fill="none" stroke-linecap="round"/>'
        f'<path d="M{k * 44} -121 L{k * 57} -117" stroke="{RED}" stroke-width="5" stroke-linecap="round"/>' for k in (-1, 1))
    back = wakid(-40, -80, 0.62) if basket else ""
    return g(back + body + _sleeves(arms, skin, 0.12, lace) + plaits + behind + _head(skin, "short", "open", "flower", mouth), x, y, s)


def villager(x, y, s=1.0, i=0, **kw):
    """Village children: 0 and 2 are boys, 1 and 3 are girls."""
    if i % 2 == 0:
        return village_boy(x, y, s, skin=SKINS[2 if i == 0 else 3], **kw)
    return village_girl(x, y, s, skin=SKINS[0 if i == 1 else 1], hair="bun" if i == 1 else "plaits", **kw)


def _jewelled_crown():
    """Unduk Ngadau crown: a small silver crown on top of the head, with pink stones on its points and a beaded band."""
    def at(deg, r):  # a point r out from the middle of the head (270 degrees is straight up)
        a = math.radians(deg)
        return math.cos(a) * r, -172 + math.sin(a) * r
    xy = lambda deg, r: "{:.1f} {:.1f}".format(*at(deg, r))
    n, first, last, base = 7, 233, 307, 50
    gap = (last - first) / (n - 1)
    points = [(first + i * gap, 66 + 23 * math.sin(math.pi * i / (n - 1)) ** 1.3) for i in range(n)]
    outline = f"M{xy(first - gap * .45, base)}"
    for i, (deg, r) in enumerate(points):
        outline += f" L{xy(deg - gap * .38, r - 5)} Q{xy(deg - gap * .12, r - 1)} {xy(deg, r + 2)} Q{xy(deg + gap * .12, r - 1)} {xy(deg + gap * .38, r - 5)}"
        if i < n - 1:
            outline += f" L{xy(deg + gap / 2, base + ((r + points[i + 1][1]) / 2 - base) * .66)}"
    outline += f" L{xy(last + gap * .45, base)} A{base} {base} 0 0 0 {xy(first - gap * .45, base)}Z"

    def stone(deg, r, w, h, color, halo):
        x, y = at(deg, r)
        return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({deg + 90:.0f})"><ellipse rx="{w + halo}" ry="{h + halo}" fill="#f7fafc" stroke="{INK}" stroke-width="1.4"/>'
                f'<ellipse rx="{w}" ry="{h}" fill="{color}"/><ellipse cx="{-w * .3:.1f}" cy="{-h * .35:.1f}" rx="{w * .3:.1f}" ry="{h * .28:.1f}" fill="#ffd3e2"/></g>')
    petals = row = tips = ""
    for i, (deg, r) in enumerate(points):
        middle = (base + 5 + r) / 2
        petals += (f'<path d="M{xy(deg, base + 5)} Q{xy(deg - gap * .5, middle)} {xy(deg, r - 5)} Q{xy(deg + gap * .5, middle)} {xy(deg, base + 5)}Z" fill="#fff" stroke="#8d9aa9" stroke-width="1.4"/>'
                   f'<circle cx="{at(deg, middle)[0]:.1f}" cy="{at(deg, middle)[1]:.1f}" r="1.9" fill="#e0559a"/>')
        tips += stone(deg, r + 1, 3.1, 4.4, "#d6246e", 2.1)
        if i < n - 1:
            row += stone(deg + gap / 2, base + 9.5, 1.9, 2.5, "#e0559a" if i % 2 else "#a04fc0", 1.3)
    band = f"M{xy(first - gap * .5, base)} A{base} {base} 0 0 1 {xy(last + gap * .5, base)}"
    pearls = "".join(f'<circle cx="{at(d, base + 4.5)[0]:.1f}" cy="{at(d, base + 4.5)[1]:.1f}" r="1.7" fill="#fff" stroke="{INK}" stroke-width=".7"/>' for d in range(228, 314, 6))
    return (f'<path d="{outline}" fill="#ccd6e0" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>{petals}{row}{tips}'
            f'<path d="{band}" stroke="{INK}" stroke-width="9.5" fill="none" stroke-linecap="round"/><path d="{band}" stroke="#a5382c" stroke-width="6.5" fill="none" stroke-linecap="round"/>'
            f'<path d="{band}" stroke="{GOLD}" stroke-width="2.8" stroke-dasharray="2.6 2" fill="none"/>{pearls}')


def unduk_ngadau(x, y, s=1.0, arms="down", mouth="smile", skin=SKINS[0]):
    """The Unduk Ngadau, from a photo: jewelled crown, orange and white beads, coins and arm bands on a black dress."""
    coins = "".join(f'<circle cx="{cx}" cy="{-65 + abs(cx) * -.05:.1f}" r="5" fill="{SILVER}" {O2}/><circle cx="{cx}" cy="{-65 + abs(cx) * -.05:.1f}" r="1.9" fill="#aab4bf"/>' for cx in range(-36, 40, 12))
    front = "".join(f'<circle cx="0" cy="{cy}" r="4" fill="{SILVER}" {O2}/>' for cy in (-98, -88, -78))
    body = (f'<path d="M-20 0 v-10 M20 0 v-10" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'
            f'<path d="M-39 -66 L-45 -6 Q0 4 45 -6 L39 -66Z" fill="{VELVET}" {O}/>'
            + _lace("M-43 -14 Q0 -5 43 -14", GOLD, 3) + f'<path d="M-42 -23 Q0 -14 42 -23" stroke="{RED}" stroke-width="3.5" fill="none"/>'
            + _lace("M-7 -58 V-10", GOLD, 2.4) + _lace("M7 -58 V-10", GOLD, 2.4) +
            f'<path d="M-36 -128 Q0 -136 36 -128 L41 -64 Q0 -56 -41 -64Z" fill="{VELVET}" {O}/>'
            f'<path d="M-19 -132 Q-12 -110 0 -107 Q12 -110 19 -132Z" fill="{skin}"/>'
            + _lace("M-26 -130 Q-20 -104 -7 -98 V-70", GOLD, 3.4) + _lace("M26 -130 Q20 -104 7 -98 V-70", GOLD, 3.4) + front + coins)
    beads = lambda depth, w, c, r: "".join(f'<circle cx="{w * t:.1f}" cy="{-126 + depth * (1 - t * t):.1f}" r="{r}" fill="{c}" stroke="{INK}" stroke-width=".8"/>' for t in (i / 6 for i in range(-6, 7)))
    necklace = beads(20, 21, "#fff", 2.8) + beads(14, 18, "#f07f2c", 2.4) + beads(9, 15, "#f07f2c", 2.4)
    bands = "".join(_arm_band(d, t, c, w, 8) for d in ARM_POSES[arms] for t, sets in ((0.46, ((INK, 10), ("#eef2f6", 7.5), (RED, 2))), (0.86, ((INK, 8), (GOLD, 5.5)))) for c, w in sets)
    ears = "".join(f'<circle cx="{k * 46}" cy="-153" r="3.4" fill="{RED}" {O2}/><path d="M{k * 46} -149 v9" stroke="{GOLD}" stroke-width="3" stroke-linecap="round"/>' for k in (-1, 1))
    return g(body + necklace + _sleeves(arms, skin, 0.1, GOLD) + bands + _head(skin, "short", "open", "", mouth) + ears + _jewelled_crown(), x, y, s)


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
    "p1": [sky(), sun(), cloud(170, 100), hills(), ground(), longhouse(650, 330, 0.95),
           kinoingan(250, 520, 0.9), suminundu(380, 520, 0.9), huminodun(490, 525, 0.72, arms="wave", mouth="open")],
    "p2": [sky("#f6c56e", "#fde8c2"), sun(640, 100, 54), ground("#c9a865"),
           '<path d="M60 600 Q160 520 120 470" stroke="#9c7a43" stroke-width="5" fill="none"/>', tree(150, 450, 1.1, dry=True),
           '<path d="M480 600 Q520 520 620 480 T790 440" stroke="#8fc6de" stroke-width="12" fill="none" stroke-linecap="round"/>',
           villager(340, 540, 0.85, i=2, arms="out", mouth="sad")],
    "p3": [night_sky(), ground("#5d6b4a"), longhouse(645, 360, 1.0),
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
    "p10": [sky("#ffe08a", "#fff4d6"), ground("#b38a4f"), gong(130, 430, 1.1), jar(704, 530),
            bobohizan(400, 550, 0.95, arms="up", mouth="open"),
            villager(250, 555, 0.78, i=1, arms="out"), villager(545, 555, 0.78, i=0, arms="out")],
    "p11": [sky(), sun(), hills(), ground(), unduk_ngadau(400, 555, 1.05, arms="wave", mouth="open"),
            villager(235, 560, 0.72, i=1, arms="up"), villager(565, 560, 0.72, i=3, arms="up"),
            rice_stalk(100, 570), rice_stalk(710, 570)],
}

KINABALU = {
    "cover": [sky(), cloud(160, 120), cloud(600, 90, 0.8), kinabalu(400, 470, 1.15), hills(),
              widow(250, 520, 1.0, basket=True, arms="wave", mouth="open"), prince(560, 520, 0.95, arms="wave"),
              frame("The Legend of Mount Kinabalu")],
    "p1": [sky(), sun(), kinabalu(420, 410, 0.9), hills(), longhouse(200, 380, 0.85), tree(690, 460, 1.0),
           widow(470, 560, 0.95, basket=True, arms="wave", mouth="open")],
    "p2": [sky("#c5e8f7", "#f4fbff"), cloud(200, 110), cloud(560, 80, 0.8), kinabalu(400, 470, 1.2), ground("#7cc46a", 460),
           villager(200, 570, 0.72, i=0, mouth="calm"), villager(600, 570, 0.72, i=1, mouth="calm"),
           '<path d="M390 168 q-34 -44 0 -64 q34 20 0 64z" fill="#fff" opacity=".8" stroke="#2b2233" stroke-width="2"/>'],
    "p3": [sky(), sun(), kinabalu(620, 384, 0.62), sea(380), ship(320, 440, 1.1),
           '<path d="M560 150 q30 -30 60 0 q-10 20 -30 10" stroke="#2f7d3c" stroke-width="7" fill="none"/>',
           f'<circle cx="640" cy="138" r="12" fill="#fff" stroke="{GOLD}" stroke-width="4"/>', sparkles([(668, 120)])],
    "p4": [sky("#f6c56e", "#fde8c2"), tree(110, 460, 1.2), ground(),
           widow(290, 545, 0.9, mouth="smile"), prince(420, 545, 0.9, mouth="smile"),
           villager(580, 545, 0.85, i=0, arms="hold"), sompoton(580, 470, 0.45)],
    "p5": [sky(), sun(), ground(), gong(110, 420),
           widow(298, 545, 0.95, headwear="crown", mouth="open"), prince(440, 545, 0.95, headwear="siga", mouth="open"),
           villager(590, 555, 0.72, i=1, arms="up"), villager(690, 555, 0.72, i=2, arms="up")],
    "p6": [sky("#ffcf9e", "#fff0dc"), sea(400), ship(570, 420, 0.9), ground("#d9b97a", 470),
           widow(250, 575, 0.9, arms="wave", mouth="sad")],
    "p7": [sky(), kinabalu(400, 600, 1.6), tree(570, 470, 0.85, nunuk=True),
           widow(330, 470, 0.7, basket=True, mouth="calm"), sea(560)],
    "p8": [sky("#9aa7b4", "#d9dee3"), '<rect width="800" height="600" fill="#fff" opacity=".25"/>',
           kinabalu(400, 600, 1.6, mood="#5d6b78"), widow(400, 360, 0.6, mouth="sad"),
           "".join(f'<path d="M{x} {y} l-10 30" stroke="#e3eaf2" stroke-width="4" stroke-linecap="round"/>' for x, y in
                   [(100, 80), (220, 140), (330, 60), (480, 120), (600, 70), (700, 150), (160, 260), (650, 260), (420, 220)])],
    "p9": [sky("#cbbfd8", "#f5ead8"), STONE_FILTER, kinabalu(400, 600, 1.6, mood="#928b99"),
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


def mountain_icon(*front):
    """An icon filled by Mount Kinabalu, cut off neatly by the frame; front is drawn over it."""
    return svg(f'<defs><clipPath id="frame"><rect x="4" y="4" width="192" height="192" rx="34"/></clipPath><linearGradient id="dawn" x1="0" y1="0" x2="0" y2="1">'
               f'<stop offset="0" stop-color="#9fd4f2"/><stop offset="1" stop-color="#f3f9ff"/></linearGradient></defs><g clip-path="url(#frame)"><rect width="200" height="200" fill="url(#dawn)"/>'
               f'<rect y="180" width="200" height="20" fill="#4f8f45"/>', fit(cloud(0, 0), 0.36, 36, 60), fit(cloud(0, 0), 0.32, 164, 46), kinabalu(106, 190, 0.47), *front,
               f'</g><rect x="4" y="4" width="192" height="192" rx="34" fill="none" stroke="{INK}" stroke-width="4"/>', w=200, h=200)


TERMS = {
    "kinoingan": icon(fit(kinoingan(0, 0), 0.62, 100, 192), bg="#ffe9a8"),
    "suminundu": icon(fit(suminundu(0, 0), 0.57, 100, 192), bg="#e7defc"),
    "parai": icon(fit(rice_stalk(0, 0), 0.95, 100, 184), bg="#e3f5d6"),
    "bambazon": icon('<circle cx="100" cy="96" r="62" fill="#fff6c9"/>', fit(rice_stalk(0, 0), 0.8, 100, 180),
                     sparkles([(54, 54), (152, 74), (150, 150)]), bg="#e3f5d6"),
    "kaamatan": icon(fit(gong(0, 0, stand=False), 0.95, 74, 126), fit(rice_stalk(0, 0), 0.62, 138, 186), bg="#ffe9a8"),
    "bobohizan": icon(fit(bobohizan(0, 0, arms="up"), 0.6, 100, 194), bg="#fde0e0"),
    "magavau": icon(fit(rice_stalk(0, 0), 0.52, 52, 186), fit(bobohizan(0, 0, arms="up"), 0.52, 126, 194), bg="#fde0e0"),
    "tapai": icon(fit(jar(0, 0), 0.88, 100, 181), bg="#fde9d6"),
    "sumazau": icon(fit(villager(0, 0, i=1, arms="out", mouth="open"), 0.6, 100, 196), bg="#e7defc"),
    "unduk-ngadau": icon(fit(unduk_ngadau(0, 0), 0.6, 100, 192), bg="#ffe9a8"),
    "wakid": icon(fit(wakid(0, 0), 1.36, 103, 170), bg="#fde9d6"),
    "aki-nabalu": mountain_icon(f'<path d="M88 64 q-16 -22 0 -34 q16 12 0 34z" fill="#fff" {O2}/>'),
    "sompoton": icon(fit(sompoton(0, 0), 0.86, 106, 174), bg="#fde9d6"),
    "sinuangga": icon(fit(widow(0, 0, mouth="smile"), 0.6, 100, 196), bg="#ffe9a8"),
    "siga": icon(fit(_siga(worn=False), 1.42, 100, 422), bg="#fde0e0"),
    "nunuk": icon(fit(tree(0, 0, nunuk=True), 0.57, 100, 156), bg="#e3f5d6"),
    "sogit": icon(fit(_sogit_things(), 0.92, 6, 8), bg="#e7defc"),
    "kinabalu": mountain_icon(),
}


# ================================================================ avatars and hero
AVATARS = [  # background, character
    ("#ffe9a8", lambda: huminodun(0, 0, mouth="open")),
    ("#fde0e0", lambda: kinoingan(0, 0, mouth="open")),
    ("#e7defc", lambda: unduk_ngadau(0, 0)),
    ("#dbeefa", lambda: village_boy(0, 0, skin=SKINS[3])),
    ("#e3f5d6", lambda: widow(0, 0, mouth="open", headwear="")),
    ("#fde9d6", lambda: village_boy(0, 0, skin=SKINS[1], mouth="open")),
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
               village_boy(930, 482, 0.7, skin=SKINS[1], arms="up", mouth="open"),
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
