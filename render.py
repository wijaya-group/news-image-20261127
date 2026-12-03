# render.py — builds entry.png for news-image-20261127 ("MIDNIGHT" edition).
# Build-time only: run `python3 render.py` to (re)generate entry.png.
# Deterministic: fixed strings, fixed layout, no clock, no randomness, no network.
# Source of truth for every story: ../news-image-20261127-research.md (read first).
# Every headline, number and source below is copied from that file; nothing invented.

import hashlib
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

NAVY = (11, 31, 58)        # deep navy masthead
NAVY2 = (16, 45, 84)       # lighter navy panel
CREAM = (247, 241, 227)    # cream paper
CREAM2 = (238, 231, 212)   # slightly darker cream
GOLD = (201, 162, 39)      # gold rules
GOLD_LT = (212, 175, 55)
RED = (185, 28, 28)        # BREAKING red
INK = (24, 28, 38)         # body ink
MUTED = (90, 92, 102)
WHITE = (255, 255, 255)
GREEN = (21, 94, 58)       # confirmed green
TEAL = (14, 116, 144)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, fnt, fill, max_w, leading, max_lines=None):
    """Draw wrapped paragraph; return (lines_used, bottom_y)."""
    lines = wrap(draw, text, fnt, max_w)
    if max_lines is not None:
        lines = lines[:max_lines]
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return len(lines), y


def tag(draw, x, y, text, bg, fg=WHITE, size=10):
    f = font(SANS_B, size)
    w = draw.textlength(text, font=f) + 10
    draw.rounded_rectangle([x, y, x + w, y + size + 6], radius=2, fill=bg)
    draw.text((x + 5, y + 3), text, font=f, fill=fg)
    return w


