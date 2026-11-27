#!/usr/bin/env python3
"""Render the news-26-b38-numbers entry: 1024x1024 front page, 50 stories.

Layout V36 (new): masthead + 2-line DATE CHECK on top; LEFT 30% is a
full-height ALSO rail (37 items, one column); RIGHT 70% holds, top to
bottom, 3 hero bands stacked horizontally (art left 30% / text right 70%),
a 2x5 card grid, a full-width map strip (12 pins), and a thin timeline.
Footer carries sources and the tag legend.

All text is measured with real PIL font metrics against the real column
widths. No truncation with ellipsis anywhere. Every fit rule is asserted.
"""
import hashlib
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FD = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def f(size, bold=False):
    return ImageFont.truetype(FB if bold else FD, size)


def tw(font, s):
    return font.getlength(s)


def wrap(font, text, maxw):
    """Greedy wrap; returns list of lines, each measured to fit maxw."""
    words, lines, cur = text.split(), [], ""
    for wd in words:
        trial = wd if not cur else cur + " " + wd
        if tw(font, trial) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    for ln in lines:
        assert tw(font, ln) <= maxw, f"line too wide: {ln!r}"
    return lines


def fit_lines(font, text, maxw, maxlines):
    lines = wrap(font, text, maxw)
    assert len(lines) <= maxlines, f"{len(lines)} lines > {maxlines}: {text!r}"
    return lines


# ---------------------------------------------------------------- palette
NAVY = (13, 27, 62)
NAVY2 = (24, 48, 96)
RED = (178, 34, 34)
RED_D = (139, 0, 0)
GOLD = (201, 162, 39)
INK = (18, 18, 18)
GREY = (90, 90, 90)
LINE = (200, 200, 200)
PAPER = (250, 248, 243)
CARD_BG = (255, 255, 255)
RAIL_BG = (243, 240, 234)
OCEAN = (215, 229, 239)
LAND = (198, 209, 192)
LAND2 = (178, 192, 172)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# ---------------------------------------------------------------- content
HEROES = [
    {
        "kicker": "HERO 1 \u00b7 NEW YORK [C]",
        "headline": "MACY'S 100TH PARADE POSTPONED \u2014 FIRST TIME EVER FOR WEATHER",
        "deck": "Thanksgiving parade moves to Sat 28 Nov, 08:30 ET as a storm brings "
                "60 mph gusts; NYC wind warning from 10:00 Thu; balloons grounded above 23 mph.",
        "why": "America's Thanksgiving ritual turns 100, and its first weather "
               "postponement shows just how fierce this storm is.",
        "stat": "100TH EDITION \u00b7 GUSTS 60 MPH \u00b7 BACK SAT 28 NOV 08:30 ET",
        "art": "macys",
    },
    {
        "kicker": "HERO 2 \u00b7 STRAIT OF HORMUZ [CL]",
        "headline": "IRGC CLAIMS TWO TANKERS HIT BY MINES OFF KHASAB",
        "deck": "Tehran claims a supertanker carrying 2M barrels is among two tankers "
                "hit near Khasab; UKMTO confirms a projectile blast 50 nm west of Dubai, crew safe.",
        "why": "If mines are loose in the world's busiest oil chokepoint, every barrel "
               "shipped \u2014 and every fuel price \u2014 is suddenly at risk.",
        "stat": "2M BARRELS \u00b7 BRENT $93.8 +0.9% \u00b7 IRAN WAR DAY 272 [C]",
        "art": "hormuz",
    },
    {
        "kicker": "HERO 3 \u00b7 GLOBAL MARKETS [C]",
        "headline": "MARKETS REBOUND AS TRUMP TARIFFS LOOK MILDER THAN FEARED",
        "deck": "STOXX +1.6% and MSCI +0.4% as new levies on 14 partners \u2014 China 20%, "
                "EU 15% \u2014 will not stack on July tariffs; S&P futures +0.5%.",
        "why": "Investors feared a trade war and got a negotiating list instead, "
               "with hearings in January and action months away.",
        "stat": "14 PARTNERS \u00b7 CHINA 20% \u00b7 EU 15% \u00b7 STOXX +1.6%",
        "art": "tariffs",
    },
]

