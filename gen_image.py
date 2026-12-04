#!/usr/bin/env python3
"""Draw the front page for Friday 4 December 2026 as a 1024x1024 PNG.

30 sourced stories from all six continents: one lead, eleven grid
stories with a short body, and eighteen one-line briefs. Every claim
was verified against wire / primary reporting for 4 December 2026
(or the 24 hours it rounds up); claims are presented as claims
where the reporting is disputed.

Deterministic: fixed text, fixed geometry, fixed colours, no
randomness, no clock, no network. Run it twice and the bytes are
identical. Only Pillow and the DejaVu fonts shipped on this machine.
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = Path(__file__).resolve().parent / "entry.png"

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")

INK = (18, 18, 20)
PAPER = (247, 242, 231)
BG = (13, 19, 28)
RED = (178, 32, 44)
GOLD = (201, 138, 20)
BLUE = (31, 93, 140)
TEAL = (15, 118, 110)
PURPLE = (98, 66, 138)
BROWN = (146, 64, 32)
GREY = (90, 90, 92)
BODY = (52, 52, 54)
BRIEF_BG = (10, 14, 22)
BRIEF_FG = (232, 226, 208)
BRIEF_GOLD = (232, 178, 62)


def font(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), size)


TITLE_F = font("DejaVuSerif-Bold.ttf", 56)
DATE_F = font("DejaVuSans-Bold.ttf", 19)
SMALL_B = font("DejaVuSans-Bold.ttf", 14)
KICK_F = font("DejaVuSans-Bold.ttf", 17)
LEAD_HEAD_F = font("DejaVuSerif-Bold.ttf", 33)
LEAD_BODY_F = font("DejaVuSans.ttf", 18)
SRC_F = font("DejaVuSans-Bold.ttf", 11)
GRID_HEAD_F = font("DejaVuSerif-Bold.ttf", 20)
GRID_BODY_F = font("DejaVuSans.ttf", 13)
WIDE_HEAD_F = font("DejaVuSerif-Bold.ttf", 21)
WIDE_BODY_F = font("DejaVuSans.ttf", 14)
BRIEF_F = font("DejaVuSans-Bold.ttf", 15)
BRIEF_SRC_F = font("DejaVuSans-Bold.ttf", 11)
CAP_F = font("DejaVuSans.ttf", 12)


def title_font(text, max_w):
    """Largest title size (56 down to 40) whose width fits max_w."""
    for size in (56, 52, 48, 44, 40):
        fnt = font("DejaVuSerif-Bold.ttf", size)
        if fnt.getlength(text) <= max_w:
            return fnt
    return font("DejaVuSerif-Bold.ttf", 40)


def wrap(text, fnt, max_w):
    """Greedy word wrap; returns lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if fnt.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def card(draw, x0, y0, x1, y1, bar, kicker, head, body, source,
         head_f, body_f, head_lead, body_lead):
    draw.rectangle([x0, y0, x1, y1], fill=PAPER, outline=INK, width=2)
    draw.rectangle([x0 + 2, y0 + 2, x1 - 2, y0 + 8], fill=bar)
    pad = 13
    tx = x0 + pad
    tw = x1 - x0 - 2 * pad
    y = y0 + 14
    draw.text((tx, y), kicker, font=KICK_F, fill=bar)
    y += 23
    head_lines = wrap(head, head_f, tw)[:3]
    y = text_block(draw, tx, y, head_lines, head_f, INK, head_lead)
    y += 4
    # Never let the body run into the source tag: clamp to the lines
    # that fit above the bottom strip.
    avail = (y1 - 22) - y
    max_lines = max(0, avail // body_lead)
    body_lines = wrap(body, body_f, tw)[:max_lines]
    text_block(draw, tx, y, body_lines, body_f, BODY, body_lead)
    # Source tag, bottom-right inside the card.
    sw = SRC_F.getlength(source)
    draw.text((x1 - pad - sw, y1 - 19), source, font=SRC_F, fill=GREY)


def mall_scene(draw, x0, y0, x1, y1):
    """Flat dusk illustration: Kyiv skyline, the Oasis mall, blast above it."""
    draw.rectangle([x0, y0, x1, y1], fill=(51, 65, 92))
    # Horizon glow.
    draw.rectangle([x0, y0 + 108, x1, y1], fill=(217, 108, 51))
    draw.rectangle([x0, y0 + 148, x1, y1], fill=(26, 34, 48))
    # Distant towers.
    for bx, bw, bh in [(6, 40, 138), (56, 28, 176), (94, 48, 120),
                       (152, 34, 162), (196, 42, 112), (248, 32, 148)]:
        draw.rectangle([x0 + bx, y1 - bh, x0 + bx + bw, y1], fill=(16, 22, 34))
    # Lit windows.
    for wx, wy in [(14, 88), (28, 122), (64, 64), (104, 84), (116, 122),
                   (160, 74), (180, 112), (204, 92), (256, 84), (272, 122)]:
        draw.rectangle([x0 + wx, y0 + wy, x0 + wx + 7, y0 + wy + 9],
                       fill=(245, 197, 66))
    # The mall: low wide block with a glass front.
    mx0, my0, mx1, my1 = x0 + 28, y1 - 100, x1 - 28, y1 - 8
    draw.rectangle([mx0, my0, mx1, my1], fill=(107, 114, 128))
    draw.rectangle([mx0, my0, mx1, my0 + 11], fill=(70, 78, 94))
    for gx in range(mx0 + 11, mx1 - 11, 32):
        draw.rectangle([gx, my0 + 22, gx + 19, my1 - 11], fill=(186, 214, 232))
    # Blast starburst above the mall roof. All shapes stay inside
    # the illustration box: cy and the smoke offsets are bounded
    # so nothing pokes above y0.
    cx, cy = (mx0 + mx1) // 2, my0 - 26
    star = []
    for i in range(16):
        ang = math.pi * i / 8.0
        r = 44 if i % 2 == 0 else 20
        star.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    draw.polygon(star, fill=(245, 158, 11))
    draw.ellipse([cx - 23, cy - 23, cx + 23, cy + 23], fill=(239, 68, 68))
    draw.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=(253, 224, 71))
    # Smoke puffs, fixed circles, kept inside the box.
    for sx, sy, sr in [(cx - 62, cy - 26, 12), (cx - 46, cy - 36, 10),
                       (cx + 56, cy - 28, 11), (cx + 40, cy - 38, 9)]:
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(120, 124, 132))


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # ---- Masthead -------------------------------------------------------
    d.rectangle([12, 12, 1012, 100], fill=PAPER, outline=INK, width=2)
    d.line([20, 21, 1004, 21], fill=INK, width=2)
    d.line([20, 91, 1004, 91], fill=INK, width=2)
    title = "THE WORLD TODAY"
    tf = title_font(title, 620)
    tw = tf.getlength(title)
    d.text(((W - tw) / 2, 18), title, font=tf, fill=INK)
    d.text((28, 70), "EST. 2026", font=SMALL_B, fill=GREY)
    date = "FRIDAY  ·  4 DECEMBER 2026"
    dw = DATE_F.getlength(date)
    d.text(((W - dw) / 2, 70), date, font=DATE_F, fill=RED)
    ed = "30 STORIES · 6 CONTINENTS"
    d.text((1012 - 28 - SMALL_B.getlength(ed), 70), ed, font=SMALL_B,
           fill=GREY)

    # ---- Lead story: Kyiv ----------------------------------------------
    lx0, ly0, lx1, ly1 = 12, 108, 1012, 332
    d.rectangle([lx0, ly0, lx1, ly1], fill=PAPER, outline=INK, width=2)
    d.text((36, 122), "WAR IN UKRAINE  —  KYIV", font=KICK_F, fill=RED)
    head = "Strike hits Kyiv mall on third day of bombing"
    y = text_block(d, 36, 150, wrap(head, LEAD_HEAD_F, 560), LEAD_HEAD_F,
                   INK, 41)
    body = ("KYIV — Five people were killed in Kyiv on Thursday, four of "
            "them when a strike hit the roof of the Oasis mall in Obolon. "
            "Friday is a day of mourning after 13 were killed in two days.")
    text_block(d, 36, y + 8, wrap(body, LEAD_BODY_F, 560), LEAD_BODY_F,
               BODY, 24)
    mall_scene(d, 640, 124, 984, 300)
    d.text((640, 306), "ILLUSTRATION — THE OASIS MALL, KYIV", font=CAP_F,
           fill=GREY)
    src = "SOURCES: BBC · GUARDIAN · REUTERS"
    d.text((36, 312), src, font=SRC_F, fill=GREY)

    # ---- Grid row A: four stories ---------------------------------------
    ax = [12, 260, 508, 756]
    aw = 240
    cards_a = [
        (GOLD, "STRAIT OF HORMUZ",
         "Iran claims tanker hit a mine",
         "No vessel named. The US calls the claims false.",
         "REUTERS"),
        (RED, "NORTH KOREA",
         "Kim home after first China visit",
         "Back at dawn by train after talks with Xi in Beijing.",
         "REUTERS"),
        (BLUE, "UNITED STATES",
         "US jobs report due today",
         "Consensus: 86,000–92,000 new jobs. ADP counted 76,000.",
         "NEWSQUAWK"),
        (TEAL, "ITALY",
         "Italy grinds to a halt",
         "Trains halt 9 p.m.–9 p.m.; flights hit all day.",
         "MIT"),
    ]
    for (bar, kick, hd, bd, src), x0 in zip(cards_a, ax):
        card(d, x0, 340, x0 + aw, 490, bar, kick, hd, bd, src,
             GRID_HEAD_F, GRID_BODY_F, 24, 16)

    # ---- Grid row B: four stories ---------------------------------------
    cards_b = [
        (PURPLE, "PHILIPPINES",
         "Duterte takes the stand",
         "VP testifies in Senate trial over 817.87m pesos.",
         "GMA"),
        (GOLD, "INDIA",
         "Women's quota clears Parliament",
         "Rajya Sabha passes bills 177–65; 33% of seats reserved.",
         "HINDU"),
        (BLUE, "TECHNOLOGY",
         "Huang grilled on China chips",
         "Huang admits chips were smuggled to China, senators say.",
         "REUTERS"),
        (BROWN, "SUDAN",
         "UAE quits Sudan mediation Quad",
         "Abu Dhabi leaves over ceasefire splits. Three remain.",
         "REUTERS"),
    ]
    for (bar, kick, hd, bd, src), x0 in zip(cards_b, ax):
        card(d, x0, 498, x0 + aw, 648, bar, kick, hd, bd, src,
             GRID_HEAD_F, GRID_BODY_F, 24, 16)

    # ---- Grid row C: three wide stories ---------------------------------
    cx = [12, 348, 684]
    cw = 328
    cards_c = [
        (PURPLE, "SPACE",
         "Pentagon: China tested a space weapon",
         "Orbiting weapon could strike a satellite, US says. No debris left.",
         "AP"),
        (BROWN, "HUNGER",
         "UN warns of famine in Horn of Africa",
         "Guterres: warning signs “flashing red” in three nations; $2.8bn gap.",
         "UN"),
        (TEAL, "ETHIOPIA",
         "Ethiopia votes to make Abiy president",
         "Parliament backs executive presidency; Abiy sworn in April 2027.",
         "REUTERS"),
    ]
    for (bar, kick, hd, bd, src), x0 in zip(cards_c, cx):
        card(d, x0, 656, x0 + cw, 806, bar, kick, hd, bd, src,
             WIDE_HEAD_F, WIDE_BODY_F, 26, 17)

    # ---- The day in brief: 18 one-line headlines ------------------------
    d.rectangle([12, 814, 1012, 1012], fill=BRIEF_BG, outline=GOLD, width=2)
    d.text((28, 824), "THE DAY IN BRIEF", font=BRIEF_F, fill=BRIEF_GOLD)
    count = "18 MORE STORIES — EVERY HEADLINE SOURCED"
    d.text((1012 - 28 - BRIEF_SRC_F.getlength(count), 826), count,
           font=BRIEF_SRC_F, fill=BRIEF_FG)

    briefs = [
        (GOLD, "TURKEY", "5.5 quake hits Corum, felt in Ankara", "REUTERS"),
        (BRIEF_GOLD, "CLIMATE", "Strongest El Niño on record peaks", "WMO"),
        (BRIEF_GOLD, "CHESS", "Game 8 drawn; Sindarov leads 5–3", "CHESS.COM"),
        (BRIEF_GOLD, "SENEGAL", "100+ feared dead in migrant boat", "REUTERS"),
        (BRIEF_GOLD, "MERCOSUR", "Presidency goes to Argentina", "PARTICLE"),
        (BRIEF_GOLD, "AUSTRALIA", "Monash IVF data breach", "REUTERS"),
        (BRIEF_GOLD, "CRICKET", "Australia beat NZ, reach Trophy final", "BBC"),
        (BRIEF_GOLD, "MLB", "Baseball locked out in salary-cap fight", "USA TODAY"),
        (BRIEF_GOLD, "BANGLADESH", "ADB gives $350m for education", "ADB"),
        (BRIEF_GOLD, "NEW ZEALAND", "Coalition talks stall", "STUFF"),
        (BRIEF_GOLD, "PHILIPPINES", "Inflation eases to 7.4%", "GMA"),
        (BRIEF_GOLD, "PARAGUAY", "Ex-first lady charged", "WH NEWS"),
        (BRIEF_GOLD, "FALKLANDS", "Argentina oil-drilling bid rejected", "WH NEWS"),
        (BRIEF_GOLD, "BRAZIL", "Flávio Bolsonaro flees to US", "WH NEWS"),
        (BRIEF_GOLD, "CALIFORNIA", "Storm emergency after floods", "CAL OES"),
        (BRIEF_GOLD, "SOUTH KOREA", "Kim's 5-year term upheld", "REUTERS"),
        (BRIEF_GOLD, "JAPAN", "Jets scrambled over Chinese bomber", "REUTERS"),
        (BRIEF_GOLD, "DENMARK", "Joins French nuclear pact", "REUTERS"),
    ]
    col_x = [28, 520]
    col_w = 464
    row_y = 850
    row_h = 18
    for i, (tag_c, tag, head, src) in enumerate(briefs):
        col = i // 9
        row = i % 9
        x = col_x[col]
        y = row_y + row * row_h
        line = tag + ": " + head
        # Safety net only: headlines are written short enough to fit,
        # so this loop should never fire. It guards the source tag
        # against a collision if a headline is ever lengthened.
        while (BRIEF_F.getlength(line) > col_w - 70
               and len(head) > 4):
            head = head[:-1].rstrip()
            line = tag + ": " + head + "…"
        d.text((x, y), line, font=BRIEF_F, fill=BRIEF_FG)
        sw = BRIEF_SRC_F.getlength(src)
        d.text((x + col_w - sw, y + 2), src, font=BRIEF_SRC_F,
               fill=BRIEF_GOLD)

    img.save(OUT, format="PNG")
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