def rule(draw, x0, x1, y, fill=GOLD, width=2):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def section_head(draw, x, y, text, size=12):
    f = font(SANS_B, size)
    draw.text((x, y), text, font=f, fill=NAVY)
    w = draw.textlength(text, font=f)
    draw.line([(x + w + 8, y + size // 2), (x + w + 8, y + size // 2)], fill=GOLD, width=1)
    return y + size + 4


# ---------------------------------------------------------------- stories
# (num, headline, summary, region, field, verified2+, source short, pin lon/lat)
LEADS = [
    (1, "Kuwait drone attack kills two Italians; Iran blamed, Tehran denies",
     "Iranian-made drones hit a Kuwaiti air-defence station; two Italians dead, two wounded.",
     "CONFIRMED", "Reuters",
     "WHY IT MATTERS: A deadly strike on a US-allied Gulf state raises the risk of a wider regional war.",
     "CLAIM: Italy & Kuwait blame Iran; Tehran denies.",
     (47.5, 29.5)),
    (2, "NZ hung parliament: Labour wins vote, not power",
     "Labour 29.88% (36 seats) tops National 28.35% (40) \u2014 but the right bloc holds 65 of 130, one short.",
     "CONFIRMED", "NZ Electoral Commission",
     "WHY IT MATTERS: Neither bloc can govern alone. The 7-seat Opportunity Party is now kingmaker.",
     "Official results \u2014 also reported by AP.",
     (172.0, -41.0)),
    (3, "EU summit: no budget deal; 24 of 27 back \u20ac45bn loan",
     "No deal on the \u20ac1.78tn budget or the \u20ac45bn loan as the summit ends early; talks resume 17\u201318 Dec.",
     "CONFIRMED", "AP",
     "WHY IT MATTERS: Without a budget or the loan, Ukraine's funding stays in limbo until December.",
     "Also Reuters. Hungary, Slovakia, Czechia hold out.",
     (5.5, 52.5)),
]

MEDIUMS = [
    (4, "Jazan refinery hit, Hormuz tankers struck; Brent $96.19",
     "A projectile hit Saudi Aramco's Jazan refinery Thu, killing a worker; IRGC says two tankers hit mines \u2014 UKMTO confirms one.",
     "CONFIRMED", "Reuters", (42.5, 16.9)),
    (5, "Thanksgiving storm leaves 1m+ without power; parade moved",
     "Nor'easter batters the US East Coast Thu: 1m+ customers out by evening, 1,200+ flights cancelled; parade postponed to Sat.",
     "CONFIRMED", "Reuters", (-72.0, 42.0)),
    (6, "Katz threatens to displace 1m Gazans unless Hamas disarms",
     "Defence minister Katz threatens a new offensive and another southward evacuation of 1m Gazans if Hamas does not disarm.",
     "CONFIRMED", "AP", (34.5, 31.5)),
    (7, "Trump tells Putin to \u201cpull back\u201d; calls war \u201ca bloodbath\u201d",
     "In a Truth Social post Thu, Trump says he urged Putin in China talks to pull back all military aggression across Europe.",
     "CONFIRMED", "Reuters", (-78.5, 37.5)),
    (8, "AFP hit by cyberattack; content platform taken offline",
     "Intrusion began 01:30 Paris time Thu 26 Nov on AFP Forum; AFP isolated it as a precaution. No attribution yet.",
     "CONFIRMED", "Al Jazeera", (1.5, 47.8)),
    (9, "Bangladesh garment unrest, day two: 360 factories shut",
     "Workers reject the new Tk 17,000 minimum wage (+36%); police fire tear gas in Gazipur Thu; losses put at $428m.",
     "CONFIRMED", "Reuters", (90.4, 24.0)),
    (10, "Myanmar will not fully comply with ICJ genocide orders",
     "President Min Aung Hlaing says Myanmar will reject orders it deems \u201cinappropriate\u201d; the ICJ has almost no enforcement power.",
     "CONFIRMED", "Reuters", (96.0, 20.0)),
    (11, "Argentina bans its central bank from printing money",
     "Chamber of Deputies votes 141\u20130 Thu to bar the bank from financing the Treasury; its mission is now to preserve the peso.",
     "CONFIRMED", "AP", (-58.4, -34.6)),
    (12, "DRC Ebola passes 12,000 cases; 5,904 dead",
     "Fastest-growing Ebola outbreak in history: 12,021 cases, 5,904 deaths, spread to 8 of 26 provinces; fighting disrupts response.",
     "CONFIRMED", "Reuters", (25.0, -2.0)),
    (13, "UK contacts 100,000 reservists \u2014 first since Cold War",
     "MoD writes to ~100,000 former service personnel to update details and offer training; a precaution. NOT a call-up.",
     "CONFIRMED", "The Times", (-0.1, 51.5)),
]

# (num, headline, clause, verified2+, source short)
ALSO_ON = [
    (14, "US proposes tariffs of up to 25% on Indian goods", "USTR Section 301 proposal Wed 25 Nov; up to 25%, or 17% if a trade deal is signed; India rejects the finding.", True, "USTR"),
    (15, "US approves $621.9m F-16 sustainment for Ukraine", "State Dept approves the sale Wed 25 Nov; Belgium, Denmark, Netherlands and Norway fund it — no US funds.", True, "US State Dept"),
    (16, "Second judge blocks Trump's new birthright-citizenship order", "Judge Christopher Cooper grants a class-wide injunction Wed 25 Nov against EO 14418.", True, "ABC7"),
    (17, "Hera shows a stadium-sized crater on asteroid Dimorphos", "ESA's Hera releases first close-ups (25 Nov): the face DART hit in 2022 is flattened into a giant crater.", True, "ESA"),
    (18, "Taiwan faces 2.58m cyber intrusions a day from China", "Taipei reports the daily average ahead of Sat 28 Nov local elections; ~2,700 accounts flagged to Meta.", True, "AJP"),
    (19, "Largest Russia\u2013Ukraine prisoner swap \u201ccoming soon\u201d", "Budanov: first stage possible late Nov/early Dec, 1,000+ in all; agreed at Abu Dhabi talks 10\u201311 Nov, announced 12\u201313 Nov.", True, "Interfax-Ukraine"),
    (20, "Trump says Putin can come to the G20 in Florida", "Trump tells reporters Thu he would let Putin attend the 14\u201315 Dec G20; Kremlin says no decision yet.", True, "Reuters"),
    (21, "Trump weighs nuclear-arms talks with Putin and Xi", "Trump signals openness to a trilateral meeting on nuclear disarmament.", False, "The Munich Eye"),
    (22, "Zelensky warns of a new mass Russian strike on the power grid", "Second warning this week; Russia hit Kyiv overnight with ballistic missiles and 113 drones, striking a shopping centre.", True, "Reuters"),
    (23, "Trump claims \u201cvictory at hand\u201d in Iran war, offers Tehran a deal", "Trump says the US has victory at hand and offers Tehran a chance for a deal.", False, "Global Journal"),
    (24, "Araghchi calls Kuwait attack \u201csuspicious\u201d", "Iran's foreign minister denies any role, says the incident looks staged, and offers a joint investigation.", True, "The Guardian"),
    (25, "Serbia calls a presidential election for 27 December", "Called Thu after Vu\u010di\u0107 resigned in Sept and lost the Oct vote to the student-led Student List; Vu\u010di\u0107 is barred from a third term.", True, "AP"),
    (26, "Future of Europe's largest steel plant in Taranto uncertain", "Legal decision may determine the fate of the Taranto steelworks amid legal and social tensions.", False, "The Munich Eye"),
    (27, "Bosch partners with Microsoft to drive AI integration", "Bosch ties up with Microsoft on AI amid dependency concerns.", False, "The Munich Eye"),
    (28, "Volkswagen plans to halt salary increases in cost cuts", "VW to freeze pay rises as part of cost-cutting.", False, "The Munich Eye"),
    (29, "Qantas and Air NZ planes too close at Sydney airport", "Near-miss at Sydney; crews' \u201cmental models\u201d to be investigated.", False, "The Guardian"),
    (30, "Australia passes 20% gas reservation for its largest exporters", "Coalition teams with Labor to require the biggest gas exporters to keep up to 20% for domestic use.", False, "The Guardian"),
    (31, "Karachi building collapse: 4 dead, 17 missing; officials sacked", "Six-storey building fell Wed 25 Nov in Baloch Colony; Sindh chief minister sacks the building-control chief and 16 officers.", True, "AP"),
    (32, "Kenya court suspends US-funded Ebola quarantine centre", "Kenya's judiciary halts construction of the centre.", False, "Joy of Green"),
    (33, "G\u00e9rard Depardieu to face trial on sexual-assault charge", "French actor to stand trial, his lawyer says.", False, "Joy of Green"),
    (34, "Gerald R. Molen, Oscar-winning Schindler's List producer, dies at 91", "Molen, producer behind Schindler's List, has died.", False, "Toingram"),
    (35, "Clashes halt match as Turkish fans raise Palestinian flags", "Georgian police clash with Be\u015fikta\u015f supporters during a UEFA match in Georgia.", False, "Toingram"),
    (36, "Sweden summons Russian envoy over airspace violation and Denmark plot", "Stockholm summons Moscow's envoy over a Polish airspace violation and an alleged assassination plot in Denmark.", False, "Joy of Green"),
    (37, "Hong Kong on alert ahead of fire anniversary", "Authorities caution over possible unrest marking the anniversary of the fire that killed 168 people.", False, "W3Space"),
    (38, "France's cyber chief warns of an \u201cunprecedented\u201d threat", "Vincent Strubel warns of cyber-threat intensity never seen before, the day AFP was attacked.", False, "La Mediterranee"),
    (39, "UK to get \u201cSwiss-style\u201d consultative rights in new EU deals", "Britain wins consultative rights under new EU agreements.", False, "La Mediterranee"),
    (40, "Trump alleges fake US economic data, demands a probe", "Trump claims fake economic data was released before the midterms and demands an investigation.", False, "Newsmriti"),
    (41, "Meloni warns Ukraine against widening the war to the Mediterranean", "Italy's PM vows \u201cmaximum\u201d support for Ukraine but warns against expanding the war into the Mediterranean.", False, "W3Space"),
    (42, "Erdo\u011fan hosts Haftar in Ankara", "Turkey's president hosts Libyan strongman Khalifa Haftar in a historic meeting.", False, "W3Space"),
    (43, "Netanyahu: \u201cextraordinary event\u201d needed to stop Eisenkot government", "Netanyahu tells aides an extraordinary event is needed to prevent Gadi Eisenkot forming a government.", False, "W3Space"),
    (44, "Trump claims the US holds \u201cclose to 50%\u201d of the world's oil", "On a call to troops in the Gulf, Trump claims the US has nearly half the world's oil and does not need Middle East oil.", False, "Toingram"),
]

REGIONS = [("Europe", 16), ("North America", 8), ("Middle East", 7), ("South Asia", 3),
           ("Oceania", 3), ("Africa", 2), ("East Asia", 2), ("South America", 1),
           ("Southeast Asia", 1), ("World", 1)]
FIELDS = [("Politics", 6), ("Diplomacy", 7), ("Conflict", 5), ("Tech", 4), ("Economy", 3),
          ("Energy", 3), ("Law", 3), ("Defence", 2), ("Health", 2), ("Trade", 1),
          ("Labour", 1), ("Science", 1), ("Culture", 1), ("Sport", 1), ("Weather", 1),
          ("Disaster", 1), ("Transport", 1), ("Society", 1)]

NUMBERS = [("1,000,000+", "US customers without power in the storm"),
           ("12,021", "confirmed DRC Ebola cases \u2014 5,904 dead"),
           ("$96.19", "Brent crude, near its November high"),
           ("100,000", "UK strategic reservists contacted"),
           ("360", "Bangladeshi garment factories shut"),
           ("65 / 130", "NZ coalition seats \u2014 one short of a majority"),
           ("\u20ac45bn", "Ukraine loan the EU could not agree"),
           ("29.88%", "Labour's winning party-vote share in NZ")]

LEFT_OUT = ["SpaceX approval for 1m \u201cStarmind\u201d satellites (25 Nov) \u2014 in the 26 Nov edition",
            "Chess Game 3 \u2014 played Thu 26 Nov, in the 26 Nov edition",
            "Idefix / MMX \u201claunch\u201d \u2014 FALSE: MMX launched 19 Oct; Idefix test was 10 Nov",
            "Shenzhou-24 docks at Tiangong (25 Nov) \u2014 too old",
            "Cairo fuel-tanker fire, 31 dead (25 Nov) \u2014 too old"]
NOT_YET = ["Taiwan votes Sat 28 Nov \u2014 local elections, 22 districts",
           "Spain votes Sun 29 Nov \u2014 general election",
           "OPEC+ meets Sun 29 Nov \u2014 to decide 2027 output policy",
           "Macy's parade, rescheduled, Sat 28 Nov 08:30 ET",
           "G20 summit, Florida, 14\u201315 Dec \u2014 Putin attendance undecided"]

TIMELINE = [("WED 25 NOV", "US tariffs on India; F-16 sale OK'd"),
            ("THU 01:30 CET", "AFP cyberattack begins"),
            ("THU 26 NOV", "Kuwait strike; EU summit, no deal"),
            ("THU EVENING", "US storm: 1m+ without power"),
            ("FRI 04:00 UTC", "NZ results: hung parliament"),
            ("FRI MORNING", "Asia rallies: Nikkei +0.7%")]

# ---------------------------------------------------------------- map
# Rough continent outlines (lon, lat), equirectangular.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-60, 60), (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16), (-105, 20), (-117, 32), (-125, 40), (-124, 48), (-135, 58), (-155, 58), (-168, 66)],
    [(-58, 64), (-40, 70), (-30, 76), (-55, 80), (-68, 76), (-58, 64)],
    [(-80, 10), (-60, 8), (-50, 0), (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -52), (-73, -40), (-80, -20), (-81, -5), (-80, 10)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59), (18, 56), (21, 55), (24, 60), (30, 70), (40, 68), (45, 60), (40, 50), (30, 46), (28, 44), (23, 40), (19, 42), (12, 44), (8, 44), (3, 42), (-2, 37), (-10, 36)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28), (40, 15), (51, 11), (48, 2), (40, -10), (35, -18), (28, -26), (20, -35), (15, -27), (12, -18), (9, -1), (4, 6), (-8, 5), (-17, 15)],
    [(40, 68), (60, 70), (80, 73), (100, 77), (120, 73), (140, 72), (160, 70), (178, 66), (170, 60), (162, 56), (158, 52), (142, 50), (140, 40), (130, 42), (127, 35), (122, 30), (120, 22), (110, 20), (105, 10), (100, 8), (95, 15), (90, 22), (80, 15), (75, 8), (70, 20), (60, 25), (55, 26), (50, 30), (45, 35), (40, 40), (38, 45), (40, 55), (40, 68)],
    [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32), (137, -35), (140, -38), (147, -39), (150, -37), (153, -27), (146, -19), (142, -11), (136, -12), (132, -12), (126, -14), (122, -17), (113, -22)],
    [(167, -45), (174, -41), (178, -38), (175, -35), (173, -40), (167, -45)],
    [(-5, 50), (-3, 53), (-5, 58), (-2, 57), (0, 53), (1, 51), (-5, 50)],
    [(130, 31), (132, 33), (135, 34), (138, 35), (140, 38), (141, 41), (142, 44), (140, 42), (137, 38), (133, 35), (130, 31)],
]
# ALSO ON dots (lon, lat) — small, unnumbered.
DOTS = [(78, 21), (30.5, 50.4), (121, 23.5), (21, 44), (17.2, 40.5), (151, -33.8),
        (67, 24.9), (37, -1), (-118, 34), (44.8, 41.7), (18, 59.3), (114.2, 22.3),
        (32.9, 39.9), (35, 31.8), (-98, 30)]



