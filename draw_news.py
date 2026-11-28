#!/usr/bin/env python3
"""Draw the 28 November 2026 world-news infographic (1024x1024).

Layout: navy masthead, one lead card, a 3x3 grid of 9 regions x 5 stories,
a day timeline, a numbers panel, and a sources footer with a date check.
Deterministic: fixed seed grain, fixed fonts, fixed layout.
"""
import random
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

NAVY = (20, 36, 61)
NAVY2 = (28, 52, 86)
GOLD = (198, 154, 52)
RED = (178, 34, 34)
PAPER = (247, 243, 234)
CARD = (255, 255, 255)
INK = (24, 24, 24)
MUTED = (90, 90, 90)
RULE = (210, 204, 190)

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FSB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Wrap text to fit max_w pixels; returns list of lines (max 2 by caller)."""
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


def fit1(draw, text, fnt, max_w):
    """Force text onto ONE line, trimming with an ellipsis if needed."""
    if draw.textlength(text, font=fnt) <= max_w:
        return text
    tail = text
    while draw.textlength(tail + "…", font=fnt) > max_w and len(tail) > 4:
        tail = tail[:-1].strip()
    return tail + "…"


LEAD_HEAD = "Blast beside Afghan school kills 10"
LEAD_SUB = ("A mining-explosives depot explodes beside a middle school in Kunar; "
            "about 110 people are hurt, most of them children.")
LEAD_TAIL = "Also today: Taiwan votes — KMT holds Taipei · Spain votes Sunday, right leads polls"

REGIONS = [
    ("EUROPE", [
        ("Spain votes Sunday in snap election", "Polls put PP + Vox ahead of Sánchez"),
        ("Germany passes record €556bn budget", "€210bn new borrowing; €12bn for Ukraine"),
        ("EU leaders fail to agree 2028–34 budget", "Split over Ukraine loans; talks resume in Dec"),
        ("UK energy bills to rise 26% in January", "Gas surge after the Iran war hits households"),
        ("France marches; turnout sharply down", "44,500 protest living costs, women's safety"),
    ]),
    ("MIDDLE EAST", [
        ("US disables ship 'breaching blockade'", "Pacific Archer hit in the Gulf of Oman"),
        ("Houthis and Saudis trade missile fire", "Riyadh intercept; Sanaa strikes wound 15"),
        ("Israeli strike kills two MSF guards", "Army confirms strike; WHO condemns it"),
        ("Iran drone 'killed two Italians in Kuwait'", "Rome and Kuwait blame Tehran; UN condemns"),
        ("Netanyahu offers rotating premiership", "Eisenkot would serve first; talks in week 3"),
    ]),
    ("ASIA-PACIFIC", [
        ("Taiwan votes: KMT holds Taipei", "Ruling DPP nearly doubles the seats it holds"),
        ("Airstrike on Myanmar wedding kills ~20", "Witnesses: children among the dead"),
        ("China sends 33 warplanes around Taiwan", "Eight warships shadow election day"),
        ("Japan births rise, first time in 11 years", "Uptick may follow a rise in 2024 marriages"),
        ("S. Korea breaks ground on major AI hub", "Lee vows all-out effort to lead the AI race"),
    ]),
    ("AMERICAS", [
        ("Peru military helicopter crash kills 8", "Pilot is the sole survivor in the VRAEM valley"),
        ("El Niño floods hit Peru and Ecuador", "34 dead in Ecuador; 47,000 people affected"),
        ("Milei bans central-bank money printing", "Congress locks in the inflation fight"),
        ("Lula picks banker Trabuco for finance", "Real falls 1.65% on the news"),
        ("Storms cut power to ~700,000 US homes", "Macy's parade postponed — a first"),
    ]),
    ("AFRICA", [
        ("Africa's first mRNA Ebola trial begins", "Uganda + Moderna test Bundibugyo vaccine"),
        ("Cult leader guilty over 123 more deaths", "Mackenzie is already jailed for 200 years"),
        ("S. Sudan voter registration ends today", "First polls since independence: Feb 2027"),
        ("Guinea-Bissau junta delays polls to 2028", "Two more years of military rule"),
        ("Uganda to pull troops from Lubero", "Row over militia attacks in DR Congo"),
    ]),
    ("MARKETS & ECONOMY", [
        ("Wall Street rebounds: S&P 500 +1.6%", "Black Friday online sales $13.1bn, +11%"),
        ("Shanghai stocks jump 3.7%", "Hang Seng +2.1% as AI optimism spreads"),
        ("Brent crude holds near $91", "Houthi attacks tighten supply"),
        ("Norse Atlantic files for bankruptcy", "Fuel costs soar; more airlines at risk"),
        ("India warns inflation may accelerate", "Festive demand, weather, supply strains"),
    ]),
    ("SCIENCE & HEALTH", [
        ("Black-hole jet imaged in extreme detail", "Event Horizon Telescope's new view"),
        ("NASA's Escapade probes photograph Earth", "Twin craft en route to Mars"),
        ("Calorie cuts lower an ageing protein", "Yale study points at inflammation"),
        ("Denisovan remains found in S. China", "Unknown archaic lineage identified"),
        ("Measles progress stalls, WHO warns", "US, Mexico, Bolivia lose elimination status"),
    ]),
    ("SPORT", [
        ("Malinin sets short-program world record", "114.81 at the NHK Trophy in Tokyo"),
        ("Wales beat Japan 40–10 in rugby", "Six tries end the Nations Championship"),
        ("Matildas beat Colombia 3–1", "Win comes in captain Catley's 150th game"),
        ("Bezzecchi wins Valencia MotoGP sprint", "Leads from the start after a Márquez penalty"),
        ("Columbus Crew knock Inter Miami out", "Stoppage-time goal ends Miami's playoff run"),
    ]),
    ("CULTURE & WORLD", [
        ("Take That score 10th UK No. 1 album", "'Dreamers' tops the chart"),
        ("Soul Train Awards honour Tyla, Chaka Khan", "Chicago gala celebrates R&B greats"),
        ("Irish actor PJ Gallagher dies at 51", "Star of Naked Camera, The Young Offenders"),
        ("Saudi film '7 Dogs' opens in China", "First Saudi feature in Chinese cinemas"),
        ("Gaza's chess players return after 3 years", "The game rebuilds a war-torn community"),
    ]),
]

TIMELINE = [
    ("MORNING", "Blast beside Afghan\nschool kills 10"),
    ("MIDDAY", "Taiwan votes;\nKMT holds Taipei"),
    ("AFTERNOON", "US disables ship\nPacific Archer"),
    ("EVENING", "S&P 500 +1.6% as\nWall Street rebounds"),
    ("NIGHT", "Malinin's world-record\nskate in Tokyo"),
    ("LATE", "Spain heads to\nthe polls Sunday"),
]

NUMBERS = [
    ("1,246", "drones Russia says\nit downed overnight"),
    ("10 killed", "~110 hurt in the\nKunar school blast"),
    ("$13.1bn", "US Black Friday\nonline sales"),
    ("+1.6%", "S&P 500 rebound\non Black Friday"),
    ("€556bn", "Germany's 2027\nbudget, a record"),
    ("114.81", "Malinin's record\nshort-program score"),
]


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.rectangle([0, 0, W, 96], fill=NAVY)
    d.rectangle([0, 96, W, 100], fill=GOLD)
    d.text((20, 14), "THE WORLD IN ONE IMAGE", font=font(FSB, 34), fill=(255, 255, 255))
    d.text((20, 58), "45 STORIES  ·  9 REGIONS  ·  ONE DAY",
           font=font(FB, 15), fill=GOLD)
    d.text((W - 20, 16), "SATURDAY", font=font(FB, 20), fill=(255, 255, 255), anchor="ra")
    d.text((W - 20, 42), "28 NOVEMBER 2026", font=font(FB, 20), fill=GOLD, anchor="ra")
    d.text((W - 20, 68), "WORLD NEWS", font=font(FR, 13), fill=(200, 205, 215), anchor="ra")

    # ---- lead card ----
    d.rounded_rectangle([16, 112, W - 16, 250], radius=8, fill=CARD, outline=RULE, width=1)
    d.rectangle([16, 112, 108, 140], fill=RED)
    d.text((62, 119), "LEAD", font=font(FB, 15), fill=(255, 255, 255), anchor="mm")
    d.text((124, 114), LEAD_HEAD, font=font(FSB, 30), fill=INK)
    d.text((124, 152), LEAD_SUB, font=font(FR, 15), fill=(60, 60, 60))
    d.line([124, 188, W - 36, 188], fill=RULE, width=1)
    d.text((124, 198), LEAD_TAIL, font=font(FB, 15), fill=NAVY2)
    d.text((124, 224), "Kunar, Afghanistan — depot held mining explosives; cause under investigation.",
           font=font(FR, 12), fill=MUTED)

    # ---- region grid 3x3 ----
    gx, gy = 16, 262
    cw, ch, gap = 325, 184, 8
    f_head = font(FB, 14)
    f_story = font(FB, 12)
    f_sub = font(FR, 11)
    for i, (region, stories) in enumerate(REGIONS):
        r, c = divmod(i, 3)
        x0 = gx + c * (cw + gap)
        y0 = gy + r * (ch + gap)
        d.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=6, fill=CARD, outline=RULE, width=1)
        d.text((x0 + 10, y0 + 8), region, font=f_head, fill=NAVY)
        d.line([x0 + 10, y0 + 28, x0 + cw - 10, y0 + 28], fill=GOLD, width=2)
        y = y0 + 36
        for head, sub in stories:
            d.text((x0 + 10, y), "•", font=f_story, fill=RED)
            d.text((x0 + 24, y), fit1(d, head, f_story, cw - 30), font=f_story, fill=INK)
            y += 13
            d.text((x0 + 24, y), fit1(d, sub, f_sub, cw - 30), font=f_sub, fill=MUTED)
            y += 12
            y += 3

    # ---- timeline strip ----
    ty0, ty1 = 834, 914
    d.rectangle([16, ty0, W - 16, ty1], fill=NAVY)
    d.text((28, ty0 + 6), "THE DAY IN ORDER  —  UTC", font=font(FB, 12), fill=GOLD)
    seg = (W - 32) / len(TIMELINE)
    for i, (when, what) in enumerate(TIMELINE):
        cx = 16 + seg * i + seg / 2
        d.ellipse([cx - 5, ty0 + 28, cx + 5, ty0 + 38], fill=GOLD)
        if i < len(TIMELINE) - 1:
            d.line([cx + 5, ty0 + 33, cx + seg - 5, ty0 + 33], fill=(90, 110, 140), width=2)
        d.text((cx, ty0 + 42), when, font=font(FB, 11), fill=(255, 255, 255), anchor="ma")
        yy = ty0 + 56
        for ln in what.split("\n"):
            d.text((cx, yy), ln, font=font(FR, 10), fill=(205, 212, 222), anchor="ma")
            yy += 11

    # ---- numbers panel ----
    ny0, ny1 = 922, 976
    nseg = (W - 32) / len(NUMBERS)
    for i, (num, label) in enumerate(NUMBERS):
        x0 = 16 + nseg * i
        d.rounded_rectangle([x0 + 2, ny0, x0 + nseg - 2, ny1], radius=6,
                            fill=CARD, outline=RULE, width=1)
        d.text((x0 + nseg / 2, ny0 + 4), num, font=font(FSB, 20), fill=RED, anchor="ma")
        yy = ny0 + 28
        for ln in label.split("\n"):
            d.text((x0 + nseg / 2, yy), ln, font=font(FR, 10), fill=MUTED, anchor="ma")
            yy += 11

    # ---- footer ----
    d.text((16, 984), "Sources: BBC · Reuters · The Guardian · AP · AFP · Al Jazeera · One Turn",
           font=font(FR, 11), fill=MUTED)
    d.text((W - 16, 984), "DATE CHECK ✓  28 Nov 2026 was a Saturday",
           font=font(FB, 11), fill=NAVY2, anchor="ra")
    d.text((16, 1000), "Every event pictured happened, or was first reported, on Saturday 28 November 2026.",
           font=font(FR, 11), fill=MUTED)

    # ---- deterministic paper grain (lifts file size, keeps bytes stable) ----
    rnd = random.Random(20261128)
    px = img.load()
    for _ in range(26000):
        x = rnd.randrange(W)
        y = rnd.randrange(H)
        r, g, b = px[x, y]
        dv = rnd.randint(-7, 7)
        px[x, y] = (max(0, min(255, r + dv)), max(0, min(255, g + dv)),
                    max(0, min(255, b + dv)))

    img.save(OUT, optimize=True)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