# (city, headline, deck, stat) -- city is the story's real city.
CARDS = [
    ("GAZA", "ISRAEL KILLS HAMAS EDUCATION DEPUTY IN GAZA STRIKE",
     "Strike on a Deir al-Balah flat kills Khaled Abu Nada and his wife; "
     "9 Palestinians dead overnight despite a year-old ceasefire.",
     "9 KILLED OVERNIGHT"),
    ("KYIV", "RUSSIAN MISSILES HIT KYIV MALL; 7 WOUNDED",
     "Ballistic missiles and 113 drones hit the capital overnight; a mall in "
     "Desnianskyi is struck, 2 of the 7 hurt seriously.",
     "113 DRONES \u00b7 7 HURT"),
    ("BOGOR", "FLOODED ILLEGAL GOLD MINE IN BOGOR: 13 DEAD",
     "Thirteen miners dead and 13 missing about 100 metres underground after "
     "heavy rain floods an illegal gold mine in Bogor.",
     "13 DEAD \u00b7 13 MISSING"),
    ("JERUSALEM", "JUDGE URGES PROSECUTORS TO DROP NETANYAHU BRIBERY CASE",
     "Judge in the PM's corruption trial recommends dropping Case 4000 \u2014 the "
     "only bribery charge against Benjamin Netanyahu.",
     "CASE 4000 \u00b7 SOLE BRIBERY CHARGE"),
    ("PYONGYANG", "KIM TOURS NUCLEAR PLANT, PUSHES TACTICAL NUKES",
     "Kim Jong Un visits a nuclear-materials plant and urges wider use of "
     "tactical nuclear weapons, state media reports.",
     "TACTICAL NUKES PUSH"),
    ("WASHINGTON", "FCC CLEARS SPACEX PLAN FOR 1M ORBITAL DATA SATELLITES",
     "First US approval for space-based data centres: SpaceX may launch up to "
     "a million orbital compute modules carrying AI chips.",
     "1M SATELLITES \u00b7 FIRST OF ITS KIND"),
    ("LONDON", "UK NET MIGRATION FALLS TO 77,000, LOWEST SINCE 1997",
     "Net migration drops to 77,000 in the year to June 2026 \u2014 the lowest "
     "since 1997 outside the pandemic, ONS figures show.",
     "77,000 \u00b7 LOWEST SINCE 1997"),
    ("MOSCOW", "RUSSIA APPROVES RECORD POST-SOVIET MILITARY BUDGET",
     "Moscow signs off the biggest military budget of the post-Soviet era as "
     "the war in Ukraine grinds on.",
     "RECORD MILITARY BUDGET"),
    ("BANGKOK", "BLAST AT BANGKOK OIL DEPOT INJURES 7",
     "Explosion at a Bangkok oil depot injures 7 and triggers an evacuation "
     "warning; the fire is controlled in about 30 minutes.",
     "7 INJURED \u00b7 FIRE IN 30 MIN"),
    ("COLOGNE", "GERMANY ARRESTS 2 OVER ALLEGED SYNAGOGUE ATTACK PLOT",
     "Two Iraqi suspects held in Cologne and Heidelberg over an alleged plot "
     "to attack a synagogue in late March; searches carried out.",
     "2 SUSPECTS HELD"),
]