# ---------------------------------------------------------------- drawing
# Vertical budget (1024): masthead 0-96 | numbers 98-148 | leads 150-294 |
# chips/fields 298-328 | mediums+map 332-642 | timeline 646-670 |
# ALSO ON 674-975 | footer 985-1020. Leading is always >= font size + 2.

def fit_lines(draw, text, fnt, max_w, max_lines):
    """Wrap to at most max_lines; truncate the last line with an ellipsis."""
    lines = wrap(draw, text, fnt, max_w)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while last and draw.textlength(last + "\u2026", font=fnt) > max_w:
            last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
        lines[-1] = last + "\u2026"
    return lines


def para2(draw, x, y, text, fnt, fill, max_w, leading, max_lines=None):
    lines = fit_lines(draw, text, fnt, max_w, max_lines) if max_lines else wrap(draw, text, fnt, max_w)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return len(lines), y


img = Image.new("RGB", (W, H), CREAM)
d = ImageDraw.Draw(img)

# --- masthead (0..96) ---
d.rectangle([0, 0, W, 96], fill=NAVY)
d.rectangle([0, 96, W, 99], fill=GOLD)
d.text((14, 8), "THE WORLD IN ONE DAY", font=font(SERIF_B, 40), fill=WHITE)
d.text((16, 54), "FRIDAY 27 NOVEMBER 2026", font=font(SANS_B, 15), fill=GOLD_LT)
d.text((16, 74), "THE DAY'S WORLD NEWS \u2014 ONE PAGE \u00b7 ALL TIMES UTC",
       font=font(SANS, 10), fill=(180, 195, 220))
