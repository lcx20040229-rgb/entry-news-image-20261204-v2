#!/usr/bin/env python3
"""news-image-20261204 v2 — full-day front page for Friday 4 December 2026.

Draws a 1024x1024 newspaper front page with PIL only. Deterministic:
no network, no clock, no randomness, fixed fonts, fixed PNG settings.
Layout: giant date masthead, LEAD (Kyiv day of mourning), 9 MAIN cards
each with its own drawn scene, 16 one-line BRIEFS, a schematic world map
with 15 region chips, a UTC timeline, a DATE CHECK box listing the
stories we checked and threw out, and a credibility legend + sources.
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (248, 244, 233)
INK = (22, 22, 22)
MUTED = (90, 86, 76)
RED = (179, 32, 44)
BLUE = (31, 78, 121)
GOLD = (198, 148, 38)
RULE = (180, 172, 152)
CARD = (255, 252, 245)
TAG_BG = (22, 22, 22)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_one_line(draw, text, fnt, max_w, suffix="..."):
    """Shorten text with an ellipsis until it fits max_w on one line."""
    if draw.textlength(text, font=fnt) <= max_w:
        return text
    while text and draw.textlength(text + suffix, font=fnt) > max_w:
        text = text[:-1]
    return text + suffix


def tag(draw, x, y, label, bg=TAG_BG, fg=(255, 255, 255), fnt=None):
    """Small filled credibility/section tag; returns width used."""
    fnt = fnt or font(SANS_B, 10)
    w = int(draw.textlength(label, font=fnt)) + 12
    h = 16
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=bg)
    draw.text((x + 6, y + 3), label, font=fnt, fill=fg)
    return w


def scene_base(draw, x, y, w, h, sky, ground=None):
    draw.rectangle([x, y, x + w, y + h], fill=sky, outline=INK, width=2)
    if ground:
        draw.rectangle([x, y + h - 18, x + w, y + h], fill=ground)


# --- individual drawn scenes (flat hand-drawn style) -----------------------

def sc_kyiv(draw, x, y, w, h):
    scene_base(draw, x, y, w, h, (38, 48, 74), (24, 24, 28))
    # ruined skyline
    for bx, bw, bh in [(0, 34, 70), (40, 26, 96), (72, 40, 58), (118, 30, 88),
                       (154, 36, 64), (196, 28, 80), (230, 40, 56)]:
        draw.rectangle([x + bx, y + h - 18 - bh, x + bx + bw, y + h - 18],
                       fill=(16, 16, 20))
    # half-mast flag: pole + blue/yellow flag lowered to mid-pole
    draw.rectangle([x + w - 52, y + 12, x + w - 48, y + h - 18], fill=(200, 200, 200))
    draw.rectangle([x + w - 48, y + 46, x + w - 14, y + 60], fill=(0, 91, 187))
    draw.rectangle([x + w - 48, y + 60, x + w - 14, y + 74], fill=(255, 213, 0))
    # three candles with flames
    for cx in (18, 40, 62):
        draw.rectangle([x + cx, y + h - 52, x + cx + 8, y + h - 18], fill=(240, 230, 200))
        draw.ellipse([x + cx + 1, y + h - 62, x + cx + 7, y + h - 52], fill=(255, 170, 30))
    # grey smoke wisps
    draw.ellipse([x + 120, y + 16, x + 150, y + 40], fill=(120, 122, 130))
    draw.ellipse([x + 150, y + 8, x + 172, y + 28], fill=(140, 142, 150))


def sc_jobs(draw, x, y, w, h):
    scene_base(draw, x, y, w, h, (214, 230, 238), (31, 78, 121))
    bars = [(8, 34), (26, 52), (44, 40)]
    for i, (bx, bh) in enumerate(bars):
        draw.rectangle([x + bx, y + h - 18 - bh, x + bx + 14, y + h - 18],
                       fill=RED if i == 2 else BLUE)
    draw.line([x + 4, y + 12, x + w - 6, y + 22], fill=RED, width=3)
    draw.polygon([(x + w - 6, y + 22), (x + w - 14, y + 18), (x + w - 14, y + 26)],
                 fill=RED)


def sc_hormuz(draw, x, y, w, h):
    scene_base(draw, x, y, w, h, (170, 205, 222), (18, 68, 110))
    # tanker hull
    draw.polygon([(x + 6, y + 34), (x + w - 8, y + 34), (x + w - 16, y + 46),
                  (x + 12, y + 46)], fill=(120, 30, 30))
    draw.rectangle([x + 22, y + 22, x + 34, y + 34], fill=(200, 200, 200))
    # spiky mine + blast star
    cx, cy = x + w - 18, y + 16
    for ang in range(0, 360, 45):
        import math
        dx = int(10 * math.cos(math.radians(ang)))
        dy = int(10 * math.sin(math.radians(ang)))
        draw.line([cx, cy, cx + dx, cy + dy], fill=INK, width=2)
    draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=INK)
    draw.ellipse([x + 8, y + 8, x + 20, y + 20], fill=(255, 200, 40))
    draw.ellipse([x + 12, y + 12, x + 24, y + 24], fill=(255, 120, 20))


def sc_kim(draw, x, y, w, h):
    scene_base(draw, x, y, w, h, (232, 222, 190), (90, 90, 90))
    draw.ellipse([x + w - 22, y + 6, x + w - 6, y + 22], fill=(240, 180, 60))
    # train
    draw.rectangle([x + 6, y + 22, x + w - 6, y + 40], fill=(20, 90, 50))
    for wx in (12, 26, 40):
        draw.rectangle([x + wx, y + 26, x + wx + 10, y + 34], fill=(220, 235, 245))
    draw.line([x, y + h - 12, x + w, y + h - 12], fill=INK, width=3)
    draw.line([x, y + h - 6, x + w, y + h - 6], fill=INK, width=2)


def sc_venezuela(draw, x, y, w, h):
    scene_base(draw, x, y, w, h, (190, 220, 240), (60, 110, 60))
    # plane
    draw.polygon([(x + 8, y + 18), (x + w - 8, y + 12), (x + w - 8, y + 20),
                  (x + 8, y + 26)], fill=(240, 240, 240), outline=INK)
    draw.polygon([(x + 26, y + 12), (x + 34, y + 4), (x + 40, y + 12)], fill=RED)
    # flag: yellow/blue/red stripes
    draw.rectangle([x + 8, y + 34, x + 30, y + 40], fill=(255, 213, 0))
    draw.rectangle([x + 8, y + 40, x + 30, y + 46], fill=(0, 91, 187))
    draw.rectangle([x + 8, y + 46, x + 30, y + 52], fill=(200, 30, 40))
    # crowd dots
    for cx in (44, 52, 60):
        draw.ellipse([x + cx, y + h - 26, x + cx + 6, y + h - 20], fill=(40, 40, 40))


def sc_epstein(draw, x, y, w, h):
    scene_base(draw, x, y, w, h, (226, 224, 214), (31, 78, 121))
    # capitol dome
    draw.pieslice([x + 16, y + 6, x + 48, y + 30], 180, 360, fill=(240, 240, 235))
    draw.rectangle([x + 14, y + 28, x + 50, y + 46], fill=(240, 240, 235))
    for cx in (18, 28, 38):
        draw.rectangle([x + cx, y + 32, x + cx + 4, y + 44], fill=INK)
    # document
    draw.rectangle([x + w - 22, y + 30, x + w - 6, y + 46], fill=(255, 255, 255),
                   outline=INK)
    for ly in (34, 38, 42):
        draw.line([x + w - 19, y + ly, x + w - 9, y + ly], fill=INK, width=1)


def sc_italy(draw, x, y, w, h):
    scene_base(draw, x, y, w, h, (238, 228, 208), (120, 120, 120))
    # rail tracks
    draw.line([x + 4, y + h - 14, x + w - 4, y + h - 22], fill=INK, width=3)
    draw.line([x + 4, y + h - 8, x + w - 4, y + h - 16], fill=INK, width=3)
    # picket sign
    draw.rectangle([x + 8, y + 8, x + 34, y + 24], fill=(255, 255, 255), outline=INK,
                   width=2)
    draw.line([x + 20, y + 24, x + 20, y + 44], fill=INK, width=3)
    draw.text((x + 12, y + 12), "24h", font=font(SANS_B, 10), fill=RED)


def sc_sydney(draw, x, y, w, h):
    scene_base(draw, x, y, w, h, (250, 220, 170), (200, 120, 60))
    draw.ellipse([x + 8, y + 6, x + 34, y + 32], fill=(255, 140, 20))
    for ang in range(0, 360, 45):
        import math
        dx = int(16 * math.cos(math.radians(ang)))
        dy = int(16 * math.sin(math.radians(ang)))
        draw.line([x + 21 + int(13 * math.cos(math.radians(ang))),
                   y + 19 + int(13 * math.sin(math.radians(ang))),
                   x + 21 + dx, y + 19 + dy], fill=(255, 140, 20), width=3)
    # thermometer
    draw.rectangle([x + w - 16, y + 8, x + w - 10, y + 40], fill=(255, 255, 255),
                   outline=INK)
    draw.rectangle([x + w - 15, y + 28, x + w - 11, y + 39], fill=RED)
    draw.ellipse([x + w - 19, y + 38, x + w - 7, y + 50], fill=RED)
    draw.text((x + 6, y + h - 30), "40C", font=font(SANS_B, 16), fill=RED)


def sc_trump(draw, x, y, w, h):
    scene_base(draw, x, y, w, h, (222, 228, 232), (31, 78, 121))
    # paper + pen
    draw.rectangle([x + 8, y + 10, x + 34, y + 44], fill=(255, 255, 255), outline=INK)
    for ly in (16, 22, 28, 34):
        draw.line([x + 12, y + ly, x + 30, y + ly], fill=INK, width=1)
    draw.line([x + 40, y + 40, x + 56, y + 14], fill=(20, 60, 140), width=4)
    # pipeline
    draw.rectangle([x + 40, y + 44, x + w - 6, y + 50], fill=(90, 90, 90))


def sc_nvidia(draw, x, y, w, h):
    scene_base(draw, x, y, w, h, (210, 225, 215), (31, 78, 121))
    # chip
    draw.rectangle([x + 16, y + 12, x + 48, y + 44], fill=(20, 60, 40))
    draw.rectangle([x + 24, y + 20, x + 40, y + 36], fill=(120, 200, 90))
    for px in (20, 28, 36, 44):
        draw.line([x + px, y + 8, x + px, y + 12], fill=INK, width=2)
        draw.line([x + px, y + 44, x + px, y + 48], fill=INK, width=2)
    draw.text((x + 4, y + h - 16), "CHIP", font=font(SANS_B, 9), fill=INK)


def sc_globe(draw, x, y, w, h):
    draw.ellipse([x, y, x + w, y + h], fill=(120, 180, 220), outline=INK, width=2)
    draw.ellipse([x + 10, y + 12, x + 26, y + 26], fill=(60, 140, 70))
    draw.ellipse([x + 30, y + 30, x + 52, y + 48], fill=(60, 140, 70))
    draw.ellipse([x + 8, y + 38, x + 20, y + 50], fill=(60, 140, 70))


def sc_clock(draw, x, y, w, h):
    draw.ellipse([x, y, x + w, y + h], fill=(255, 255, 255), outline=INK, width=2)
    draw.line([x + w // 2, y + h // 2, x + w // 2, y + 8], fill=INK, width=2)
    draw.line([x + w // 2, y + h // 2, x + w - 10, y + h // 2 + 6], fill=INK, width=2)


def sc_thermo(draw, x, y, w, h):
    draw.rectangle([x + w // 2 - 4, y + 4, x + w // 2 + 4, y + h - 12],
                   fill=(255, 255, 255), outline=INK)
    draw.rectangle([x + w // 2 - 3, y + h - 22, x + w // 2 + 3, y + h - 13], fill=RED)
    draw.ellipse([x + w // 2 - 8, y + h - 14, x + w // 2 + 8, y + h], fill=RED)


def sc_satellite(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(16, 20, 40))
    draw.rectangle([x + w // 2 - 5, y + h // 2 - 5, x + w // 2 + 5, y + h // 2 + 5],
                   fill=(200, 200, 210))
    draw.rectangle([x + 4, y + h // 2 - 8, x + w // 2 - 6, y + h // 2 + 8],
                   fill=(40, 90, 160))
    draw.rectangle([x + w // 2 + 6, y + h // 2 - 8, x + w - 4, y + h // 2 + 8],
                   fill=(40, 90, 160))
    for sx, sy in [(8, 8), (w - 8, 10), (12, h - 8)]:
        draw.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1],
                     fill=(255, 255, 255))


def sc_mini(draw, kind, x, y, s):
    """20px story-linked mini scene used on four BRIEFS rows."""
    if kind == "helmet":  # Gaza: peacekeeper helmet
        draw.rectangle([x, y, x + s, y + s], fill=(200, 220, 200), outline=INK, width=1)
        draw.pieslice([x + 3, y + 4, x + s - 3, y + s - 4], 180, 360,
                      fill=(240, 240, 235))
        draw.rectangle([x + 2, y + s - 7, x + s - 2, y + s - 4], fill=(240, 240, 235))
    elif kind == "sun":  # El Niño: sun
        draw.rectangle([x, y, x + s, y + s], fill=(250, 220, 170), outline=INK, width=1)
        draw.ellipse([x + 6, y + 6, x + s - 6, y + s - 6], fill=(255, 140, 20))
    elif kind == "coin":  # Bitcoin: gold coin
        draw.rectangle([x, y, x + s, y + s], fill=(240, 230, 200), outline=INK, width=1)
        draw.ellipse([x + 3, y + 3, x + s - 3, y + s - 3], fill=(240, 180, 60),
                     outline=INK)
        draw.text((x + 7, y + 4), "B", font=font(SANS_B, 11), fill=INK)
    elif kind == "stars":  # Gaia: star field
        draw.rectangle([x, y, x + s, y + s], fill=(16, 20, 40), outline=INK, width=1)
        for sx, sy in [(5, 5), (13, 9), (8, 14), (15, 15)]:
            draw.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1],
                         fill=(255, 255, 255))


# --- content ----------------------------------------------------------------

LEAD = {
    "kicker": "LEAD  ·  UKRAINE",
    "headline": "Kyiv falls silent for its dead",
    "body": ("Friday 4 December is a day of mourning in Kyiv. Russian strikes on "
             "2–3 December killed 13 people in the capital and 33 or more across "
             "Ukraine — a shopping mall and the National Opera among the targets."),
    "source": "Ukrainska Pravda · Mayor Klitschko",
    "cred": "CONFIRMED",
}

MAIN = [
    ("US JOBS DUE TODAY", "America waits on the jobs report",
     "November payrolls seen near +90,000; jobless 4.1%. ADP: +76,000 private jobs.",
     "Reuters · AP", "REPORTED", sc_jobs),
    ("HORMUZ", "More tankers 'hit mines' in Hormuz",
     "Guards: three tankers hit mines since Thu night; no ship named. Brent $95.",
     "Reuters · JPost", "CLAIM", sc_hormuz),
    ("KIM RETURNS", "Kim home after first state visit to China",
     "Private train back at dawn Friday; ties raised to a 'new higher stage'.",
     "KCNA · Reuters", "OFFICIAL", sc_kim),
    ("VENEZUELA", "Exiled leader returns home",
     "González lands in Caracas after two years away, greeted by Machado and crowds.",
     "AP · Al Jazeera", "CONFIRMED", sc_venezuela),
    ("EPSTEIN FILES", "Epstein bill II lands on Trump's desk",
     "Senate unanimous, House 419–4; survivors could sue the DOJ over withheld files.",
     "NHK · AP", "CONFIRMED", sc_epstein),
    ("ITALY", "Italy stops for a general strike",
     "24-hour walkout; rail halted 21:00 Thu–21:00 Fri; 70,000 air travellers hit.",
     "ENAC · Terminair", "CONFIRMED", sc_italy),
    ("SYDNEY HEAT", "Sydney hits 40°C; November tops 2°C",
     "Fire bans; libraries open as cooling hubs. Copernicus: Nov +2.05°C, a first.",
     "AFP · Copernicus", "CONFIRMED", sc_sydney),
    ("TRUMP SIGNS", "Trump signs permitting overhaul",
     "Bipartisan bill signed on Thursday; Keystone XL promoted at the ceremony.",
     "PBS · Medium", "REPORTED", sc_trump),
    ("NVIDIA", "Nvidia chief grilled in the Senate",
     "Huang admits chips were smuggled to China; rebuked by both parties.",
     "Japan Times", "CONFIRMED", sc_nvidia),
]

BRIEFS = [
    ("GAZA", "500 troops could deploy to Gaza in 60 days", "Al Jazeera", "REPORTED"),
    ("SAUDI CAMP", "Houthis claim strike on Saudi camp; 4 officers dead", "Gulf News", "CLAIM"),
    ("RUSSIA", "Moscow calls leaked call authentic; Paris denies it", "Lavrov", "REPORTED"),
    ("GERMANY", "Berlin summons Russian envoy, pledges IRIS-T missiles", "Euronews", "CONFIRMED"),
    ("SERBIA", "Vučić party to boycott 27 Dec vote; student leads", "Euronews", "CONFIRMED"),
    ("EUROPE", "EU cuts asylum relocations to 30,000 for 2027", "Euronews", "CONFIRMED"),
    ("CLIMATE", "Strongest El Niño since 1950 to run into 2027", "WMO", "OFFICIAL"),
    ("NEPAL", "3,915 declared dead from August floods, 213 Indians", "NDRRMA", "OFFICIAL"),
    ("INDONESIA", "Prabowo: rare earth finds worth $200bn+", "Bali forum", "REPORTED"),
    ("SUDAN", "UAE quits Quad on Sudan; humanitarian role only", "UAE", "CONFIRMED"),
    ("BRITAIN", "Prince Harry loses state-funded security battle", "UK media", "REPORTED"),
    ("NOBEL", "Trump: Nobel chair ouster 'politically controlled'", "Japan Times", "REPORTED"),
    ("AVIATION", "Bombardier jet sets fastest speed since Concorde", "Japan Times", "REPORTED"),
    ("CANADA", "Carney unveils climate plan, admits targets missed", "Japan Times", "CONFIRMED"),
    ("MARKETS", "Bitcoin in sharpest daily sell-off in four years", "IQMIA", "REPORTED"),
    ("SPACE", "Gaia finds thousands of exoplanets, 23 black holes", "IQMIA", "REPORTED"),
]

REGIONS = ["Ukraine", "United States", "Gulf", "East Asia", "Venezuela",
           "Italy", "Australia", "Middle East", "Europe", "South Asia",
           "Southeast Asia", "Africa", "United Kingdom", "Canada"]

TIMELINE = [
    ("02:33 UTC", "Kim's train crosses home"),
    ("05:43 UTC", "Epstein bill II to Trump"),
    ("06:32 UTC", "González back in Caracas"),
    ("09:20 UTC", "IRGC: 3 tankers hit mines"),
    ("13:30 UTC", "US jobs report due"),
]

DATE_CHECK = [
    ("Oct payrolls +165,000", "October's number — kept only as comparison"),
    ("Kim–Xi summit, 1 Dec", "Summit was Tue; only the return counts"),
    ("Epstein Act I, Nov 2025", "Last year's law; only Act II counts"),
    ("Maduro seized, 2025", "A year old — context only"),
]

SOURCES = ("Sources: Reuters · AP · AFP · Ukrainska Pravda · KCNA · NHK · Al Jazeera · "
           "Euronews · Copernicus · WMO · Japan Times · PBS · ENAC · NDRRMA")


def draw_page():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ---------------------------------------------------------
    d.rectangle([0, 0, W, 10], fill=INK)
    d.text((24, 20), "T H E   W O R L D   I N   O N E   D A Y",
           font=font(SANS_B, 13), fill=RED)
    d.text((W - 24 - d.textlength("No. 2 — FULL-DAY EDITION", font=font(SANS_B, 11)),
            22), "No. 2 — FULL-DAY EDITION", font=font(SANS_B, 11), fill=MUTED)
    d.text((24, 40), "Friday 4 December 2026", font=font(SERIF_B, 44), fill=INK)
    d.text((24, 92), "26 stories · every one dated Friday 4 December 2026 · six continents",
           font=font(SANS_B, 14), fill=BLUE)
    d.line([24, 112, W - 24, 112], fill=INK, width=3)

    # ---- LEAD -------------------------------------------------------------
    y0 = 122
    d.rectangle([24, y0, W - 24, y0 + 168], fill=CARD, outline=INK, width=2)
    sc_kyiv(d, 36, y0 + 12, 300, 144)
    tx = 352
    d.text((tx, y0 + 10), LEAD["kicker"], font=font(SANS_B, 12), fill=RED)
    tag(d, tx + 250, y0 + 10, LEAD["cred"], bg=BLUE)
    d.text((tx, y0 + 32), LEAD["headline"], font=font(SERIF_B, 26), fill=INK)
    body_lines = wrap(d, LEAD["body"], font(SANS, 14), W - 24 - tx - 16)
    by = y0 + 68
    for line in body_lines:
        d.text((tx, by), line, font=font(SANS, 14), fill=INK)
        by += 19
    d.text((tx, y0 + 146), LEAD["source"], font=font(SANS, 11), fill=MUTED)

    # ---- MAIN grid 3x3 ----------------------------------------------------
    gy, cell_w, cell_h, gap = 300, 322, 96, 8
    for i, (kicker, head, body, src, cred, scene) in enumerate(MAIN):
        r, c = divmod(i, 3)
        x = 24 + c * (cell_w + gap)
        y = gy + r * (cell_h + gap)
        d.rectangle([x, y, x + cell_w, y + cell_h], fill=CARD, outline=RULE, width=1)
        scene(d, x + 8, y + 10, 64, 64)
        tx2 = x + 82
        d.text((tx2, y + 7), kicker, font=font(SANS_B, 10), fill=RED)
        head_lines = wrap(d, head, font(SANS_B, 13), cell_w - 92)
        hy = y + 22
        for line in head_lines[:2]:
            d.text((tx2, hy), line, font=font(SANS_B, 13), fill=INK)
            hy += 16
        body_lines = wrap(d, body, font(SANS, 10.5), cell_w - 92)
        for line in body_lines[:2]:
            d.text((tx2, hy), line, font=font(SANS, 10.5), fill=MUTED)
            hy += 13
        d.text((tx2, y + cell_h - 13), src + "  ·  " + cred,
               font=font(SANS, 9), fill=MUTED)

    # ---- BRIEFS -----------------------------------------------------------
    by0 = 610
    d.text((24, by0), "THE REST OF THE DAY — 16 BRIEFS",
           font=font(SANS_B, 13), fill=INK)
    d.line([24, by0 + 20, W - 24, by0 + 20], fill=INK, width=2)
    col_w = 492
    MINI = {0: "helmet", 6: "sun", 14: "coin", 15: "stars"}
    for i, (region, head, src, cred) in enumerate(BRIEFS):
        col, row = divmod(i, 8)
        x = 24 + col * (col_w + 8)
        y = by0 + 28 + row * 28
        x0 = x
        if i in MINI:
            sc_mini(d, MINI[i], x, y - 1, 20)
            x0 = x + 24
        d.text((x0, y), "•", font=font(SANS_B, 12), fill=RED)
        label = region + " — "
        lw = d.textlength(label, font=font(SANS_B, 11.5))
        d.text((x0 + 14, y + 1), label, font=font(SANS_B, 11.5), fill=BLUE)
        rest = fit_one_line(d, head + "  (" + src + ")", font(SANS, 11.5),
                            col_w - 14 - lw - 4 - (x0 - x))
        d.text((x0 + 14 + lw, y + 1), rest, font=font(SANS, 11.5), fill=INK)

    # ---- bottom band: map + timeline + date check -------------------------
    by1 = 852
    d.line([24, by1, W - 24, by1], fill=INK, width=2)
    # map panel (left, wider so the region chips fit in two rows)
    mx, mw = 24, 480
    d.text((mx, by1 + 8), "WHERE IT HAPPENED — 14 REGIONS",
           font=font(SANS_B, 11), fill=INK)
    # schematic world map: dots grid shaped roughly like continents
    map_x, map_y = mx, by1 + 28
    d.rectangle([map_x, map_y, map_x + 240, map_y + 52], fill=(214, 230, 238),
                outline=INK, width=1)
    dots = [(18, 10), (30, 7), (44, 12), (60, 9), (76, 14), (92, 7), (108, 12),
            (126, 9), (142, 16), (160, 10), (176, 18), (196, 12), (212, 19),
            (24, 26), (52, 30), (84, 26), (116, 32), (148, 26), (180, 32),
            (210, 28), (36, 42), (70, 44), (120, 44), (160, 42), (200, 40)]
    for dx, dy in dots:
        d.ellipse([map_x + dx - 3, map_y + dy - 3, map_x + dx + 3, map_y + dy + 3],
                  fill=BLUE)
    d.text((map_x + 248, map_y + 2), "6 continents", font=font(SANS_B, 11), fill=INK)
    d.text((map_x + 248, map_y + 19), "26 stories", font=font(SANS, 11), fill=MUTED)
    d.text((map_x + 248, map_y + 36), "14 regions", font=font(SANS, 11), fill=MUTED)
    # region chips (two rows)
    chip_y = map_y + 58
    cx = mx
    for region in REGIONS:
        wch = int(d.textlength(region, font=font(SANS, 10))) + 12
        if cx + wch > mx + mw:
            cx = mx
            chip_y += 22
        d.rounded_rectangle([cx, chip_y, cx + wch, chip_y + 18], radius=9,
                            outline=BLUE, width=1)
        d.text((cx + 6, chip_y + 3), region, font=font(SANS, 10), fill=BLUE)
        cx += wch + 5
    # timeline panel (middle)
    tx3, tw = 528, 220
    d.text((tx3, by1 + 8), "FRIDAY IN UTC", font=font(SANS_B, 11), fill=INK)
    sc_clock(d, tx3 + tw - 34, by1 + 6, 30, 30)
    ty = by1 + 30
    for t, what in TIMELINE:
        d.text((tx3, ty), t, font=font(SANS_B, 10.5), fill=RED)
        d.text((tx3 + 74, ty), fit_one_line(d, what, font(SANS, 10.5), tw - 78),
               font=font(SANS, 10.5), fill=INK)
        ty += 16
    # date check panel (right)
    dx3, dw = 768, 232
    d.rectangle([dx3, by1 + 8, dx3 + dw, by1 + 122], fill=(255, 250, 235),
                outline=RED, width=2)
    d.text((dx3 + 10, by1 + 14), "DATE CHECK — WHAT WE THREW OUT",
           font=font(SANS_B, 10), fill=RED)
    dy = by1 + 30
    for item, why in DATE_CHECK:
        d.text((dx3 + 10, dy), "✕ " + item, font=font(SANS_B, 10), fill=INK)
        d.text((dx3 + 10, dy + 12), "   " + why, font=font(SANS, 9), fill=MUTED)
        dy += 22

    # ---- footer: legend + sources -----------------------------------------
    fy = 986
    d.line([24, fy - 6, W - 24, fy - 6], fill=RULE, width=1)
    lx = 24
    d.text((lx, fy), "HOW SURE:", font=font(SANS_B, 10), fill=INK)
    lx += 72
    for label, bg in [("CONFIRMED", BLUE), ("OFFICIAL", (20, 90, 50)),
                      ("REPORTED", (90, 86, 76)), ("CLAIM", RED)]:
        lx += tag(d, lx, fy - 1, label, bg=bg) + 8
    d.text((24, fy + 20), SOURCES, font=font(SANS, 9), fill=MUTED)
    return img


if __name__ == "__main__":
    page = draw_page()
    page.save("entry.png", format="PNG", optimize=True)
    print("saved entry.png", page.size)