ALSO = [
    "Eisenkot seals first Israel coalition deal [C]",
    "Merz: Russia's ambitions go beyond Ukraine [C]",
    "UK on alert over drone threat to airbases [C]",
    "Norse Atlantic halts all flights, warns of bankruptcy [C]",
    "Poundland in administration; 11,000 jobs at risk [C]",
    "Malaysia sues Google for $146M over harmful content [C]",
    "Kenya court halts US-backed Ebola facility [C]",
    "Belarus offers to fly Zelensky to Moscow; he refuses [C]",
    "Kushner calls Putin 'grandmaster of politics' [C]",
    "Estonia decides to shut its border [C]",
    "Copernicus: longest stretch above 2\u00b0C warming [C]",
    "Nvidia halts AI server shipments to 4 nations [C]",
    "US Bitcoin funds hit record $4.94B [C]",
    "De Cos named next ECB president, succeeds Lagarde [C]",
    "Musk pledges 2 SpaceX shares to every US child [C]",
    "Cairo tanker fire kills 31 [CL] \u00b7 25 NOV",
    "Houthis claim Ras Tanura hit; Saudis say 4 drones downed [CL] \u00b7 25 NOV",
    "Saudi defences down 2 ballistic missiles aimed at Riyadh [CL] \u00b7 25 NOV",
    "Brent Wed +3.5% to $94.61 [C]",
    "Nvidia \u22123.91% to $149.30 [C]",
    "Gold $3,572/oz, down 8% in a month [C]",
    "Philadelphia Thanksgiving parade also cancelled [C]",
    "Mamdani to miss rescheduled parade for foot surgery [C]",
    "OPEC+ meets 29 Nov on 2027 output [C]",
    "S&P 500 \u22120.25%, Nasdaq \u22120.62% on Wed [C]",
    "Wall Street shut for Thanksgiving [C]",
    "Dollar flat at 103.71 [C]",
    "UN rights chief Turk warns of atrocity crimes risk in Gaza [C]",
    "Ukraine drones damage 5 jets at Savasleyka base [C]",
    "Shenzhou-24 launches with first Pakistani astronaut [CL] \u00b7 25 NOV",
    "76 hostages freed in Cartagena [CL] \u00b7 25 NOV",
    "Australia\u2013Solomon Islands pact signed [CL] \u00b7 25 NOV",
    "UK energy bills +26% to \u00a32,166 [CL] \u00b7 25 NOV",
    "Boone, Brunnermeier named to ECB board [C]",
    "Lagarde steps down as ECB chief on 7 Feb [C]",
    "Kharkiv couple killed in overnight strike [C]",
    "Pump station burns 1,300 km inside Russia [C]",
]

# ---------------------------------------------------------------- map data
# Map strip: x 314..1016, y MAP_Y..MAP_Y+94. Dots are absolute canvas coords.
# Labels are (text, x1, y1_rel, leader_from, leader_to); box width is measured.
MAP_Y = 880
MAP_H = 94
PINS = [
    # (label, dot_x, dot_y_rel, label_x1, label_y1_rel, leader_from, leader_to)
    ("NEW YORK", 500, 12, 430, 7, (492, 12), (482, 12)),
    ("WASHINGTON", 488, 36, 448, 53, (488, 44), (488, 53)),
    ("LONDON", 640, 8, 560, 0, (640, 8), (605, 5)),
    ("COLOGNE", 664, 18, 575, 12, (664, 18), (620, 17)),
    ("KYIV", 684, 16, 610, 36, (684, 24), (655, 40)),
    ("JERUSALEM", 718, 40, 640, 52, (718, 48), (692, 57)),
    ("GAZA", 726, 58, 700, 80, (726, 66), (726, 80)),
    ("HORMUZ", 770, 34, 744, 6, (770, 26), (770, 17)),
    ("DUBAI", 750, 40, 762, 58, (750, 48), (762, 63)),
    ("BANGKOK", 852, 48, 826, 20, (852, 40), (852, 31)),
    ("BOGOR", 872, 74, 890, 66, (880, 74), (890, 74)),
    ("PYONGYANG", 893, 26, 875, 44, (893, 34), (893, 44)),
]