d.rectangle([640, 10, 1010, 86], outline=GOLD, width=1)
d.text((652, 16), "LIVE  \u25cf  FRIDAY 27 NOVEMBER 2026", font=font(SANS_B, 13), fill=WHITE)
d.text((652, 36), "04:00 UTC \u00b7 EDITION CLOSES 00:00 UTC 28 NOV", font=font(SANS, 11), fill=(180, 195, 220))
d.text((652, 56), "44 STORIES  \u00b7  10 REGIONS  \u00b7  18 FIELDS  \u00b7  19 SOURCES",
       font=font(SANS_B, 11), fill=GOLD_LT)

# --- THE DAY IN NUMBERS (98..148) ---
d.text((14, 100), "THE DAY IN NUMBERS", font=font(SANS_B, 11), fill=NAVY)
cell_w = (W - 28) / 8
for i, (num, label) in enumerate(NUMBERS):
    x0 = 14 + i * cell_w
    d.text((x0 + 2, 114), num, font=font(SANS_B, 14), fill=RED if i in (0, 1) else NAVY)
    para2(d, x0 + 2, 130, label, font(SANS, 8), MUTED, cell_w - 6, 9, max_lines=2)
rule(d, 14, W - 14, 148)

# --- LEADS (150..294) ---
lead_w = (W - 28 - 2 * 12) / 3
for i, (num, head, summ, ver, src, why, note, pin) in enumerate(LEADS):
    x0 = 14 + i * (lead_w + 12)
    y = 150
    d.rectangle([x0, y, x0 + lead_w, 294], outline=GOLD, width=1)
    d.rectangle([x0, y, x0 + lead_w, y + 20], fill=NAVY)
    tw = tag(d, x0 + 6, y + 4, "BREAKING", RED, size=9)
    d.text((x0 + 6 + tw + 6, y + 4), f"LEAD {num}  \u00b7  \u2713 {ver}", font=font(SANS_B, 10), fill=WHITE)
    y += 26
    n, y = para2(d, x0 + 8, y, head, font(SERIF_B, 15), INK, lead_w - 16, 19, max_lines=2)
    y += 2
    n, y = para2(d, x0 + 8, y, summ, font(SANS, 11), INK, lead_w - 16, 14, max_lines=2)
    y += 2
    n, y = para2(d, x0 + 8, y, why, font(SANS_B, 10), NAVY2, lead_w - 16, 12, max_lines=2)
    d.text((x0 + 8, 294 - 22), note, font=font(SANS, 9), fill=MUTED)
    d.text((x0 + 8, 294 - 11), f"Source: {src}", font=font(SANS_B, 9), fill=NAVY)

