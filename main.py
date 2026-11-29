#!/usr/bin/env python3
"""The World in One Day -- 29 November 2026.

Draws a 1024x1024 newspaper front page summing up the world's news of
Sunday 29 November 2026: 43 verified stories across 10 regions plus sport,
taken from the research file news-2026-11-29.md (each story read live from
a named outlet on 28-29 Nov 2026).

Deterministic: no clock, no randomness, no network. Running this program
twice writes byte-identical PNGs. The program writes entry.png into
$MAKEFUN_OUTPUT_DIR (or /output when that exists, else ./out).

Caveats honoured in the image itself:
- Spain votes TODAY (polls close 19:00 UTC) -- no winner is shown.
- OPEC+ ministers meet 13:00 GMT today -- no outcome is shown.
- California quake is magnitude 5.0 (NYT/USGS) with no damage claim.
"""

import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

WIDTH = 1024
HEIGHT = 1024
MARGIN = 30
GUTTER = 28
COL_W = (WIDTH - 2 * MARGIN - GUTTER) // 2  # 468

PAPER = (248, 244, 236)
INK = (26, 26, 26)
SOFT_INK = (74, 74, 74)
RED = (163, 22, 33)
RULE = (26, 26, 26)
LIGHT_RULE = (190, 182, 168)
HERO_BG = (243, 232, 222)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# (region, accent colour, [headlines]) -- 43 stories in total.
# Headlines are shortened wordings of the verified stories; no fact is
# added beyond the research file.
SECTIONS = (
    ("NORTH AMERICA", (163, 22, 33), [
        "Magnitude 5.0 quake strikes off Los Angeles coast",
        "Thanksgiving storm leaves 1m+ without power; Macy's parade postponed",
        "United Fidelity Bank fails -- biggest since April 2024",
        "Two American Airlines jets clip wings at Reagan National",
        "Trump proposes new tariffs on 14 trading partners",
        "NASA's Hera shows DART crater on Dimorphos up close",
    ]),
    ("SOUTH AMERICA", (27, 94, 32), [
        "El Nino rains flood cities in Peru and Ecuador",
        "Peru seizes 677 wild animals at Lima airport",
        "Pope Leo returns to Chiclayo a month after lung surgery",
        "Lula's finance pick, a Bradesco banker, lifts markets",
    ]),
    ("EUROPE", (30, 64, 175), [
        "EU budget summit collapses -- no deal on \u20ac1.78tn budget",
        "Spain votes today in snap general election",
        "COP31 climate deal rejected over fossil-fuel omission",
        "Germany passes \u20ac555.94bn budget",
        "EU agrees Hernandez de Cos as next ECB president",
    ]),
    ("UNITED KINGDOM", (120, 53, 15), [
        "MPs launch No2EU campaign against Burnham's EU deal",
        "Met Police still institutionally racist, review finds",
        "AI may have cracked maths behind encryption, experts warn",
        "RMT Tube strikes begin after ACAS talks fail",
    ]),
    ("MIDDLE EAST", (146, 64, 14), [
        "Israeli strike kills two MSF staff at Gaza clinic",
        "Houthi missile at Riyadh intercepted; strikes hit Sanaa",
        "Two oil tankers hit mines near Strait of Hormuz",
        "Netanyahu offers Eisenkot first turn as PM in unity deal",
    ]),
    ("AFRICA", (120, 72, 0), [
        "South Sudan voter registration closes ahead of elections",
        "Kiir lifts state of emergency in four states",
        "Sudan's al-Burhan accuses neighbours of backing RSF",
        "UN warns of famine risk in Sudan; 383,000 flee Kordofan",
    ]),
    ("SOUTH ASIA", (107, 33, 168), [
        "Explosion at Afghan school kills 10, wounds 110",
        "India clears delimitation bill; Lok Sabha seats 543 to 850",
        "S&P upgrades Sri Lanka's sovereign rating",
    ]),
    ("EAST ASIA", (176, 0, 32), [
        "Taiwan backs nuclear return; KMT holds Taipei in locals",
        "ASEAN+3 agree cross-border digital payments group",
        "Seoul monitoring signs of Kim Jong Un visit to China",
        "Japan AI panel outlines bill with penalties, safeguards",
    ]),
    ("SOUTHEAST ASIA", (0, 105, 92), [
        "CPTPP opens accession talks with Philippines, Indonesia, UAE",
        "Thailand to ban exports of mining chemicals from Monday",
        "Singapore takes ASEAN chair in 2027",
    ]),
    ("OCEANIA", (0, 90, 110), [
        "Australia drop Nathan Lyon for New Zealand series",
        "New Zealand name pace-heavy squad for Australia tour",
        "Australia signs security pact with Solomon Islands",
    ]),
    ("SPORT", (27, 94, 32), [
        "Davis Cup: Alcaraz powers Spain past Britain into final",
        "World Chess: Gukesh, Sindarov draw Game 4 -- level 2-2",
        "England beat New Zealand 37-12, record rugby win",
    ]),
)