# Rough continent polygons in (lon, lat); projected equirectangular.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66),
     (-80, 73), (-70, 62), (-75, 44), (-80, 32), (-90, 21), (-97, 16),
     (-105, 20), (-117, 33), (-125, 40), (-124, 48), (-140, 60), (-155, 58),
     (-165, 60)],
    [(-80, 9), (-72, 12), (-60, 5), (-50, 0), (-40, -5), (-35, -8),
     (-40, -20), (-48, -28), (-58, -38), (-65, -45), (-70, -52), (-73, -37),
     (-70, -20), (-77, -12), (-80, -3)],
    [(-10, 36), (-9, 43), (0, 46), (-2, 50), (2, 51), (5, 53), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (32, 70),
     (25, 71), (18, 69), (12, 66), (5, 62), (5, 58), (0, 55), (-5, 50),
     (-10, 48), (-9, 43), (-2, 37)],
    [(-6, 35), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28), (43, 12),
     (51, 11), (48, 2), (40, -10), (36, -18), (32, -28), (26, -34),
     (19, -35), (15, -27), (12, -18), (9, -1), (9, 4), (-8, 5), (-13, 8),
     (-17, 15), (-17, 21), (-15, 27), (-10, 31)],
    [(32, 70), (45, 68), (60, 69), (70, 72), (80, 73), (100, 77), (120, 76),
     (140, 72), (158, 69), (162, 60), (156, 52), (142, 50), (140, 40),
     (135, 35), (127, 33), (122, 30), (120, 22), (109, 18), (105, 10),
     (100, 8), (98, 15), (92, 21), (88, 22), (80, 13), (77, 8), (75, 20),
     (66, 25), (58, 25), (56, 26), (52, 28), (48, 30), (44, 29), (40, 31),
     (36, 36), (30, 36), (27, 40), (23, 40), (26, 45), (30, 46), (28, 50),
     (32, 55), (32, 60)],
    [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32), (137, -35),
     (140, -38), (145, -38), (150, -37), (153, -27), (150, -22), (146, -19),
     (142, -15), (142, -11), (137, -12), (135, -15), (132, -12), (130, -13),
     (126, -14), (122, -17), (118, -20)],
]


def proj(lon, lat):
    x = 314 + (lon + 170) * (702 / 360.0)
    y = MAP_Y + (75 - lat) * (MAP_H / 130.0)
    return (x, y)


# ---------------------------------------------------------------- drawing
def draw_masthead(d):
    d.rectangle([0, 0, W, 56], fill=NAVY)
    d.rectangle([0, 56, W, 58], fill=GOLD)
    title = "THE WORLD IN ONE PAGE"
    d.text((14, 6), title, font=f(30, True), fill=WHITE)
    right = "50 STORIES"
    d.text((W - 14 - tw(f(30, True), right), 6), right, font=f(30, True),
           fill=GOLD)
    sub = "THURSDAY 26 NOVEMBER 2026  \u00b7  NEWS-IMAGE-20261126"
    d.text((14, 40), sub, font=f(11, True), fill=(180, 195, 220))
    assert tw(f(30, True), title) + tw(f(30, True), right) + 60 < W


def draw_datecheck(d):
    y0 = 58
    d.rectangle([0, y0, W, 92], fill=(255, 244, 214))
    d.rectangle([0, y0, W, y0 + 1], fill=GOLD)
    l1 = ("DATE CHECK \u2014 Every story below is verified for Thursday 26 November "
          "2026. Events from 25 Nov are marked [CL].")
    l2 = ("TAGS: [C] CONFIRMED  \u00b7  [R] REPORTED  \u00b7  [CL] CLAIM / 25 NOV EVENT"
          "  \u00b7  SOURCES: REUTERS \u00b7 AP \u00b7 BBC \u00b7 CNN \u00b7 UKMTO \u00b7 ONS \u00b7 FCC")
    d.text((14, y0 + 3), l1, font=f(12, True), fill=INK)
    d.text((14, y0 + 19), l2, font=f(11), fill=INK)
    assert tw(f(12, True), l1) <= W - 28
    assert tw(f(11), l2) <= W - 28