# --- region chips + fields (298..328) ---
y = 298
x = 14
d.text((x, y), "REGIONS:", font=font(SANS_B, 9), fill=NAVY)
x += 58
for name, cnt in REGIONS:
    t = f"{name} {cnt}"
    f = font(SANS_B, 9)
    w = d.textlength(t, font=f) + 8
    d.rounded_rectangle([x, y - 1, x + w, y + 12], radius=6, fill=NAVY2)
    d.text((x + 4, y + 1), t, font=f, fill=WHITE)
    x += w + 4
d.text((14, 314), "FIELDS: " + ", ".join(f"{n} {c}" for n, c in FIELDS),
       font=font(SANS, 8), fill=MUTED)
rule(d, 14, W - 14, 328)

# --- MEDIUMS, left (332..642) ---
d.text((14, 334), "ALSO MAKING NEWS", font=font(SANS_B, 12), fill=NAVY)
med_w = (544 - 12) / 2
for i, (num, head, summ, ver, src, pin) in enumerate(MEDIUMS):
    col, row = i % 2, i // 2
    x0 = 14 + col * (med_w + 12)
    y0 = 350 + row * 59
    d.rectangle([x0, y0, x0 + med_w, y0 + 58], outline=(190, 180, 150), width=1)
    d.rectangle([x0, y0, x0 + 22, y0 + 58], fill=NAVY2)
    d.text((x0 + 6, y0 + 20), str(num), font=font(SANS_B, 13), fill=WHITE)
    tx = x0 + 28
    n, yy = para2(d, tx, y0 + 2, head, font(SANS_B, 10), INK, med_w - 34, 12, max_lines=2)
    n, yy = para2(d, tx, y0 + 26, summ, font(SANS, 8), INK, med_w - 34, 10, max_lines=2)
    d.text((tx, y0 + 47), f"\u2713 {ver} \u00b7 {src}", font=font(SANS, 8), fill=MUTED)

