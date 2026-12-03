"""Draw the 3 December 2026 world-news poster (1024x1024 PNG).

Run:  python3 tools/make_image.py
Writes entry.png next to the repository root. Flat vector-style
newspaper front page, drawn with Pillow only. No network, no
timestamps, no randomness: the same script always writes the
same bytes.
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = Path(__file__).resolve().parent.parent / "entry.png"

PAPER = (247, 243, 234)
NAVY = (20, 33, 61)
NAVY2 = (42, 63, 95)
SLATE = (61, 90, 128)
RED = (193, 39, 45)
GOLD = (233, 164, 38)
ORANGE = (235, 110, 40)
INK = (32, 32, 32)
LINE = (216, 210, 196)
TEAL = (20, 102, 107)
TEAL_LT = (38, 140, 145)
WHITE = (255, 255, 255)
SMOKE = (150, 148, 140)
SKY = (16, 27, 51)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
BOLD = "DejaVuSans-Bold.ttf"
PLAIN = "DejaVuSans.ttf"


def font(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), size)


def wrap(draw, text, fnt, max_w):
    lines, cur = [], ""
    for word in text.split():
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


def text_block(draw, x, y, text, fnt, fill, max_w, leading):
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def kicker(draw, x, y, label, size=20):
    fnt = font(BOLD, size)
    draw.text((x, y), label, font=fnt, fill=RED)
    return y + size + 8


def story(draw, x, y, w, icon, icon_size, kicker_text, headline, deck):
    icon(draw, x, y, icon_size)
    tx = x + icon_size + 14
    tw = w - icon_size - 14
    y = kicker(draw, tx, y + 2, kicker_text, size=20)
    y = text_block(draw, tx, y, headline, font(BOLD, 30), NAVY,
                   tw, 38)
    text_block(draw, tx, y + 4, deck, font(PLAIN, 21), INK, tw, 28)


def star(draw, cx, cy, r_out, r_in, points, fill):
    pts = []
    for k in range(points * 2):
        r = r_out if k % 2 == 0 else r_in
        a = math.pi * k / points - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(pts, fill=fill)


# ---- detailed pictograms (flat shapes, drawn, no photos) ----

def icon_kyiv(draw, x, y, s=180):
    # night sky in three bands
    draw.rectangle([x, y, x + s, y + 0.45 * s], fill=SKY)
    draw.rectangle([x, y + 0.45 * s, x + s, y + 0.75 * s], fill=NAVY)
    draw.rectangle([x, y + 0.75 * s, x + s, y + s], fill=NAVY2)
    # stars
    for sx, sy, sr in [(0.12, 0.10, 2), (0.30, 0.06, 2), (0.55, 0.12, 2),
                       (0.85, 0.07, 2), (0.70, 0.18, 2), (0.42, 0.16, 2)]:
        draw.ellipse([x + sx * s - sr, y + sy * s - sr,
                      x + sx * s + sr, y + sy * s + sr], fill=GOLD)
    # searchlight beams
    draw.polygon([(x + 0.18 * s, y + s), (x + 0.30 * s, y + s),
                  (x + 0.52 * s, y + 0.22 * s)], fill=(233, 164, 38))
    draw.polygon([(x + 0.78 * s, y + s), (x + 0.88 * s, y + s),
                  (x + 0.62 * s, y + 0.18 * s)], fill=(233, 164, 38))
    # skyline: back row (lighter), front row (darker)
    back = [(0.05, 0.55, 0.14), (0.22, 0.45, 0.13), (0.40, 0.58, 0.15),
            (0.60, 0.48, 0.13), (0.78, 0.60, 0.14)]
    for bx, bh, bw in back:
        draw.rectangle([x + bx * s, y + s - 0.10 * s - bh * s,
                        x + (bx + bw) * s, y + s - 0.10 * s], fill=SLATE)
    front = [(0.10, 0.42, 0.11), (0.28, 0.62, 0.12), (0.48, 0.50, 0.11),
             (0.66, 0.70, 0.12), (0.84, 0.44, 0.10)]
    for bx, bh, bw in front:
        draw.rectangle([x + bx * s, y + s - 0.10 * s - bh * s,
                        x + (bx + bw) * s, y + s - 0.10 * s], fill=NAVY)
    # lit windows on front row
    for wx in range(int(x + 0.12 * s), int(x + 0.95 * s), int(0.09 * s)):
        for wy in range(int(y + s - 0.62 * s), int(y + s - 0.14 * s),
                        int(0.09 * s)):
            draw.rectangle([wx, wy, wx + 0.025 * s, wy + 0.035 * s],
                           fill=GOLD)
    # damaged building: jagged top, fire, smoke
    bx = x + 0.66 * s
    top = y + s - 0.10 * s - 0.70 * s
    draw.polygon([(bx, y + s - 0.10 * s), (bx, top + 0.10 * s),
                  (bx + 0.03 * s, top + 0.05 * s),
                  (bx + 0.06 * s, top + 0.11 * s),
                  (bx + 0.09 * s, top + 0.04 * s),
                  (bx + 0.12 * s, top + 0.10 * s),
                  (bx + 0.12 * s, y + s - 0.10 * s)], fill=(10, 17, 32))
    # flame
    fx, fy = bx + 0.06 * s, top + 0.02 * s
    draw.polygon([(fx - 0.07 * s, fy + 0.06 * s), (fx - 0.02 * s, fy - 0.06 * s),
                  (fx + 0.01 * s, fy - 0.01 * s), (fx + 0.05 * s, fy - 0.07 * s),
                  (fx + 0.08 * s, fy + 0.06 * s)], fill=ORANGE)
    draw.polygon([(fx - 0.035 * s, fy + 0.05 * s), (fx, fy - 0.03 * s),
                  (fx + 0.04 * s, fy + 0.05 * s)], fill=GOLD)
    # smoke puffs rising
    for sx, sy, sr in [(0.72, 0.16, 0.055), (0.76, 0.09, 0.07),
                       (0.70, 0.04, 0.05)]:
        draw.ellipse([x + sx * s - sr * s, y + sy * s - sr * s,
                      x + sx * s + sr * s, y + sy * s + sr * s],
                     fill=SMOKE)
    # blast star above the fire
    star(draw, x + 0.72 * s, y + 0.24 * s, 0.11 * s, 0.05 * s, 8, ORANGE)
    draw.ellipse([x + 0.72 * s - 0.035 * s, y + 0.24 * s - 0.035 * s,
                  x + 0.72 * s + 0.035 * s, y + 0.24 * s + 0.035 * s],
                 fill=GOLD)
    # ground
    draw.rectangle([x, y + s - 0.10 * s, x + s, y + s - 0.07 * s],
                   fill=GOLD)


def icon_coin(draw, x, y, s=88):
    draw.rectangle([x, y, x + s, y + s], fill=GOLD)
    # rising bars behind the coin
    for i, bh in enumerate([0.18, 0.30, 0.44]):
        bx = x + (0.60 + i * 0.13) * s
        draw.rectangle([bx, y + s - 0.10 * s - bh * s, bx + 0.09 * s,
                        y + s - 0.10 * s], fill=WHITE)
    draw.line([(x + 0.56 * s, y + 0.42 * s), (x + 0.92 * s, y + 0.18 * s)],
              fill=NAVY, width=4)
    # coin stack at the bottom left
    for i in range(2):
        cy = y + s - (0.16 + i * 0.07) * s
        draw.ellipse([x + 0.10 * s, cy - 0.045 * s, x + 0.42 * s,
                      cy + 0.045 * s], fill=NAVY)
        draw.ellipse([x + 0.13 * s, cy - 0.03 * s, x + 0.39 * s,
                      cy + 0.03 * s], fill=GOLD)
    # big coin with $
    draw.ellipse([x + 0.14 * s, y + 0.12 * s, x + 0.62 * s,
                  y + 0.60 * s], fill=NAVY)
    draw.ellipse([x + 0.19 * s, y + 0.17 * s, x + 0.57 * s,
                  y + 0.55 * s], outline=GOLD, width=3)
    fnt = font(BOLD, int(0.34 * s))
    draw.text((x + 0.38 * s, y + 0.36 * s), "$", font=fnt, fill=WHITE,
              anchor="mm")


def icon_doc(draw, x, y, s=88):
    draw.rectangle([x, y, x + s, y + s], fill=TEAL)
    # back paper, offset
    draw.rectangle([x + 0.34 * s, y + 0.08 * s, x + 0.82 * s,
                    y + 0.80 * s], fill=TEAL_LT)
    # front document
    draw.rectangle([x + 0.18 * s, y + 0.14 * s, x + 0.66 * s,
                    y + 0.86 * s], fill=WHITE)
    draw.rectangle([x + 0.18 * s, y + 0.14 * s, x + 0.66 * s,
                    y + 0.22 * s], fill=RED)
    for frac in (0.32, 0.46, 0.60, 0.74):
        ly = y + frac * s
        draw.rectangle([x + 0.26 * s, ly, x + 0.58 * s, ly + 0.055 * s],
                       fill=NAVY)
    draw.ellipse([x + 0.52 * s, y + 0.72 * s, x + 0.66 * s,
                  y + 0.86 * s], fill=RED)
    # magnifier over the papers
    draw.ellipse([x + 0.56 * s, y + 0.38 * s, x + 0.90 * s,
                  y + 0.72 * s], outline=WHITE, width=5)
    draw.line([(x + 0.84 * s, y + 0.66 * s), (x + 0.96 * s, y + 0.78 * s)],
              fill=WHITE, width=5)


def icon_summit(draw, x, y, s=88):
    draw.rectangle([x, y, x + s, y + s], fill=NAVY)
    # globe
    draw.ellipse([x + 0.18 * s, y + 0.30 * s, x + 0.82 * s,
                  y + 0.94 * s], fill=(38, 110, 160))
    draw.ellipse([x + 0.30 * s, y + 0.42 * s, x + 0.48 * s,
                  y + 0.56 * s], fill=(90, 160, 90))
    draw.ellipse([x + 0.55 * s, y + 0.62 * s, x + 0.74 * s,
                  y + 0.78 * s], fill=(90, 160, 90))
    draw.arc([x + 0.18 * s, y + 0.30 * s, x + 0.82 * s, y + 0.94 * s],
             start=20, end=160, fill=WHITE, width=3)
    draw.arc([x + 0.18 * s, y + 0.30 * s, x + 0.82 * s, y + 0.94 * s],
             start=200, end=340, fill=WHITE, width=3)
    # two flags planted on the globe
    draw.line([(x + 0.34 * s, y + 0.34 * s), (x + 0.34 * s, y + 0.10 * s)],
              fill=WHITE, width=3)
    draw.polygon([(x + 0.34 * s, y + 0.10 * s), (x + 0.14 * s, y + 0.16 * s),
                  (x + 0.34 * s, y + 0.24 * s)], fill=RED)
    draw.ellipse([x + 0.20 * s, y + 0.14 * s, x + 0.26 * s,
                  y + 0.20 * s], fill=GOLD)
    draw.line([(x + 0.66 * s, y + 0.34 * s), (x + 0.66 * s, y + 0.10 * s)],
              fill=WHITE, width=3)
    draw.polygon([(x + 0.66 * s, y + 0.10 * s), (x + 0.86 * s, y + 0.16 * s),
                  (x + 0.66 * s, y + 0.24 * s)], fill=WHITE)
    draw.polygon([(x + 0.66 * s, y + 0.10 * s), (x + 0.86 * s, y + 0.16 * s),
                  (x + 0.76 * s, y + 0.19 * s), (x + 0.66 * s, y + 0.15 * s)],
                 fill=RED)
    draw.polygon([(x + 0.66 * s, y + 0.20 * s), (x + 0.76 * s, y + 0.23 * s),
                  (x + 0.66 * s, y + 0.24 * s)], fill=(30, 80, 160))
    # gold ground arc
    draw.arc([x + 0.10 * s, y + 0.82 * s, x + 0.90 * s, y + 1.06 * s],
             start=180, end=360, fill=GOLD, width=4)


def icon_missile(draw, x, y, s=88):
    draw.rectangle([x, y, x + s, y + s], fill=NAVY)
    # sky: small stars
    for sx, sy in [(0.15, 0.12), (0.30, 0.07), (0.50, 0.14)]:
        draw.ellipse([x + sx * s - 2, y + sy * s - 2, x + sx * s + 2,
                      y + sy * s + 2], fill=GOLD)
    # tower with lit windows
    draw.rectangle([x + 0.58 * s, y + 0.30 * s, x + 0.86 * s,
                    y + 0.92 * s], fill=NAVY2)
    draw.rectangle([x + 0.58 * s, y + 0.30 * s, x + 0.86 * s,
                    y + 0.36 * s], fill=SLATE)
    for wy in range(int(y + 0.42 * s), int(y + 0.88 * s),
                    int(0.12 * s)):
        draw.rectangle([x + 0.63 * s, wy, x + 0.69 * s, wy + 0.06 * s],
                       fill=GOLD)
        draw.rectangle([x + 0.74 * s, wy, x + 0.80 * s, wy + 0.06 * s],
                       fill=GOLD)
    # crack down the tower
    draw.line([(x + 0.72 * s, y + 0.36 * s), (x + 0.68 * s, y + 0.52 * s),
               (x + 0.74 * s, y + 0.66 * s), (x + 0.70 * s, y + 0.80 * s)],
              fill=WHITE, width=2)
    # explosion burst above the tower
    star(draw, x + 0.72 * s, y + 0.20 * s, 0.13 * s, 0.06 * s, 8, ORANGE)
    draw.ellipse([x + 0.72 * s - 0.04 * s, y + 0.20 * s - 0.04 * s,
                  x + 0.72 * s + 0.04 * s, y + 0.20 * s + 0.04 * s],
                 fill=GOLD)
    # smoke
    for sx, sy, sr in [(0.60, 0.14, 0.05), (0.84, 0.12, 0.06)]:
        draw.ellipse([x + sx * s - sr * s, y + sy * s - sr * s,
                      x + sx * s + sr * s, y + sy * s + sr * s],
                     fill=SMOKE)
    # falling debris with motion lines
    for dx, dy in [(0.30, 0.55), (0.42, 0.72), (0.22, 0.78)]:
        draw.rectangle([x + dx * s, y + dy * s, x + (dx + 0.06) * s,
                        y + (dy + 0.06) * s], fill=ORANGE)
        draw.line([(x + dx * s, y + (dy - 0.10) * s),
                   (x + dx * s, y + (dy - 0.02) * s)], fill=WHITE,
                  width=2)
    # missile trail, bottom-left to the burst
    draw.line([(x + 0.10 * s, y + 0.92 * s), (x + 0.60 * s, y + 0.32 * s)],
              fill=ORANGE, width=4)
    draw.polygon([(x + 0.60 * s, y + 0.32 * s), (x + 0.50 * s, y + 0.32 * s),
                  (x + 0.56 * s, y + 0.42 * s)], fill=WHITE)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # header
    d.rectangle([0, 0, W, 150], fill=NAVY)
    d.rectangle([0, 150, W, 154], fill=GOLD)
    d.text((W // 2, 30), "THE WORLD IN ONE DAY", font=font(BOLD, 62),
           fill=WHITE, anchor="ma")
    d.text((W // 2, 104), "THURSDAY, 3 DECEMBER 2026",
           font=font(BOLD, 30), fill=GOLD, anchor="ma")

    # lead story: Kyiv
    icon_kyiv(d, 48, 180)
    tx = 268
    y = kicker(d, tx, 182, "UKRAINE", size=26)
    y = text_block(d, tx, y, "KYIV UNDER FIRE", font(BOLD, 62), NAVY,
                   976 - tx, 70)
    text_block(d, tx, y + 8,
               "Russian strikes kill at least 24 across Ukraine and "
               "damage the German embassy in Kyiv. NATO warns the war "
               "could spread.",
               font(PLAIN, 29), INK, 976 - tx, 40)

    d.line([48, 498, 976, 498], fill=LINE, width=2)

    # row A
    story(d, 48, 516, 452, icon_coin, 88, "BUSINESS",
          "BUFFETT DIES AT 96",
          "The Berkshire Hathaway investor, known as the Oracle of "
          "Omaha, dies aged 96.")
    story(d, 524, 516, 452, icon_doc, 88, "WASHINGTON",
          "EPSTEIN FILES BILL PASSES",
          "Congress passes a bill forcing the release of more Epstein "
          "files, now headed to Trump.")

    d.line([48, 726, 976, 726], fill=LINE, width=2)

    # row B
    story(d, 48, 744, 452, icon_summit, 88, "ASIA",
          "KIM MEETS XI IN BEIJING",
          "Kim Jong Un meets Xi Jinping in Beijing on his first state "
          "visit. The two pledge closer ties.")
    story(d, 524, 744, 452, icon_missile, 88, "MIDDLE EAST",
          "MISSILE DEBRIS HITS RIYADH",
          "Debris from a Houthi missile damages a Riyadh tower and "
          "injures four people.")

    # ticker
    d.rectangle([0, 950, W, H], fill=NAVY)
    d.text((48, 960), "ALSO TODAY", font=font(BOLD, 20), fill=GOLD)
    d.text((208, 960),
           "Nepal flood toll rises to 5,366  ·  Congo begins Ebola "
           "vaccine trial",
           font=font(PLAIN, 20), fill=WHITE)
    d.text((48, 990),
           "Record storm floods Southern California  ·  El Salvador "
           "tries 500+ gang suspects",
           font=font(PLAIN, 20), fill=WHITE)

    img.save(OUT, format="PNG", optimize=True)
    print("wrote", OUT, img.size, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