def draw_also(d, rail_x0=8, rail_x1=306, top=92, bottom=992):
    """Full-height ALSO rail. Returns bottom y of the last item."""
    d.rectangle([rail_x0, top, rail_x1, bottom], fill=RAIL_BG)
    d.rectangle([rail_x0, top, rail_x1, bottom], outline=LINE)
    hdr = "ALSO IN THE NEWS \u2014 37 MORE"
    d.text((rail_x0 + 8, top + 5), hdr, font=f(12, True), fill=RED_D)
    assert tw(f(12, True), hdr) <= rail_x1 - rail_x0 - 16
    inner_w = rail_x1 - rail_x0 - 16
    # Fit: try font sizes until all 37 items (<=2 lines each) fit the rail.
    for size in (10.5, 10, 9.5, 9):
        font = f(size)
        lh = int(size * 1.25)
        rows = []
        ok = True
        for i, item in enumerate(ALSO, 1):
            num = f"{i:02d}  "
            lines = wrap(font, item, inner_w - tw(font, num))
            if len(lines) > 2:
                ok = False
                break
            rows.append((num, lines))
        if not ok:
            continue
        total = sum(len(lines) * lh + 4 for _, lines in rows)
        if top + 26 + total <= bottom:
            break
    else:
        raise AssertionError("ALSO items do not fit the rail at any size")
    y = top + 26
    for num, lines in rows:
        d.text((rail_x0 + 8, y), num, font=font, fill=RED_D)
        nx = rail_x0 + 8 + tw(font, num)
        for ln in lines:
            d.text((nx, y), ln, font=font, fill=INK)
            y += lh
        y += 4
    assert y <= bottom, f"ALSO bottom {y} > {bottom}"
    return y


def hero_art(kind, bw, bh):
    """Draw hero art on its own layer exactly bw x bh (no text on art)."""
    lay = Image.new("RGB", (bw, bh), PAPER)
    a = ImageDraw.Draw(lay)
    if kind == "macys":
        a.rectangle([0, 0, bw, bh], fill=(176, 205, 230))
        a.polygon([(0, bh), (0, bh - 52), (28, bh - 78), (52, bh - 52),
                   (80, bh - 88), (108, bh - 56), (140, bh - 84),
                   (168, bh - 50), (210, bh - 70), (210, bh)], fill=(96, 110, 130))
        a.ellipse([18, 8, 192, 66], fill=(178, 34, 34))
        a.ellipse([52, 22, 158, 58], fill=(201, 162, 39))
        a.line([60, 60, 60, 92], fill=(60, 60, 60), width=2)
        a.line([150, 60, 150, 92], fill=(60, 60, 60), width=2)
        a.rectangle([58, 92, 152, 108], fill=(90, 60, 40))
        a.ellipse([150, 96, 196, 112], fill=WHITE)
        a.ellipse([8, 100, 54, 114], fill=WHITE)
    elif kind == "hormuz":
        a.rectangle([0, 0, bw, bh], fill=(232, 196, 130))
        a.rectangle([0, 74, bw, bh], fill=(38, 84, 120))
        for yy in (86, 100, 114):
            a.line([0, yy, bw, yy], fill=(120, 170, 205), width=2)
        a.ellipse([168, 10, 196, 38], fill=(240, 200, 90))
        a.polygon([(18, 74), (18, 52), (150, 52), (176, 74)], fill=(40, 40, 44))
        a.rectangle([128, 30, 158, 52], fill=(60, 60, 66))
        a.rectangle([24, 56, 44, 74], fill=(178, 34, 34))
        a.polygon([(60, 52), (72, 20), (84, 52)], fill=(90, 90, 90))
        a.ellipse([168, 52, 188, 72], fill=(20, 20, 20))
        for k in range(8):
            import math
            ang = k * math.pi / 4
            a.line([178 + 12 * math.cos(ang), 62 + 12 * math.sin(ang),
                    178 + 18 * math.cos(ang), 62 + 18 * math.sin(ang)],
                   fill=(20, 20, 20), width=2)
    else:  # tariffs
        a.rectangle([0, 0, bw, bh], fill=(226, 238, 226))
        base = bh - 34
        bars = [(14, 34), (52, 48), (90, 44), (128, 66), (166, 84)]
        for x, hh in bars:
            a.rectangle([x, base - hh, x + 30, base], fill=(46, 125, 62))
        a.line([10, 24, 200, 24], fill=RED, width=3)
        a.polygon([(200, 24), (188, 18), (188, 30)], fill=RED)
        a.rectangle([14, base + 8, 70, base + 22], fill=(178, 34, 34))
        a.rectangle([80, base + 8, 136, base + 22], fill=(24, 48, 96))
        a.rectangle([146, base + 8, 196, base + 22], fill=(201, 162, 39))
    return lay