# --- MAP, right (332..470) ---
mx0, my0, mx1, my1 = 566, 332, 1010, 470
d.rectangle([mx0, my0, mx1, my1], fill=(214, 228, 240), outline=GOLD, width=1)
d.text((mx0 + 8, my0 + 4), "WHERE IT HAPPENED \u2014 13 PANEL STORIES PINNED, 15 MORE MARKED",
       font=font(SANS_B, 10), fill=NAVY)
LON0, LON1, LAT0, LAT1 = -168, 192, -58, 84
mw, mh = mx1 - mx0, my1 - (my0 + 20)


def proj(lon, lat):
    return (mx0 + (lon - LON0) / (LON1 - LON0) * mw,
            my0 + 20 + (LAT1 - lat) / (LAT1 - LAT0) * mh)


for poly in CONTINENTS:
    pts = [proj(lon, lat) for lon, lat in poly]
    d.polygon(pts, fill=(120, 140, 130), outline=(70, 85, 75))
for lon, lat in DOTS:
    px, py = proj(lon, lat)
    d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=NAVY2)
for item in MEDIUMS + LEADS:
    num, pin = item[0], item[-1]
    px, py = proj(*pin)
    d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED, outline=WHITE, width=1)
    d.text((px - 3, py - 6), str(num), font=font(SANS_B, 9), fill=WHITE)
d.text((mx0 + 8, my1 - 14), "Pins 1\u201313: the lead and medium stories. Dots: ALSO ON stories.",
       font=font(SANS, 8), fill=MUTED)

