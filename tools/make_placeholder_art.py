"""Generate the placeholder SVG illustrations in content/images/.

These are simple, consistent placeholder pictures. Replace any file with real
artwork of the same name (SVG or change the JSON to point at a PNG/JPG) later.

Run:  python tools/make_placeholder_art.py
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "content" / "images"

BLACK, GOLD, RED, GREEN, DGREEN, YELLOW = "#1b1b1b", "#d4a017", "#b22222", "#4f8a3c", "#3a6a2b", "#f6d36b"
SKIN = ["#c98e5d", "#a8714a", "#e0aa7c", "#8d5a3b"]


def svg(*parts, w=800, h=600):
    body = "\n".join(parts)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">\n{body}\n</svg>\n'


# ---------------------------------------------------------------- backgrounds
def sky(top="#9fd3f0", bottom="#fff4d6"):
    return (f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
            f'<stop offset="1" stop-color="{bottom}"/></linearGradient></defs><rect width="800" height="600" fill="url(#sky)"/>')


def night_sky():
    stars = "".join(f'<circle cx="{x}" cy="{y}" r="2" fill="#fff"/>' for x, y in
                    [(80, 60), (160, 120), (260, 50), (380, 90), (470, 40), (560, 110), (650, 70), (720, 140), (330, 160)])
    return sky("#1d2550", "#4b3f72") + stars + '<circle cx="640" cy="110" r="38" fill="#f8f1c8"/>'


def sun(x=660, y=110, r=46):
    return f'<circle cx="{x}" cy="{y}" r="{r + 14}" fill="{YELLOW}" opacity=".35"/><circle cx="{x}" cy="{y}" r="{r}" fill="{YELLOW}"/>'


def cloud(x, y, s=1.0):
    return (f'<g transform="translate({x} {y}) scale({s})" fill="#fff" opacity=".9">'
            '<ellipse cx="0" cy="0" rx="50" ry="22"/><ellipse cx="35" cy="-12" rx="34" ry="24"/><ellipse cx="-30" cy="-6" rx="28" ry="18"/></g>')


def ground(color=GREEN, y=430):
    return f'<path d="M0 {y} Q200 {y - 30} 400 {y} T800 {y} V600 H0Z" fill="{color}"/>'


def hills(color="#6aa556"):
    return f'<path d="M0 400 Q120 300 260 380 Q380 290 520 370 Q650 300 800 360 V600 H0Z" fill="{color}"/>'


def kinabalu_mountain(x=400, base=440, scale=1.0, color="#5b6b7a", snow=True):
    pts = [(-300, 0), (-200, -140), (-150, -190), (-110, -170), (-70, -250), (-40, -215), (-10, -280), (20, -230),
           (50, -265), (80, -205), (130, -235), (170, -150), (300, 0)]
    d = "M" + " L".join(f"{x + px * scale:.0f} {base + py * scale:.0f}" for px, py in pts) + "Z"
    out = f'<path d="{d}" fill="{color}"/>'
    if snow:
        cap = [(-80, -232), (-70, -250), (-40, -215), (-10, -280), (20, -230), (50, -265), (80, -205), (60, -200),
               (20, -215), (-10, -255), (-40, -200)]
        out += '<path d="M' + " L".join(f"{x + px * scale:.0f} {base + py * scale:.0f}" for px, py in cap) + 'Z" fill="#dfe6ee"/>'
    return out


def sea(y=420):
    waves = "".join(f'<path d="M{x} {y + 40} q15 -10 30 0" stroke="#fff" stroke-width="3" fill="none" opacity=".7"/>'
                    for x in range(20, 800, 90))
    return f'<rect y="{y}" width="800" height="{600 - y}" fill="#3b86b8"/>' + waves


def paddy(y=440, color="#7cbf4f", golden=False):
    """A paddy field drawn with a repeating pattern of rice tufts (keeps the files small)."""
    c = YELLOW if golden else color
    pid = "paddy-gold" if golden else "paddy-green"
    tuft = (f'<path d="M20 26 q-6 -18 -12 -22 M20 26 q2 -24 4 -28 M20 26 q8 -16 14 -20" stroke="{c}" '
            'stroke-width="3" fill="none" stroke-linecap="round"/>')
    return (f'<defs><pattern id="{pid}" width="40" height="28" patternUnits="userSpaceOnUse">{tuft}</pattern></defs>'
            f'<rect y="{y}" width="800" height="{600 - y}" fill="#8fb36a"/>'
            f'<rect y="{y}" width="800" height="{600 - y}" fill="url(#{pid})"/>')


def house(x, y, s=1.0):
    return (f'<g transform="translate({x} {y}) scale({s})">'
            '<rect x="-70" y="0" width="140" height="70" fill="#a0703c"/>'
            '<path d="M-90 5 L0 -60 L90 5Z" fill="#7a5a2c"/><path d="M-90 5 L0 -60 L90 5" stroke="#5e4320" stroke-width="4" fill="none"/>'
            '<rect x="-15" y="20" width="30" height="50" fill="#5e4320"/>'
            '<rect x="-62" y="70" width="8" height="40" fill="#5e4320"/><rect x="54" y="70" width="8" height="40" fill="#5e4320"/>'
            '<rect x="-4" y="70" width="8" height="40" fill="#5e4320"/></g>')


def tree(x, y, s=1.0, nunuk=False):
    if nunuk:
        roots = "".join(f'<path d="M{dx} -40 q{dx // 6} 30 {dx // 3} 70" stroke="#6b4a2b" stroke-width="5" fill="none"/>'
                        for dx in (-70, -40, 40, 70))
        return (f'<g transform="translate({x} {y}) scale({s})"><rect x="-22" y="-60" width="44" height="90" fill="#6b4a2b"/>{roots}'
                '<ellipse cx="0" cy="-110" rx="130" ry="80" fill="#2f6a2b"/><ellipse cx="-60" cy="-130" rx="70" ry="50" fill="#3a7d33"/>'
                '<ellipse cx="60" cy="-125" rx="70" ry="50" fill="#3a7d33"/></g>')
    return (f'<g transform="translate({x} {y}) scale({s})"><rect x="-8" y="-40" width="16" height="50" fill="#6b4a2b"/>'
            '<circle cx="0" cy="-60" r="40" fill="#3a7d33"/></g>')


def ship(x, y, s=1.0):
    return (f'<g transform="translate({x} {y}) scale({s})">'
            '<path d="M-110 0 H110 L80 40 H-80Z" fill="#7a3b1c"/><rect x="-4" y="-130" width="8" height="130" fill="#5e4320"/>'
            '<path d="M6 -125 Q80 -80 6 -20Z" fill="#f2e6c9"/><path d="M-6 -110 Q-60 -70 -6 -30Z" fill="#e8d6ae"/>'
            f'<path d="M4 -130 l26 8 -26 8z" fill="{RED}"/></g>')


# ---------------------------------------------------------------- people
def person(x, y, s=1.0, skin=SKIN[0], outfit=BLACK, trim=GOLD, hair=BLACK, long_hair=False,
           headwear=None, arms="down", basket=False, eyes="open"):
    """A simple standing figure; (x, y) is where the feet touch the ground."""
    arm_paths = {
        "down": "M-26 -110 q-14 30 -10 60 M26 -110 q14 30 10 60",
        "up": "M-26 -110 q-30 -20 -40 -55 M26 -110 q30 -20 40 -55",
        "out": "M-26 -110 q-40 0 -70 -10 M26 -110 q40 0 70 -10",
        "hug": "M-26 -110 q20 20 40 15 M26 -110 q-20 20 -40 15",
    }[arms]
    hair_shape = (f'<path d="M-24 -170 q0 -32 24 -32 q24 0 24 32 v{55 if long_hair else 6} h-8 v-30 q-16 -14 -32 0 v30 h-8z" fill="{hair}"/>'
                  if hair else "")
    hat = ""
    if headwear == "siga":
        hat = (f'<path d="M-26 -178 q26 -28 52 0z" fill="{RED}"/><path d="M-26 -178 h52" stroke="{GOLD}" stroke-width="4"/>'
               f'<path d="M20 -190 l16 -12 -4 18z" fill="{RED}"/>')
    elif headwear == "crown":
        hat = f'<path d="M-24 -190 l8 -20 8 14 8 -18 8 18 8 -14 8 20z" fill="{GOLD}"/>'
    elif headwear == "topknot":
        hat = f'<circle cx="0" cy="-205" r="10" fill="{hair}"/><rect x="-6" y="-214" width="12" height="6" fill="{GOLD}"/>'
    elif headwear == "priestess":
        hat = f'<path d="M-28 -182 h56 l-8 -16 h-40z" fill="{GOLD}"/><path d="M-22 -198 l-8 -22 M22 -198 l8 -22 M0 -198 v-26" stroke="{RED}" stroke-width="4"/>'
    eye = ('<path d="M-9 -168 q4 3 8 0 M3 -168 q4 3 8 0" stroke="#1b1b1b" stroke-width="2" fill="none"/>' if eyes == "closed"
           else '<circle cx="-7" cy="-168" r="2.5" fill="#1b1b1b"/><circle cx="7" cy="-168" r="2.5" fill="#1b1b1b"/>')
    wakid = (f'<path d="M-46 -150 h30 l-4 90 h-22z" fill="#c9a061" stroke="#8a6a32" stroke-width="3"/>'
             '<path d="M-44 -130 h26 M-42 -105 h22 M-40 -80 h20" stroke="#8a6a32" stroke-width="2"/>' if basket else "")
    return (f'<g transform="translate({x} {y}) scale({s})">{wakid}'
            f'<path d="M-28 -120 h56 l14 120 h-84z" fill="{outfit}"/>'
            f'<path d="M-42 -6 h84" stroke="{trim}" stroke-width="6"/><path d="M-28 -120 l28 30 28 -30" stroke="{trim}" stroke-width="4" fill="none"/>'
            f'<path d="{arm_paths}" stroke="{skin}" stroke-width="10" fill="none" stroke-linecap="round"/>'
            f'<rect x="-6" y="-140" width="12" height="22" fill="{skin}"/>'
            f'{hair_shape}<circle cx="0" cy="-165" r="22" fill="{skin}"/>{hat}{eye}'
            '<path d="M-6 -156 q6 5 12 0" stroke="#1b1b1b" stroke-width="2" fill="none"/></g>')


def huminodun(x, y, s=1.0, **kw):
    return person(x, y, s, skin=SKIN[2], outfit=BLACK, trim=GOLD, long_hair=True, **kw)


def kinoingan(x, y, s=1.0, **kw):
    return person(x, y, s, skin=SKIN[1], outfit=BLACK, trim=RED, **{"headwear": "siga", **kw})


def suminundu(x, y, s=1.0, **kw):
    return person(x, y, s, skin=SKIN[0], outfit="#3b2a4a", trim=GOLD, long_hair=True, **kw)


def widow(x, y, s=1.0, **kw):
    return person(x, y, s, skin=SKIN[0], outfit=BLACK, trim=GOLD, long_hair=True, **kw)


def prince(x, y, s=1.0, **kw):
    return person(x, y, s, skin=SKIN[2], outfit="#2f5f9f", trim=GOLD, **{"headwear": "topknot", **kw})


def villager(x, y, s=1.0, i=0, **kw):
    return person(x, y, s, skin=SKIN[i % 4], outfit=[BLACK, "#5a3b22", "#3b2a4a", BLACK][i % 4],
                  trim=[GOLD, RED, GOLD, RED][i % 4], long_hair=i % 2 == 1, **kw)


# ---------------------------------------------------------------- objects
def gong(x, y, s=1.0):
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M-40 -90 h80" stroke="#5e4320" stroke-width="6"/>'
            '<path d="M-30 -90 v20 M30 -90 v20" stroke="#5e4320" stroke-width="3"/>'
            f'<circle cx="0" cy="-30" r="42" fill="{GOLD}" stroke="#9c7608" stroke-width="5"/><circle cx="0" cy="-30" r="12" fill="#e9c24a"/></g>')


def jar(x, y, s=1.0):
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M-30 -110 h60 q36 30 30 80 q-6 30 -60 30 q-54 0 -60 -30 q-6 -50 30 -80z" fill="#6b3b22"/>'
            f'<rect x="-26" y="-122" width="52" height="14" fill="#4a2814"/><path d="M-50 -60 h100" stroke="{GOLD}" stroke-width="4"/>'
            '<path d="M20 -122 q30 -40 60 -60" stroke="#c9a061" stroke-width="5" fill="none"/></g>')


def sompoton(x, y, s=1.0):
    pipes = "".join(f'<rect x="{-24 + i * 9}" y="-150" width="8" height="{90 + (i % 3) * 18}" fill="#c9b36a" stroke="#8a7a3a"/>' for i in range(6))
    return (f'<g transform="translate({x} {y}) scale({s})">{pipes}'
            '<ellipse cx="0" cy="-30" rx="38" ry="34" fill="#a0703c"/><path d="M0 4 q10 30 0 50" stroke="#a0703c" stroke-width="12" fill="none"/></g>')


def rice_stalk(x, y, s=1.0):
    grains = "".join(f'<ellipse cx="{10 + (i % 2) * 8}" cy="{-150 + i * 10}" rx="5" ry="8" fill="{GOLD}"/>' for i in range(9))
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M0 0 q0 -100 14 -160" stroke="{DGREEN}" stroke-width="5" fill="none"/>'
            f'<path d="M0 -40 q-40 -20 -50 -60 M0 -70 q36 -20 44 -60" stroke="{GREEN}" stroke-width="6" fill="none"/>{grains}</g>')


def sparkles(points):
    return "".join(f'<path d="M{x} {y - 12} L{x + 4} {y - 4} L{x + 12} {y} L{x + 4} {y + 4} L{x} {y + 12} L{x - 4} {y + 4} L{x - 12} {y} L{x - 4} {y - 4}Z" fill="{YELLOW}"/>'
                   for x, y in points)


def frame(title):
    """A thin siga-patterned border used on covers."""
    return (f'<rect x="10" y="10" width="780" height="580" fill="none" stroke="{GOLD}" stroke-width="8"/>'
            f'<rect x="22" y="22" width="756" height="556" fill="none" stroke="{RED}" stroke-width="3" stroke-dasharray="12 8"/>'
            f'<rect x="120" y="470" width="560" height="80" rx="16" fill="{BLACK}" opacity=".85"/>'
            f'<text x="400" y="522" text-anchor="middle" font-family="Georgia, serif" font-size="38" fill="{GOLD}">{title}</text>')


# ---------------------------------------------------------------- scenes
HUMINODUN = {
    "cover": [sky(), sun(), hills(), paddy(420, golden=True), huminodun(400, 470, 1.4), frame("The Legend of Huminodun")],
    "p1": [sky(), sun(), cloud(160, 100), hills(), ground(), house(620, 330, .9), kinoingan(260, 520), suminundu(370, 520),
           huminodun(470, 520, .8)],
    "p2": [sky("#f2c27a", "#fbe6c0"), sun(640, 100, 60), ground("#b89a5a"), tree(150, 430, 1.1),
           '<path d="M500 600 Q520 520 600 470 T780 430" stroke="#7fb6d8" stroke-width="10" fill="none"/>',
           villager(330, 520, i=1, arms="out")],
    "p3": [night_sky(), ground("#6b5a3a"), house(560, 360, 1.0), villager(250, 540, i=0), villager(340, 545, .7, i=3),
           kinoingan(650, 540, .9)],
    "p4": [sky("#f7c58c", "#fde8cc"), hills("#8bb26a"), ground(), kinoingan(300, 530), huminodun(400, 530, .85, arms="hug"),
           suminundu(500, 530)],
    "p5": [sky("#f3a86b", "#fde0b8"), sun(400, 330, 70), ground("#7c9b55", 440), huminodun(330, 530, .85),
           kinoingan(470, 530)],
    "p6": [night_sky(), ground("#4d6b3a"), kinoingan(560, 540, 1.0), '<ellipse cx="300" cy="500" rx="140" ry="30" fill="#3d5a2c"/>',
           sparkles([(240, 470), (320, 450), (380, 480)])],
    "p7": [sky(), sun(), paddy(400), rice_stalk(200, 520, 1.2), rice_stalk(320, 540, 1.4), rice_stalk(460, 520, 1.2),
           tree(680, 420, 1.1), sparkles([(260, 330), (420, 300)])],
    "p8": [sky("#cfe9f6", "#fff8e6"), paddy(380, golden=True), rice_stalk(400, 560, 1.8),
           '<circle cx="400" cy="260" r="80" fill="#fff6c9" opacity=".7"/>', huminodun(400, 330, .6),
           sparkles([(300, 220), (500, 240), (400, 160)])],
    "p9": [sky(), sun(), paddy(420, golden=True), villager(200, 540, i=0, basket=True), villager(330, 545, i=1, arms="up"),
           villager(470, 540, i=2, basket=True), villager(600, 545, i=3, arms="up")],
    "p10": [sky("#f7d79b", "#fff1d6"), ground("#8a6a3a"), gong(140, 430, 1.1), jar(660, 520),
            person(400, 540, skin=SKIN[3], outfit=BLACK, trim=GOLD, headwear="priestess", long_hair=True, arms="up"),
            villager(250, 545, .85, i=1, arms="out"), villager(540, 545, .85, i=2, arms="out")],
    "p11": [sky(), sun(), hills(), ground(), huminodun(400, 540, 1.1, headwear="crown"), villager(250, 545, .8, i=1),
            villager(550, 545, .8, i=3), rice_stalk(110, 560), rice_stalk(700, 560)],
}

KINABALU = {
    "cover": [sky(), cloud(150, 120), kinabalu_mountain(400, 470), hills(), widow(560, 520, 1.1, basket=True),
              frame("The Legend of Mount Kinabalu")],
    "p1": [sky(), sun(), kinabalu_mountain(420, 420, .9), hills(), house(220, 380, .9), tree(680, 450, 1.0),
           widow(480, 540, basket=True)],
    "p2": [sky("#bfe1f3", "#fff4d6"), cloud(200, 110), cloud(560, 80, .8), kinabalu_mountain(400, 470, 1.2),
           villager(200, 560, .8, i=0), villager(600, 560, .8, i=1),
           '<path d="M400 160 q-30 -40 0 -60 q30 20 0 60z" fill="#fff" opacity=".6"/>'],
    "p3": [sky(), sun(), kinabalu_mountain(600, 360, .6), sea(380), ship(330, 430, 1.1),
           '<path d="M560 150 q30 -30 60 0 q-10 20 -30 10" stroke="#3a6a2b" stroke-width="6" fill="none"/>',
           '<circle cx="640" cy="140" r="10" fill="#fff" stroke="' + GOLD + '" stroke-width="3"/>'],
    "p4": [sky("#f2c27a", "#fbe6c0"), tree(120, 450, 1.2), ground(), widow(300, 530), prince(420, 530),
           person(580, 530, skin=SKIN[1], outfit="#5a3b22", trim=RED, headwear="siga"), sompoton(640, 470, .7)],
    "p5": [sky(), sun(), ground(), gong(120, 420), widow(340, 530, headwear="crown"), prince(450, 530, headwear="siga"),
           villager(600, 540, .8, i=2, arms="up"), villager(690, 545, .8, i=3, arms="up")],
    "p6": [sky("#f7c58c", "#fde8cc"), sea(400), ship(560, 420, .9), ground("#c9a76a", 470), widow(250, 560, arms="out")],
    "p7": [sky(), kinabalu_mountain(400, 600, 1.6, snow=False, color="#6f7f8c"), tree(560, 470, .9, nunuk=True),
           widow(330, 470, .8, basket=True), sea(560)],
    "p8": [sky("#9aa7b4", "#d9dee3"), '<rect width="800" height="600" fill="#fff" opacity=".25"/>',
           kinabalu_mountain(400, 600, 1.6, snow=False, color="#5e6a74"), widow(400, 360, .7),
           "".join(f'<path d="M{x} {y} l-10 30" stroke="#cfd8e3" stroke-width="3"/>' for x, y in
                   [(100, 80), (220, 140), (330, 60), (480, 120), (600, 70), (700, 150), (160, 260), (650, 260)])],
    "p9": [sky("#cbbfd8", "#f5ead8"), kinabalu_mountain(400, 600, 1.6, snow=False, color="#6f7680"),
           person(400, 380, .8, skin="#8f9499", outfit="#7a8087", trim="#a0a6ad", long_hair=True, hair="#6a6f75"),
           sea(560), sparkles([(330, 180), (470, 200)])],
    "p10": [sky(), sun(620, 90, 40), cloud(200, 120), kinabalu_mountain(400, 480, 1.3), hills("#5f9a4c"),
            villager(250, 560, .7, i=0, basket=True), villager(330, 565, .7, i=1), villager(520, 565, .7, i=2)],
}


# ---------------------------------------------------------------- term icons
def icon(*parts, bg="#fff4d6"):
    return svg(f'<rect width="200" height="200" rx="28" fill="{bg}"/>', *parts, w=200, h=200)


def scaled(part, s=0.5, dx=100, dy=190):
    return f'<g transform="translate({dx} {dy}) scale({s})">{part}</g>'


TERMS = {
    "kinoingan": icon(scaled(kinoingan(0, 0), .75)),
    "suminundu": icon(scaled(suminundu(0, 0), .75)),
    "parai": icon(scaled(rice_stalk(0, 0), .95)),
    "bambazon": icon(scaled(rice_stalk(0, 0), .9), '<circle cx="110" cy="60" r="40" fill="#fff6c9" opacity=".8"/>',
                     sparkles([(70, 50), (150, 80)]), bg="#e6f1d9"),
    "kaamatan": icon(scaled(gong(0, 0), .9, 70, 150), scaled(rice_stalk(0, 0), .7, 150, 190)),
    "bobohizan": icon(scaled(person(0, 0, skin=SKIN[3], headwear="priestess", long_hair=True, arms="up"), .7)),
    "magavau": icon(scaled(rice_stalk(0, 0), .7, 70, 190), scaled(person(0, 0, skin=SKIN[3], headwear="priestess", arms="up"), .55, 140, 190)),
    "tapai": icon(scaled(jar(0, 0), .9, 90, 180)),
    "sumazau": icon(scaled(villager(0, 0, i=1, arms="out"), .75)),
    "unduk-ngadau": icon(scaled(huminodun(0, 0, headwear="crown"), .75)),
    "wakid": icon('<path d="M70 40 h60 l-8 130 h-44z" fill="#c9a061" stroke="#8a6a32" stroke-width="4"/>'
                  '<path d="M72 70 h56 M74 100 h52 M76 130 h48" stroke="#8a6a32" stroke-width="3"/>'),
    "aki-nabalu": icon(scaled(kinabalu_mountain(0, 0), .3, 100, 160), '<path d="M100 70 q-14 -20 0 -30 q14 10 0 30z" fill="#fff"/>', bg="#dbeaf3"),
    "sompoton": icon(scaled(sompoton(0, 0), .9, 100, 160)),
    "sinuangga": icon('<path d="M60 40 h80 l20 140 h-120z" fill="#1b1b1b"/><path d="M60 40 l40 40 40 -40" stroke="#d4a017" stroke-width="6" fill="none"/>'
                      '<path d="M45 150 h110" stroke="#d4a017" stroke-width="8"/><circle cx="80" cy="120" r="6" fill="#d4a017"/>'
                      '<circle cx="100" cy="120" r="6" fill="#d4a017"/><circle cx="120" cy="120" r="6" fill="#d4a017"/>'),
    "siga": icon('<rect x="40" y="40" width="120" height="120" fill="#b22222" transform="rotate(45 100 100)"/>'
                 '<rect x="70" y="70" width="60" height="60" fill="#1b1b1b" transform="rotate(45 100 100)"/>'
                 '<rect x="88" y="88" width="24" height="24" fill="#d4a017" transform="rotate(45 100 100)"/>'),
    "nunuk": icon(scaled(tree(0, 0, nunuk=True), .6, 100, 175), bg="#e6f1d9"),
    "sogit": icon('<ellipse cx="100" cy="150" rx="60" ry="14" fill="#c9a061"/>', scaled(jar(0, 0), .45, 70, 150),
                  '<circle cx="130" cy="130" r="14" fill="#f6d36b"/>', sparkles([(100, 60)])),
    "kinabalu": icon(scaled(kinabalu_mountain(0, 0), .32, 100, 170), bg="#dbeaf3"),
}


def main():
    for folder, scenes in (("huminodun", HUMINODUN), ("kinabalu", KINABALU)):
        (OUT / folder).mkdir(parents=True, exist_ok=True)
        for name, parts in scenes.items():
            (OUT / folder / f"{name}.svg").write_text(svg(*parts), encoding="utf-8")
    (OUT / "terms").mkdir(parents=True, exist_ok=True)
    for slug, content in TERMS.items():
        (OUT / "terms" / f"{slug}.svg").write_text(content, encoding="utf-8")
    print(f"Wrote {len(HUMINODUN) + len(KINABALU)} scenes and {len(TERMS)} term icons to {OUT}")


if __name__ == "__main__":
    main()