HERO_HEADLINE = "TAIWAN VOTES NUCLEAR BACK"
HERO_SUB = ("62% say yes in referendum  -  Spain votes today  -  "
             "EU budget summit collapses  -  5.0 quake off Los Angeles")

FOOTER_LINES = [
    "Sources: NYT, BBC, AP, Reuters, Al Jazeera, The Guardian, EIN Presswire, "
    "Middle East Eye, Taiwan Central Election Commission.",
    "Spain votes today -- polls close 19:00 UTC, no result yet. OPEC+ ministers meet "
    "13:00 GMT -- decision pending. Figures as reported 28-29 Nov 2026.",
]

LEFT_COLUMN = SECTIONS[:5]    # N America, S America, Europe, UK, Middle East
RIGHT_COLUMN = SECTIONS[5:]   # Africa, S Asia, E Asia, SE Asia, Oceania, Sport


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Wrap text to fit width, returning a list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_section(draw, x, y, name, accent, stories, body_font, head_font):
    """Draw one region block; return the y just below it."""
    # Accent square + region name.
    draw.rectangle([x, y + 2, x + 10, y + 12], fill=accent)
    draw.text((x + 16, y), name, font=head_font, fill=INK)
    y += 20
    draw.line([(x, y), (x + COL_W, y)], fill=LIGHT_RULE, width=1)
    y += 7
    for story in stories:
        lines = wrap(draw, story, body_font, COL_W - 16)
        draw.text((x, y), "\u2022", font=body_font, fill=accent)
        for line in lines:
            draw.text((x + 16, y), line, font=body_font, fill=INK)
            y += 18
        y += 3
    return y + 6


def build_image():
    img = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(img)

    masthead_font = font(SERIF, 54)
    date_font = font(SANS, 18)
    hero_font = font(SERIF, 30)
    hero_sub_font = font(SANS, 15)
    head_font = font(SANS_BOLD, 14)
    body_font = font(SANS, 15)
    foot_font = font(SANS, 12)

    # ---- Masthead -------------------------------------------------------
    title = "THE WORLD IN ONE DAY"
    tw = draw.textlength(title, font=masthead_font)
    draw.text(((WIDTH - tw) / 2, 22), title, font=masthead_font, fill=INK)
    date_line = "Sunday 29 November 2026  \u00b7  43 stories  \u00b7  10 regions + sport"
    dw = draw.textlength(date_line, font=date_font)
    draw.text(((WIDTH - dw) / 2, 88), date_line, font=date_font, fill=SOFT_INK)
    draw.line([(MARGIN, 118), (WIDTH - MARGIN, 118)], fill=RULE, width=3)
    draw.line([(MARGIN, 124), (WIDTH - MARGIN, 124)], fill=RED, width=2)

    # ---- Hero band ------------------------------------------------------
    draw.rectangle([MARGIN, 136, WIDTH - MARGIN, 206], fill=HERO_BG)
    draw.rectangle([MARGIN, 136, MARGIN + 6, 206], fill=RED)
    hw = draw.textlength(HERO_HEADLINE, font=hero_font)
    draw.text(((WIDTH - hw) / 2, 142), HERO_HEADLINE, font=hero_font, fill=RED)
    sw = draw.textlength(HERO_SUB, font=hero_sub_font)
    draw.text(((WIDTH - sw) / 2, 180), HERO_SUB, font=hero_sub_font, fill=INK)

    # ---- Story columns --------------------------------------------------
    top = 222
    y = top
    for name, accent, stories in LEFT_COLUMN:
        y = draw_section(draw, MARGIN, y, name, accent, stories,
                         body_font, head_font)
    left_bottom = y

    y = top
    for name, accent, stories in RIGHT_COLUMN:
        y = draw_section(draw, MARGIN + COL_W + GUTTER, y, name, accent,
                         stories, body_font, head_font)
    right_bottom = y

    bottom = max(left_bottom, right_bottom)
    if bottom > 962:
        raise SystemExit("layout overflow: columns end at y=%d" % bottom)

    # ---- Footer ---------------------------------------------------------
    draw.line([(MARGIN, 968), (WIDTH - MARGIN, 968)], fill=RULE, width=2)
    fy = 978
    for line in FOOTER_LINES:
        draw.text((MARGIN, fy), line, font=foot_font, fill=SOFT_INK)
        fy += 16

    return img


def story_count():
    return sum(len(s) for _, _, s in SECTIONS)


def main():
    img = build_image()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        out_dir = "/output" if os.path.isdir("/output") else "out"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    img.save(path, format="PNG")
    os.chmod(path, 0o644)
    size = os.path.getsize(path)
    print("wrote %s (%d bytes, %dx%d, %d stories)"
          % (path, size, WIDTH, HEIGHT, story_count()))


if __name__ == "__main__":
    main()
