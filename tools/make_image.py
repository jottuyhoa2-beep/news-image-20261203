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
RED = (193, 39, 45)
GOLD = (233, 164, 38)
ORANGE = (235, 110, 40)
INK = (32, 32, 32)
LINE = (216, 210, 196)
TEAL = (20, 102, 107)
WHITE = (255, 255, 255)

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


# ---- pictograms (flat shapes, drawn, no photos) ----

def icon_kyiv(draw, x, y, s=180):
    draw.rectangle([x, y, x + s, y + s], fill=NAVY)
    heights = [0.39, 0.61, 0.47, 0.69, 0.53, 0.33]
    bx = x + 0.07 * s
    for h in heights:
        bw = 0.13 * s
        draw.rectangle([bx, y + s - 0.10 * s - h * s, bx + bw,
                        y + s - 0.10 * s], fill=NAVY2)
        bx += 0.155 * s
    for wx in range(int(x + 0.10 * s), int(x + s - 0.06 * s),
                    int(0.155 * s)):
        for wy in range(int(y + s - 0.67 * s), int(y + s - 0.13 * s),
                        int(0.12 * s)):
            draw.rectangle([wx, wy, wx + 0.03 * s, wy + 0.045 * s],
                           fill=GOLD)
    # blast: spiky star, not a sun
    cx, cy = x + 0.77 * s, y + 0.23 * s
    pts = []
    for k in range(16):
        r = 0.21 * s if k % 2 == 0 else 0.11 * s
        a = math.pi * k / 8
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(pts, fill=ORANGE)
    draw.ellipse([cx - 0.07 * s, cy - 0.07 * s, cx + 0.07 * s,
                  cy + 0.07 * s], fill=GOLD)


def icon_coin(draw, x, y, s=88):
    draw.rectangle([x, y, x + s, y + s], fill=GOLD)
    draw.ellipse([x + 0.16 * s, y + 0.16 * s, x + 0.84 * s,
                  y + 0.84 * s], fill=NAVY)
    fnt = font(BOLD, int(0.58 * s))
    draw.text((x + s / 2, y + s / 2), "$", font=fnt, fill=WHITE,
              anchor="mm")


def icon_doc(draw, x, y, s=88):
    draw.rectangle([x, y, x + s, y + s], fill=TEAL)
    draw.rectangle([x + 0.26 * s, y + 0.12 * s, x + 0.74 * s,
                    y + 0.88 * s], fill=WHITE)
    for frac in (0.28, 0.42, 0.56):
        ly = y + frac * s
        draw.rectangle([x + 0.34 * s, ly, x + 0.66 * s, ly + 0.06 * s],
                       fill=NAVY)
    draw.ellipse([x + 0.58 * s, y + 0.66 * s, x + 0.78 * s,
                  y + 0.86 * s], fill=RED)


def icon_flags(draw, x, y, s=88):
    draw.rectangle([x, y, x + s, y + s], fill=NAVY)
    draw.rectangle([x + 0.48 * s, y + 0.14 * s, x + 0.52 * s,
                    y + 0.88 * s], fill=WHITE)
    draw.polygon([(x + 0.50 * s, y + 0.16 * s), (x + 0.16 * s,
                  y + 0.26 * s), (x + 0.50 * s, y + 0.40 * s)],
                 fill=RED)
    draw.ellipse([x + 0.28 * s, y + 0.24 * s, x + 0.36 * s,
                  y + 0.32 * s], fill=GOLD)
    draw.polygon([(x + 0.52 * s, y + 0.16 * s), (x + 0.86 * s,
                  y + 0.26 * s), (x + 0.52 * s, y + 0.40 * s)],
                 fill=WHITE)
    draw.polygon([(x + 0.52 * s, y + 0.16 * s), (x + 0.86 * s,
                  y + 0.26 * s), (x + 0.69 * s, y + 0.30 * s),
                  (x + 0.52 * s, y + 0.24 * s)], fill=RED)
    draw.polygon([(x + 0.52 * s, y + 0.32 * s), (x + 0.69 * s,
                  y + 0.36 * s), (x + 0.52 * s, y + 0.40 * s)],
                 fill=(30, 80, 160))
    draw.rectangle([x + 0.14 * s, y + 0.88 * s, x + 0.86 * s,
                    y + 0.92 * s], fill=GOLD)


def icon_missile(draw, x, y, s=88):
    draw.rectangle([x, y, x + s, y + s], fill=NAVY)
    draw.rectangle([x + 0.64 * s, y + 0.34 * s, x + 0.90 * s,
                    y + 0.90 * s], fill=NAVY2)
    for wy in range(int(y + 0.42 * s), int(y + 0.86 * s),
                    int(0.12 * s)):
        draw.rectangle([x + 0.69 * s, wy, x + 0.75 * s, wy + 0.06 * s],
                       fill=GOLD)
        draw.rectangle([x + 0.79 * s, wy, x + 0.85 * s, wy + 0.06 * s],
                       fill=GOLD)
    # missile trail, bottom-left to upper-middle, with a dart
    draw.line([(x + 0.14 * s, y + 0.86 * s), (x + 0.52 * s,
              y + 0.30 * s)], fill=ORANGE, width=5)
    draw.polygon([(x + 0.52 * s, y + 0.30 * s), (x + 0.40 * s,
                  y + 0.30 * s), (x + 0.48 * s, y + 0.42 * s)],
                 fill=WHITE)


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
    story(d, 48, 744, 452, icon_flags, 88, "ASIA",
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