def draw_hero(d, img, hero, y, x0=314, w=702, h=134):
    """One horizontal hero band: art left 30%, text right 70%."""
    aw = 210
    art = hero_art(hero["art"], aw, h)
    img.paste(art, (x0, y))
    d.rectangle([x0, y, x0 + w - 1, y + h - 1], outline=LINE)
    d.rectangle([x0, y, x0 + aw - 1, y + h - 1], outline=LINE)
    tx = x0 + aw + 8
    twd = x0 + w - 8 - tx
    d.text((tx, y + 5), hero["kicker"], font=f(10, True), fill=RED)
    hl = fit_lines(f(15, True), hero["headline"], twd, 2)
    yy = y + 18
    for ln in hl:
        d.text((tx, yy), ln, font=f(15, True), fill=INK)
        yy += 17
    deck = fit_lines(f(11), hero["deck"], twd, 2)
    yy = y + 53
    for ln in deck:
        d.text((tx, yy), ln, font=f(11), fill=INK)
        yy += 13
    # WHY IT MATTERS: label + full sentence, must end above the stat bar.
    why_font = f(10)
    why_b = f(10, True)
    label = "WHY IT MATTERS: "
    rest_w = twd - tw(why_b, label)
    wlines = wrap(why_font, hero["why"], rest_w)
    assert len(wlines) <= 2, f"WHY too long: {hero['why']!r}"
    yy = y + 80
    d.text((tx, yy), label, font=why_b, fill=NAVY2)
    d.text((tx + tw(why_b, label), yy), wlines[0], font=why_font, fill=INK)
    yy += 12
    if len(wlines) > 1:
        d.text((tx, yy), wlines[1], font=why_font, fill=INK)
        yy += 12
    why_bottom = yy
    stat_top = y + 111
    assert stat_top - why_bottom >= 6, (
        f"WHY/stat gap {stat_top - why_bottom}px in {hero['kicker']}")
    d.rectangle([x0 + aw, stat_top, x0 + w - 1, y + h - 6], fill=NAVY)
    st = hero["stat"]
    assert tw(f(11, True), st) <= twd, f"stat too wide: {st!r}"
    d.text((tx, stat_top + 3), st, font=f(11, True), fill=GOLD)