# --- DATE CHECK (474..642) ---
dx0, dy0, dx1, dy1 = 566, 474, 1010, 642
d.rectangle([dx0, dy0, dx1, dy1], outline=GOLD, width=1)
d.rectangle([dx0, dy0, dx1, dy0 + 20], fill=NAVY)
d.text((dx0 + 8, dy0 + 4), "DATE CHECK \u2014 WHAT THIS PAGE DOES NOT CLAIM", font=font(SANS_B, 11), fill=WHITE)
yy = dy0 + 24
d.text((dx0 + 8, yy), "LEFT OUT (older, or already in the 26 Nov edition):", font=font(SANS_B, 9), fill=RED)
yy += 11
for item in LEFT_OUT:
    n, yy = para2(d, dx0 + 8, yy, "\u2715  " + item, font(SANS, 8), INK, dx1 - dx0 - 16, 10, max_lines=1)
yy += 2
d.text((dx0 + 8, yy), "NOT YET (still to come):", font=font(SANS_B, 9), fill=NAVY)
yy += 11
for item in NOT_YET:
    n, yy = para2(d, dx0 + 8, yy, "\u25cb  " + item, font(SANS, 8), INK, dx1 - dx0 - 16, 10, max_lines=1)
yy += 2
d.text((dx0 + 8, yy), "LEGEND: \u2713 CONFIRMED = 2+ sources \u00b7 REPORTED = single source \u00b7 CLAIM = attributed, denied",
       font=font(SANS_B, 8), fill=MUTED)

# --- UTC TIMELINE (646..670) ---
seg = (W - 28) / len(TIMELINE)
for i, (when, what) in enumerate(TIMELINE):
    x0 = 14 + i * seg
    d.text((x0 + 4, 646), when, font=font(SANS_B, 9), fill=NAVY)
d.line([(14, 658), (W - 14, 658)], fill=NAVY2, width=1)
for i, (when, what) in enumerate(TIMELINE):
    x0 = 14 + i * seg
    cx = x0 + seg / 2
    d.ellipse([cx - 4, 654, cx + 4, 662], fill=RED, outline=WHITE, width=1)
    d.text((x0 + 4, 664), what, font=font(SANS, 8), fill=MUTED)

# --- ALSO ON (674..975) ---
d.text((14, 676), "ALSO ON \u2014 31 MORE STORIES FROM THE DAY", font=font(SANS_B, 12), fill=NAVY)
d.text((700, 678), "Single-source rows are labelled REPORTED, never CONFIRMED.",
       font=font(SANS, 9), fill=MUTED)
rule(d, 14, W - 14, 692)
col_w = (W - 28 - 2 * 12) / 3
for i, (num, head, clause, ver2, src) in enumerate(ALSO_ON):
    col, row = i % 3, i // 3
    x0 = 14 + col * (col_w + 12)
    y0 = 696 + row * 25
    label = f"{num}."
    lf = font(SANS_B, 8)
    lw = d.textlength(label + " ", font=lf)
    d.text((x0, y0), label, font=lf, fill=NAVY if ver2 else RED)
    tx = x0 + lw
    tw = col_w - lw
    hl = fit_lines(d, head, font(SANS_B, 8), tw, 1)
    d.text((tx, y0), hl[0], font=font(SANS_B, 8), fill=INK)
    ctext = clause + " \u2014 " + src + ("" if ver2 else " [REPORTED]")
    cl = fit_lines(d, ctext, font(SANS, 8), tw, 1)
    d.text((tx, y0 + 10), cl[0], font=font(SANS, 8), fill=MUTED)

# --- footer (985..1020) ---
rule(d, 14, W - 14, 985)
d.text((14, 990),
       "Compiled Fri 27 Nov 2026 from Reuters, AP, AFP, BBC, NZ Electoral Commission, US State Dept + 13 more.",
       font=font(SANS, 8), fill=MUTED)
d.text((14, 1002),
       "Asia Fri morning (AP/Morningstar): Nikkei +0.7%, Kospi +2.2%, Hang Seng +0.4%. International news only.",
       font=font(SANS, 8), fill=MUTED)

img.save("entry.png", optimize=True)
data = open("entry.png", "rb").read()
print(f"entry.png: {len(data)} bytes, {img.size[0]}x{img.size[1]}, "
      f"sha256={hashlib.sha256(data).hexdigest()}")