def draw_cards(d):
    """2x5 card grid. Deck must end >=3px above the stat strip."""
    cols = [314, 668]
    cw, ch = 348, 70
    rows_y = [510, 584, 658, 732, 806]
    for idx, (city, head, deck, stat) in enumerate(CARDS):
        r, c = divmod(idx, 2)
        x0, y0 = cols[c], rows_y[r]
        d.rectangle([x0, y0, x0 + cw - 1, y0 + ch - 1], fill=CARD_BG,
                    outline=LINE)
        d.rectangle([x0, y0, x0 + 4, y0 + ch - 1], fill=RED)
        ix = x0 + 10
        iw = cw - 20
        d.text((ix, y0 + 3), city + "  [C]", font=f(9, True), fill=RED_D)
        hl = fit_lines(f(12, True), head, iw, 2)
        yy = y0 + 13
        for ln in hl:
            d.text((ix, yy), ln, font=f(12, True), fill=INK)
            yy += 12
        dl = fit_lines(f(9), deck, iw, 2)
        yy = y0 + 38
        for ln in dl:
            d.text((ix, yy), ln, font=f(9), fill=(40, 40, 40))
            yy += 9
        deck_bottom = yy - 1
        strip_top = y0 + 59
        assert strip_top - deck_bottom >= 3, (
            f"deck/stat gap {strip_top - deck_bottom}px in {city}")
        d.rectangle([x0, strip_top, x0 + cw - 1, y0 + ch - 1], fill=(245, 230, 230))
        assert tw(f(9, True), stat) <= iw, f"card stat too wide: {stat!r}"
        d.text((ix, strip_top + 1), stat, font=f(9, True), fill=RED_D)


def draw_map(d):
    d.rectangle([314, MAP_Y, 1016, MAP_Y + MAP_H - 1], fill=OCEAN,
                outline=LINE)
    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND2)
    title = "WORLD MAP \u00b7 12 PINS"
    d.text((318, MAP_Y + 2), title, font=f(8, True), fill=NAVY2)
    assert 318 + tw(f(8, True), title) < 430
    lab_font = f(8, True)
    boxes = []  # (x1, y1, x2, y2, text)
    for label, dx, dy_rel, lx1, ly1_rel, lf, lt in PINS:
        dy = MAP_Y + dy_rel
        wdt = tw(lab_font, label)
        boxes.append((lx1, MAP_Y + ly1_rel, lx1 + wdt + 2,
                      MAP_Y + ly1_rel + 11, label))
    # --- map asserts (b37 lesson): labels apart, dots clear of labels,
    # dots apart, every dot + label separate.
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            overlap = not (a[2] <= b[0] or b[2] <= a[0] or
                           a[3] <= b[1] or b[3] <= a[1])
            assert not overlap, f"label overlap: {a[4]} vs {b[4]}"
    for (label, dx, dy_rel, lx1, ly1_rel, lf, lt), b in zip(PINS, boxes):
        for (l2, ex, ey_rel, _, _, _, _) in PINS:
            ey = MAP_Y + ey_rel
            # distance from dot centre to label box, dot radius 8 + 9px gap
            cx = min(max(ex, b[0]), b[2])
            cy = min(max(ey, b[1]), b[3])
            dist = ((ex - cx) ** 2 + (ey - cy) ** 2) ** 0.5
            assert dist >= 17, (
                f"dot {l2} too close to label {label}: {dist:.1f}px")
    for i in range(len(PINS)):
        for j in range(i + 1, len(PINS)):
            a, b = PINS[i], PINS[j]
            dist = ((a[1] - b[1]) ** 2 +
                    (MAP_Y + a[2] - (MAP_Y + b[2])) ** 2) ** 0.5
            assert dist >= 18, f"dots too close: {a[0]} vs {b[0]}: {dist:.1f}px"
    for label, dx, dy_rel, lx1, ly1_rel, lf, lt in PINS:
        d.line([lf, lt], fill=GREY, width=1)
    for (label, dx, dy_rel, lx1, ly1_rel, lf, lt), b in zip(PINS, boxes):
        d.text((b[0] + 1, b[1]), label, font=lab_font, fill=INK)
    for label, dx, dy_rel, lx1, ly1_rel, lf, lt in PINS:
        dy = MAP_Y + dy_rel
        d.ellipse([dx - 5, dy - 5, dx + 5, dy + 5], fill=RED,
                  outline=WHITE, width=2)


# Timeline strip text (chronology, not a story — b37 precedent: it may repeat
# a hero/card/ALSO item once). Kept as a constant so the duplicate check can
# count the full rendered text, timeline included.
TIMELINE = ("25 NOV: tariffs unveiled \u00b7 Ras Tanura claimed \u00b7 FCC clears "
            "Starmind  |  26 NOV: Macy's postponed \u00b7 Hormuz mines claimed \u00b7 "
            "markets rebound")


def draw_timeline(d):
    y0 = 978
    tl = TIMELINE
    assert tw(f(8.5, True), tl) <= 702, "timeline too wide"
    d.text((314, y0), tl, font=f(8.5, True), fill=NAVY2)


def draw_footer(d):
    d.rectangle([0, 996, W, H], fill=NAVY)
    ft = ("SOURCES: REUTERS \u00b7 AP \u00b7 BBC \u00b7 CNN \u00b7 UKMTO \u00b7 ONS \u00b7 FCC \u00b7 "
          "EUROPEAN COUNCIL \u2014 [C] CONFIRMED \u00b7 [R] REPORTED \u00b7 [CL] CLAIM / 25 NOV EVENT")
    assert tw(f(10), ft) <= W - 28
    d.text((14, 1006), ft, font=f(10), fill=WHITE)


# ---------------------------------------------------------------- checks
STOP = set("""the a an to of in on for as at by and or with from after over per
its is are will has have be was were this that it he she they we you his her
their our your not no more than then""".split())


def distinct_words(text):
    out = set()
    for w in re.findall(r"[a-z][a-z\-']+", text.lower()):
        w = w.strip("-'")
        if len(w) >= 4 and w not in STOP:
            out.add(w)
    return out


def check_duplicates():
    items = []
    for h in HEROES:
        items.append(("hero:" + h["kicker"], h["headline"] + " " + h["deck"]))
    for city, head, deck, _ in CARDS:
        items.append(("card:" + city, head + " " + deck))
    for i, it in enumerate(ALSO, 1):
        items.append((f"also:{i:02d}", it))
    flags = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            shared = distinct_words(items[i][1]) & distinct_words(items[j][1])
            if len(shared) >= 3:
                flags.append((items[i][0], items[j][0], sorted(shared)))
    assert not flags, f"duplicate stories (>=3 shared words): {flags}"
    blob = " ".join(t for _, t in items).lower()
    assert blob.count("philadelphia") == 1, "Philadelphia must appear once"
    assert blob.count("ras tanura") == 1, "Ras Tanura must appear once in stories"
    # Full rendered text counts the timeline too: the chronology strip repeats
    # "Ras Tanura claimed" once (b37 precedent — timeline is not a story
    # repeat), so the whole page has it twice: ALSO #17 + timeline.
    full = blob + " " + TIMELINE.lower()
    assert full.count("ras tanura") == 2, "Ras Tanura must appear twice in full render (ALSO #17 + timeline)"
    assert "bangchak" not in blob
    assert "third senior hamas" not in blob
    assert "second tanker explosion" not in blob
    for bad in ("186", "161", "720"):
        assert bad not in blob, f"forbidden number {bad} in text"


def main():
    check_duplicates()
    assert len(HEROES) == 3 and len(CARDS) == 10 and len(ALSO) == 37
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_datecheck(d)
    also_bottom = draw_also(d)
    assert also_bottom <= 992, f"ALSO bottom {also_bottom}"
    for i, hero in enumerate(HEROES):
        draw_hero(d, img, hero, 92 + i * 140)
    draw_cards(d)
    draw_map(d)
    draw_timeline(d)
    draw_footer(d)
    img.save(OUT)
    data = open(OUT, "rb").read()
    sha = hashlib.sha256(data).hexdigest()
    print(f"entry.png: {len(data)} bytes sha256={sha}")
    print(f"stories: {len(HEROES) + len(CARDS) + len(ALSO)} "
          f"({len(HEROES)} heroes + {len(CARDS)} cards + {len(ALSO)} also)")
    print(f"also_bottom={also_bottom} (footer top 996, margin "
          f"{996 - also_bottom}px)")


if __name__ == "__main__":
    main()
