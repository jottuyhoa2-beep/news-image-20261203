"""Draw the 3 December 2026 world-news poster, online-newspaper
edition (1024x1024 PNG): 30 dated stories - lead + 9 cards +
20 latest lines.

Run:  python3 tools/make_image.py
Writes entry.png next to the repository root. A modern online-news
homepage: dark-blue utility bar, big blue serif masthead with a
search box, section nav strip, hero story with a BREAKING tag and
a large photo, a 3x3 card grid with blue link headlines, and a
LATEST rail. Drawn with Pillow only. No network, no timestamps,
no randomness: the same script always writes the same bytes.
The paper keeps its own title, THE WORLD IN ONE DAY.
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = Path(__file__).resolve().parent.parent / "entry.png"

PAPER = (255, 255, 255)  # Epoch Times prints on bright white paper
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
GREEN = (90, 160, 90)

MX = 48  # page margin; content runs MX .. W-MX
GRAY = (110, 106, 98)
ACCENT = RED  # dark-red spot colour, used only for the BREAKING tag
HAIR = (226, 231, 236)  # light web hairline
BLUE = (20, 80, 160)  # news-site blue for the title and links
BLUE_DARK = (15, 61, 117)  # utility bar blue
NAV_BG = (242, 245, 248)  # section-nav strip
BODY = (70, 70, 70)  # deck / body grey
NAVY_INK = (13, 27, 48)  # hero headline dark navy
ROW_BG = (247, 249, 251)  # zebra row in the Latest rail

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
BOLD = "DejaVuSans-Bold.ttf"
PLAIN = "DejaVuSans.ttf"

# Real photo for the Kim card thumbnail (the drawn globe-and-flags
# pictogram was not accurate). Source: Wikimedia Commons,
# File:Kim Jong-un e Xi Jinping.png, by User:LiquidLenin, CC BY 4.0
# (https://commons.wikimedia.org/wiki/File:Kim_Jong-un_e_Xi_Jinping.png).
# A side-by-side composite of two Kremlin CC BY 4.0 portraits
# (Kim Jong-un and Vladimir Putin, 2023-09-13; Xi Jinping meets
# Putin, May 2026). Downscaled and saved in this repository as
# tools/kim-xi.jpg so the build needs no network. A genuine
# together-photo (KCNA handshake, PD claim) was not used: its
# public-domain status is under an active deletion dispute on
# Commons (KCNA works are argued to be copyrighted in North Korea).
KIM_PHOTO = Path(__file__).resolve().parent / "kim-xi.jpg"

# Real photos for the lead and six more cards (drawn pictograms were
# replaced where an accurate freely licensed photo exists). All files
# live in this repository under tools/photos/ so the build needs no
# network. Sources and licences verified on Wikimedia Commons:
PHOTOS_DIR = Path(__file__).resolve().parent / "photos"
# Kyiv lead: "Burning building in Vyshgorod after russian missile
# strike on November 23, 2022.jpg", DSNS of Ukraine, CC BY 4.0
# (https://commons.wikimedia.org/wiki/File:Burning_building_in_Vyshgorod_after_russian_missile_strike_on_November_23,_2022.jpg)
KYIV_PHOTO = PHOTOS_DIR / "kyiv.jpg"
# Mauritania boat: "Inflatable boat carrying migrants approaching USS
# Carney (DDG-64) in the Mediterranean 160729-N-EU999-004.jpg",
# U.S. Navy, public domain. An illustrative photo of a crowded
# migrant boat at sea, not the actual capsized boat.
BOAT_PHOTO = PHOTOS_DIR / "boat.jpg"
# November past 2C: "(20260628 132622526) Berlin heatwave 39 C.jpg",
# Roy Zuo, CC BY-SA 4.0 - electronic display showing 39C in Berlin
# during the June 2026 heatwave.
HEAT_PHOTO = PHOTOS_DIR / "heat.jpg"
# Buffett: "Medal of Freedom Ceremony (5449348014) (Warren Buffet
# cropped).jpg", Medill DC, CC BY 2.0.
BUFFETT_PHOTO = PHOTOS_DIR / "buffett.jpg"
# Epstein bill: "Capitol Building Full View.jpg", Noclip, public
# domain - western front of the US Capitol.
CAPITOL_PHOTO = PHOTOS_DIR / "capitol.jpg"
# Papua unrest: "Sarmi Protests Long March.jpg", Government of Sarmi
# Regency, public domain - protesters marching in Sarmi Regency,
# Papua, 23 August 2019.
PAPUA_PHOTO = PHOTOS_DIR / "papua.jpg"
# Clipper: "Europa Clipper.jpg", NASA/JPL-Caltech, public domain -
# the spacecraft in the clean room at JPL.
CLIPPER_PHOTO = PHOTOS_DIR / "clipper.jpg"
# No accurate freely licensed photo found for Riyadh missile debris
# (no matching image on Commons) or for a ground-level Nepal flood
# photo (only satellite imagery and maps) - those two cards use AI
# illustrations generated for this entry instead (our own work, so
# no licence issue). Saved in this repository under tools/photos/.
RIYADH_AI = PHOTOS_DIR / "riyadh-ai.png"
NEPAL_AI = PHOTOS_DIR / "nepal-ai.png"


def font(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), size)


# ---- serif type (classic newspaper faces) ----

_FONT_CACHE = {}


def serif(weight, size):
    """Serif face with fallbacks: Noto Serif, then DejaVu Serif."""
    key = (weight, size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    names = {
        "black": ["NotoSerifDisplay-Black.ttf", "NotoSerif-Black.ttf",
                  "DejaVuSerif-Bold.ttf"],
        "bold": ["NotoSerif-Bold.ttf", "DejaVuSerif-Bold.ttf"],
        "regular": ["NotoSerif-Regular.ttf", "DejaVuSerif.ttf"],
        "italic": ["NotoSerif-Italic.ttf", "DejaVuSerif-Italic.ttf"],
    }[weight]
    fnt = None
    for folder in (Path("/usr/share/fonts/truetype/noto"),
                   Path("/usr/share/fonts/truetype/dejavu")):
        for name in names:
            path = folder / name
            if path.exists():
                try:
                    fnt = ImageFont.truetype(str(path), size)
                except OSError:
                    fnt = None
                break
        if fnt is not None:
            break
    if fnt is None:
        fnt = ImageFont.load_default()
    _FONT_CACHE[key] = fnt
    return fnt


def sans(weight, size):
    """Sans face (kept for reference; the page now sets serif)."""
    key = ("sans", weight, size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    names = {
        "bold": ["NotoSans-Bold.ttf", "DejaVuSans-Bold.ttf"],
        "regular": ["NotoSans-Regular.ttf", "DejaVuSans.ttf"],
        "italic": ["NotoSans-Italic.ttf", "DejaVuSans-Oblique.ttf"],
    }[weight]
    fnt = None
    for folder in (Path("/usr/share/fonts/truetype/noto"),
                   Path("/usr/share/fonts/truetype/dejavu")):
        for name in names:
            path = folder / name
            if path.exists():
                try:
                    fnt = ImageFont.truetype(str(path), size)
                except OSError:
                    fnt = None
                break
        if fnt is not None:
            break
    if fnt is None:
        fnt = ImageFont.load_default()
    _FONT_CACHE[key] = fnt
    return fnt


def tracked_width(draw, text, fnt, tracking):
    w = 0
    for ch in text:
        w += draw.textlength(ch, font=fnt) + tracking
    return w - tracking if text else 0


def draw_tracked(draw, x, y, text, fnt, fill, tracking=1):
    cx = x
    for ch in text:
        draw.text((cx, y), ch, font=fnt, fill=fill)
        cx += draw.textlength(ch, font=fnt) + tracking
    return cx


def wrap_widths(draw, text, fnt, widths):
    """Greedy wrap; widths[i] caps line i (the last width repeats)."""
    words = text.split()
    lines = []
    i = 0
    li = 0
    while i < len(words):
        max_w = widths[min(li, len(widths) - 1)]
        cur = ""
        while i < len(words):
            trial = (cur + " " + words[i]).strip()
            if draw.textlength(trial, font=fnt) <= max_w or not cur:
                cur = trial
                i += 1
            else:
                break
        lines.append(cur)
        li += 1
    return lines


def framed_art(img, draw, icon_fn, x, y, s):
    """Draw a pictogram in muted print colour, like a colour
    newspaper photo: the flat icon colour is desaturated toward
    grey so it reads as print, not cartoon. Framed with a thin
    black rule."""
    tile = Image.new("RGB", (s, s), PAPER)
    td = ImageDraw.Draw(tile)
    icon_fn(td, 0, 0, s)
    grey = tile.convert("L").convert("RGB")
    muted = Image.blend(tile, grey, 0.45)
    img.paste(muted, (x, y))
    draw.rectangle([x, y, x + s - 1, y + s - 1], outline=INK, width=1)


def rounded_art(img, draw, icon_fn, x, y, w, h, radius=10, blend=0.15):
    """Web-style thumbnail: the pictogram in near-full colour with
    rounded corners and a light-grey outline, like a news-site
    image card. The icon is drawn square at width w, then cropped
    vertically to height h."""
    tile = Image.new("RGB", (w, w), PAPER)
    td = ImageDraw.Draw(tile)
    icon_fn(td, 0, 0, w)
    if h < w:
        top = (w - h) // 2
        tile = tile.crop((0, top, w, top + h))
    if blend:
        grey = tile.convert("L").convert("RGB")
        tile = Image.blend(tile, grey, blend)
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    img.paste(tile, (x, y), mask)
    draw.rounded_rectangle([x, y, x + w - 1, y + h - 1], radius=radius,
                           outline=(208, 214, 220), width=1)


def photo_art(img, draw, photo_path, x, y, s, radius=8, blend=0.15):
    """Web-style thumbnail from a real photo: centre-crop square,
    resize, same rounded corners, outline and slight desaturation
    as the drawn thumbnails."""
    photo = Image.open(photo_path).convert("RGB")
    w, h = photo.size
    side = min(w, h)
    left = (w - side) // 2
    top = (h - side) // 2
    tile = photo.crop((left, top, left + side, top + side))
    tile = tile.resize((s, s), Image.LANCZOS)
    if blend:
        grey = tile.convert("L").convert("RGB")
        tile = Image.blend(tile, grey, blend)
    mask = Image.new("L", (s, s), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, s - 1, s - 1], radius=radius, fill=255)
    img.paste(tile, (x, y), mask)
    draw.rounded_rectangle([x, y, x + s - 1, y + s - 1], radius=radius,
                           outline=(208, 214, 220), width=1)


def photo_art_rect(img, draw, photo_path, x, y, w, h, radius=12,
                   blend=0.0):
    """Web-style hero photo from a real photo: centre-crop to the
    w:h aspect ratio, resize, same rounded corners and outline as
    the drawn hero art."""
    photo = Image.open(photo_path).convert("RGB")
    pw, ph = photo.size
    target = w / h
    src = pw / ph
    if src > target:  # too wide: crop the sides
        nw = int(ph * target)
        left = (pw - nw) // 2
        tile = photo.crop((left, 0, left + nw, ph))
    else:  # too tall: crop top and bottom
        nh = int(pw / target)
        top = (ph - nh) // 2
        tile = photo.crop((0, top, pw, top + nh))
    tile = tile.resize((w, h), Image.LANCZOS)
    if blend:
        grey = tile.convert("L").convert("RGB")
        tile = Image.blend(tile, grey, blend)
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    img.paste(tile, (x, y), mask)
    draw.rounded_rectangle([x, y, x + w - 1, y + h - 1], radius=radius,
                           outline=(208, 214, 220), width=1)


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


def kicker(draw, x, y, label, size=17):
    fnt = serif("bold", size)
    draw_tracked(draw, x, y, label, fnt, ACCENT, tracking=2)
    return y + size + 6


def star(draw, cx, cy, r_out, r_in, points, fill):
    pts = []
    for k in range(points * 2):
        r = r_out if k % 2 == 0 else r_in
        a = math.pi * k / points - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(pts, fill=fill)


# ---- pictograms (flat shapes, drawn, no photos) ----

def icon_kyiv(draw, x, y, s=180):
    draw.rectangle([x, y, x + s, y + 0.45 * s], fill=SKY)
    draw.rectangle([x, y + 0.45 * s, x + s, y + 0.75 * s], fill=NAVY)
    draw.rectangle([x, y + 0.75 * s, x + s, y + s], fill=NAVY2)
    for sx, sy, sr in [(0.12, 0.10, 2), (0.30, 0.06, 2), (0.55, 0.12, 2),
                       (0.85, 0.07, 2), (0.70, 0.18, 2), (0.42, 0.16, 2)]:
        draw.ellipse([x + sx * s - sr, y + sy * s - sr,
                      x + sx * s + sr, y + sy * s + sr], fill=GOLD)
    draw.polygon([(x + 0.18 * s, y + s), (x + 0.30 * s, y + s),
                  (x + 0.52 * s, y + 0.22 * s)], fill=(233, 164, 38))
    draw.polygon([(x + 0.78 * s, y + s), (x + 0.88 * s, y + s),
                  (x + 0.62 * s, y + 0.18 * s)], fill=(233, 164, 38))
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
    for wx in range(int(x + 0.12 * s), int(x + 0.95 * s), int(0.09 * s)):
        for wy in range(int(y + s - 0.62 * s), int(y + s - 0.14 * s),
                        int(0.09 * s)):
            draw.rectangle([wx, wy, wx + 0.025 * s, wy + 0.035 * s],
                           fill=GOLD)
    bx = x + 0.66 * s
    top = y + s - 0.10 * s - 0.70 * s
    draw.polygon([(bx, y + s - 0.10 * s), (bx, top + 0.10 * s),
                  (bx + 0.03 * s, top + 0.05 * s),
                  (bx + 0.06 * s, top + 0.11 * s),
                  (bx + 0.09 * s, top + 0.04 * s),
                  (bx + 0.12 * s, top + 0.10 * s),
                  (bx + 0.12 * s, y + s - 0.10 * s)], fill=(10, 17, 32))
    fx, fy = bx + 0.06 * s, top + 0.02 * s
    draw.polygon([(fx - 0.07 * s, fy + 0.06 * s), (fx - 0.02 * s, fy - 0.06 * s),
                  (fx + 0.01 * s, fy - 0.01 * s), (fx + 0.05 * s, fy - 0.07 * s),
                  (fx + 0.08 * s, fy + 0.06 * s)], fill=ORANGE)
    draw.polygon([(fx - 0.035 * s, fy + 0.05 * s), (fx, fy - 0.03 * s),
                  (fx + 0.04 * s, fy + 0.05 * s)], fill=GOLD)
    for sx, sy, sr in [(0.72, 0.16, 0.055), (0.76, 0.09, 0.07),
                       (0.70, 0.04, 0.05)]:
        draw.ellipse([x + sx * s - sr * s, y + sy * s - sr * s,
                      x + sx * s + sr * s, y + sy * s + sr * s],
                     fill=SMOKE)
    star(draw, x + 0.72 * s, y + 0.24 * s, 0.11 * s, 0.05 * s, 8, ORANGE)
    draw.ellipse([x + 0.72 * s - 0.035 * s, y + 0.24 * s - 0.035 * s,
                  x + 0.72 * s + 0.035 * s, y + 0.24 * s + 0.035 * s],
                 fill=GOLD)
    draw.rectangle([x, y + s - 0.10 * s, x + s, y + s - 0.07 * s],
                   fill=GOLD)


def icon_coin(draw, x, y, s=88):
    draw.rectangle([x, y, x + s, y + s], fill=GOLD)
    for i, bh in enumerate([0.18, 0.30, 0.44]):
        bx = x + (0.60 + i * 0.13) * s
        draw.rectangle([bx, y + s - 0.10 * s - bh * s, bx + 0.09 * s,
                        y + s - 0.10 * s], fill=WHITE)
    draw.line([(x + 0.56 * s, y + 0.42 * s), (x + 0.92 * s, y + 0.18 * s)],
              fill=NAVY, width=4)
    for i in range(2):
        cy = y + s - (0.16 + i * 0.07) * s
        draw.ellipse([x + 0.10 * s, cy - 0.045 * s, x + 0.42 * s,
                      cy + 0.045 * s], fill=NAVY)
        draw.ellipse([x + 0.13 * s, cy - 0.03 * s, x + 0.39 * s,
                      cy + 0.03 * s], fill=GOLD)
    draw.ellipse([x + 0.14 * s, y + 0.12 * s, x + 0.62 * s,
                  y + 0.60 * s], fill=NAVY)
    draw.ellipse([x + 0.19 * s, y + 0.17 * s, x + 0.57 * s,
                  y + 0.55 * s], outline=GOLD, width=3)
    fnt = serif("bold", int(0.34 * s))
    draw.text((x + 0.38 * s, y + 0.36 * s), "$", font=fnt, fill=WHITE,
              anchor="mm")


def icon_doc(draw, x, y, s=88):
    draw.rectangle([x, y, x + s, y + s], fill=TEAL)
    draw.rectangle([x + 0.34 * s, y + 0.08 * s, x + 0.82 * s,
                    y + 0.80 * s], fill=TEAL_LT)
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
    draw.ellipse([x + 0.56 * s, y + 0.38 * s, x + 0.90 * s,
                  y + 0.72 * s], outline=WHITE, width=5)
    draw.line([(x + 0.84 * s, y + 0.66 * s), (x + 0.96 * s, y + 0.78 * s)],
              fill=WHITE, width=5)


def icon_summit(draw, x, y, s=88):
    draw.rectangle([x, y, x + s, y + s], fill=NAVY)
    draw.ellipse([x + 0.18 * s, y + 0.30 * s, x + 0.82 * s,
                  y + 0.94 * s], fill=(38, 110, 160))
    draw.ellipse([x + 0.30 * s, y + 0.42 * s, x + 0.48 * s,
                  y + 0.56 * s], fill=GREEN)
    draw.ellipse([x + 0.55 * s, y + 0.62 * s, x + 0.74 * s,
                  y + 0.78 * s], fill=GREEN)
    draw.arc([x + 0.18 * s, y + 0.30 * s, x + 0.82 * s, y + 0.94 * s],
             start=20, end=160, fill=WHITE, width=3)
    draw.arc([x + 0.18 * s, y + 0.30 * s, x + 0.82 * s, y + 0.94 * s],
             start=200, end=340, fill=WHITE, width=3)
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
    draw.arc([x + 0.10 * s, y + 0.82 * s, x + 0.90 * s, y + 1.06 * s],
             start=180, end=360, fill=GOLD, width=4)


def icon_missile(draw, x, y, s=88):
    draw.rectangle([x, y, x + s, y + s], fill=NAVY)
    for sx, sy in [(0.15, 0.12), (0.30, 0.07), (0.50, 0.14)]:
        draw.ellipse([x + sx * s - 2, y + sy * s - 2, x + sx * s + 2,
                      y + sy * s + 2], fill=GOLD)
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
    draw.line([(x + 0.72 * s, y + 0.36 * s), (x + 0.68 * s, y + 0.52 * s),
               (x + 0.74 * s, y + 0.66 * s), (x + 0.70 * s, y + 0.80 * s)],
              fill=WHITE, width=2)
    star(draw, x + 0.72 * s, y + 0.20 * s, 0.13 * s, 0.06 * s, 8, ORANGE)
    draw.ellipse([x + 0.72 * s - 0.04 * s, y + 0.20 * s - 0.04 * s,
                  x + 0.72 * s + 0.04 * s, y + 0.20 * s + 0.04 * s],
                 fill=GOLD)
    for sx, sy, sr in [(0.60, 0.14, 0.05), (0.84, 0.12, 0.06)]:
        draw.ellipse([x + sx * s - sr * s, y + sy * s - sr * s,
                      x + sx * s + sr * s, y + sy * s + sr * s],
                     fill=SMOKE)
    for dx, dy in [(0.30, 0.55), (0.42, 0.72), (0.22, 0.78)]:
        draw.rectangle([x + dx * s, y + dy * s, x + (dx + 0.06) * s,
                        y + (dy + 0.06) * s], fill=ORANGE)
        draw.line([(x + dx * s, y + (dy - 0.10) * s),
                   (x + dx * s, y + (dy - 0.02) * s)], fill=WHITE,
                  width=2)
    draw.line([(x + 0.10 * s, y + 0.92 * s), (x + 0.60 * s, y + 0.32 * s)],
              fill=ORANGE, width=4)
    draw.polygon([(x + 0.60 * s, y + 0.32 * s), (x + 0.50 * s, y + 0.32 * s),
                  (x + 0.56 * s, y + 0.42 * s)], fill=WHITE)


def icon_boat(draw, x, y, s=64):
    draw.rectangle([x, y, x + s, y + s], fill=NAVY)
    for sx, sy in [(0.15, 0.12), (0.45, 0.08), (0.80, 0.14)]:
        draw.ellipse([x + sx * s - 2, y + sy * s - 2, x + sx * s + 2,
                      y + sy * s + 2], fill=GOLD)
    draw.rectangle([x, y + 0.62 * s, x + s, y + s], fill=TEAL)
    draw.arc([x + 0.05 * s, y + 0.66 * s, x + 0.35 * s, y + 0.86 * s],
             start=180, end=360, fill=WHITE, width=3)
    draw.arc([x + 0.55 * s, y + 0.72 * s, x + 0.95 * s, y + 0.92 * s],
             start=180, end=360, fill=WHITE, width=3)
    draw.polygon([(x + 0.18 * s, y + 0.62 * s), (x + 0.82 * s, y + 0.62 * s),
                  (x + 0.72 * s, y + 0.42 * s), (x + 0.28 * s, y + 0.42 * s)],
                 fill=(150, 90, 40))
    draw.rectangle([x + 0.28 * s, y + 0.42 * s, x + 0.72 * s,
                    y + 0.48 * s], fill=WHITE)
    draw.line([(x + 0.50 * s, y + 0.42 * s), (x + 0.50 * s, y + 0.14 * s)],
              fill=WHITE, width=3)
    draw.polygon([(x + 0.50 * s, y + 0.14 * s), (x + 0.78 * s, y + 0.28 * s),
                  (x + 0.50 * s, y + 0.30 * s)], fill=RED)
    draw.ellipse([x + 0.72 * s, y + 0.66 * s, x + 0.88 * s, y + 0.82 * s],
                 outline=ORANGE, width=3)
    draw.ellipse([x + 0.78 * s, y + 0.72 * s, x + 0.82 * s, y + 0.76 * s],
                 fill=ORANGE)


def icon_thermo(draw, x, y, s=64):
    draw.rectangle([x, y, x + s, y + s], fill=(178, 34, 34))
    draw.ellipse([x + 0.62 * s, y + 0.10 * s, x + 0.90 * s, y + 0.38 * s],
                 fill=GOLD)
    for k in range(8):
        a = math.pi * k / 4
        draw.line([(x + 0.76 * s, y + 0.24 * s),
                   (x + (0.76 + 0.22 * math.cos(a)) * s,
                    y + (0.24 + 0.22 * math.sin(a)) * s)], fill=GOLD,
                  width=3)
    draw.rounded_rectangle([x + 0.16 * s, y + 0.14 * s, x + 0.44 * s,
                            y + 0.72 * s], radius=int(0.08 * s),
                           fill=WHITE)
    draw.rectangle([x + 0.25 * s, y + 0.46 * s, x + 0.35 * s,
                    y + 0.68 * s], fill=RED)
    draw.ellipse([x + 0.14 * s, y + 0.62 * s, x + 0.46 * s, y + 0.94 * s],
                 fill=RED)
    draw.ellipse([x + 0.20 * s, y + 0.68 * s, x + 0.40 * s, y + 0.88 * s],
                 fill=(255, 120, 120))
    for frac in (0.26, 0.38, 0.50):
        ly = y + frac * s
        draw.line([(x + 0.44 * s, ly), (x + 0.54 * s, ly)], fill=WHITE,
                  width=3)


def icon_flood(draw, x, y, s=64):
    draw.rectangle([x, y, x + s, y + s], fill=TEAL)
    for i in range(4):
        lx = x + (0.12 + i * 0.22) * s
        draw.line([(lx, y + 0.08 * s), (lx - 0.06 * s, y + 0.24 * s)],
                  fill=WHITE, width=3)
    draw.polygon([(x + 0.20 * s, y + 0.42 * s), (x + 0.50 * s, y + 0.22 * s),
                  (x + 0.80 * s, y + 0.42 * s)], fill=RED)
    draw.rectangle([x + 0.26 * s, y + 0.42 * s, x + 0.74 * s, y + 0.66 * s],
                   fill=WHITE)
    draw.rectangle([x + 0.44 * s, y + 0.50 * s, x + 0.56 * s, y + 0.66 * s],
                   fill=NAVY)
    draw.rectangle([x, y + 0.66 * s, x + s, y + s], fill=(38, 110, 160))
    draw.arc([x + 0.02 * s, y + 0.70 * s, x + 0.34 * s, y + 0.88 * s],
             start=180, end=360, fill=WHITE, width=3)
    draw.arc([x + 0.52 * s, y + 0.76 * s, x + 0.98 * s, y + 0.94 * s],
             start=180, end=360, fill=WHITE, width=3)


def icon_unrest(draw, x, y, s=64):
    draw.rectangle([x, y, x + s, y + s], fill=NAVY)
    draw.rectangle([x + 0.14 * s, y + 0.34 * s, x + 0.34 * s, y + 0.88 * s],
                   fill=NAVY2)
    draw.rectangle([x + 0.38 * s, y + 0.22 * s, x + 0.62 * s, y + 0.88 * s],
                   fill=SLATE)
    draw.rectangle([x + 0.66 * s, y + 0.44 * s, x + 0.86 * s, y + 0.88 * s],
                   fill=NAVY2)
    for wy in range(int(y + 0.40 * s), int(y + 0.84 * s), int(0.12 * s)):
        draw.rectangle([x + 0.44 * s, wy, x + 0.50 * s, wy + 0.05 * s],
                       fill=GOLD)
        draw.rectangle([x + 0.54 * s, wy, x + 0.58 * s, wy + 0.05 * s],
                       fill=GOLD)
    draw.line([(x + 0.50 * s, y + 0.22 * s), (x + 0.46 * s, y + 0.40 * s),
               (x + 0.52 * s, y + 0.54 * s), (x + 0.48 * s, y + 0.70 * s)],
              fill=WHITE, width=2)
    star(draw, x + 0.74 * s, y + 0.18 * s, 0.14 * s, 0.06 * s, 8, ORANGE)
    draw.ellipse([x + 0.74 * s - 0.045 * s, y + 0.18 * s - 0.045 * s,
                  x + 0.74 * s + 0.045 * s, y + 0.18 * s + 0.045 * s],
                 fill=GOLD)
    draw.polygon([(x + 0.70 * s, y + 0.34 * s), (x + 0.74 * s, y + 0.22 * s),
                  (x + 0.78 * s, y + 0.34 * s)], fill=ORANGE)


def icon_rocket(draw, x, y, s=64):
    draw.rectangle([x, y, x + s, y + s], fill=SKY)
    for sx, sy in [(0.14, 0.14), (0.30, 0.08), (0.82, 0.12), (0.88, 0.34)]:
        draw.ellipse([x + sx * s - 2, y + sy * s - 2, x + sx * s + 2,
                      y + sy * s + 2], fill=GOLD)
    draw.arc([x + 0.05 * s, y + 0.72 * s, x + 0.55 * s, y + 1.15 * s],
             start=180, end=360, fill=(38, 110, 160), width=6)
    draw.ellipse([x + 0.18 * s, y + 0.80 * s, x + 0.34 * s, y + 0.92 * s],
                 fill=GREEN)
    draw.polygon([(x + 0.52 * s, y + 0.16 * s), (x + 0.68 * s, y + 0.34 * s),
                  (x + 0.60 * s, y + 0.52 * s), (x + 0.44 * s, y + 0.52 * s),
                  (x + 0.38 * s, y + 0.34 * s)], fill=WHITE)
    draw.polygon([(x + 0.52 * s, y + 0.16 * s), (x + 0.60 * s, y + 0.26 * s),
                  (x + 0.52 * s, y + 0.30 * s), (x + 0.46 * s, y + 0.26 * s)],
                 fill=RED)
    draw.polygon([(x + 0.38 * s, y + 0.34 * s), (x + 0.44 * s, y + 0.52 * s),
                  (x + 0.34 * s, y + 0.50 * s)], fill=RED)
    draw.polygon([(x + 0.60 * s, y + 0.52 * s), (x + 0.68 * s, y + 0.34 * s),
                  (x + 0.74 * s, y + 0.50 * s)], fill=RED)
    draw.ellipse([x + 0.50 * s, y + 0.36 * s, x + 0.58 * s, y + 0.44 * s],
                 fill=NAVY)
    draw.polygon([(x + 0.44 * s, y + 0.52 * s), (x + 0.60 * s, y + 0.52 * s),
                  (x + 0.56 * s, y + 0.64 * s), (x + 0.48 * s, y + 0.64 * s)],
                 fill=ORANGE)
    draw.polygon([(x + 0.48 * s, y + 0.64 * s), (x + 0.56 * s, y + 0.64 * s),
                  (x + 0.52 * s, y + 0.78 * s)], fill=GOLD)


def web_card(img, draw, x, y, w, icon, thumb, section, headline, deck):
    """One web news card: rounded thumbnail left, blue section tag,
    blue link-style headline, grey deck."""
    if isinstance(icon, tuple) and icon[0] == "photo":
        photo_art(img, draw, icon[1], x, y + 2, thumb, radius=8,
                  blend=0.15)
    else:
        rounded_art(img, draw, icon, x, y + 2, thumb, thumb, radius=8,
                    blend=0.15)
    tx = x + thumb + 12
    tw = w - thumb - 12
    f_tag = serif("bold", 12)
    draw_tracked(draw, tx, y, section, f_tag, BLUE, tracking=1)
    yy = y + 17
    yy = text_block(draw, tx, yy, headline, serif("bold", 17), BLUE, tw, 21)
    text_block(draw, tx, yy + 2, deck, serif("regular", 13), BODY, tw, 16)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- top utility bar: dark blue, date left, edition right ----
    d.rectangle([0, 0, W, 26], fill=BLUE_DARK)
    f_util = serif("bold", 12)
    d.text((MX, 6), "THURSDAY, 3 DECEMBER 2026", font=f_util, fill=WHITE)
    right = "30 STORIES  •  ONE-DAY EDITION"
    rw = d.textlength(right, font=f_util)
    d.text((W - MX - rw, 6), right, font=f_util, fill=WHITE)

    # ---- masthead: blue sans title, search box at right ----
    f_title = serif("black", 52)
    d.text((MX, 36), "THE WORLD IN ONE DAY", font=f_title, fill=BLUE)
    sx, sy, sw, sh = 740, 48, 236, 34
    d.rounded_rectangle([sx, sy, sx + sw, sy + sh], radius=17,
                        outline=(207, 216, 227), width=1)
    d.text((sx + 14, sy + 9), "Search", font=serif("regular", 14),
           fill=GRAY)
    cx, cy = sx + sw - 22, sy + sh // 2
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], outline=GRAY, width=2)
    d.line([cx + 5, cy + 5, cx + 11, cy + 11], fill=GRAY, width=2)
    d.line([MX, 100, W - MX, 100], fill=BLUE, width=3)

    # ---- section nav strip ----
    d.rectangle([0, 108, W, 138], fill=NAV_BG)
    f_nav = serif("bold", 14)
    items = ["HOME", "WORLD", "U.S.", "ASIA", "MIDDLE EAST", "BUSINESS",
             "CLIMATE", "SCIENCE", "SPORT"]
    sep = "   •   "
    widths = [d.textlength(it, font=f_nav) for it in items]
    total = sum(widths) + d.textlength(sep, font=f_nav) * (len(items) - 1)
    nx = (W - total) // 2
    ny = 117
    for i, it in enumerate(items):
        fill = BLUE if i == 0 else (30, 50, 80)
        d.text((nx, ny), it, font=f_nav, fill=fill)
        nx += widths[i]
        if i < len(items) - 1:
            sw_ = d.textlength(sep, font=f_nav)
            d.text((nx, ny), sep, font=f_nav, fill=GRAY)
            nx += sw_

    # ---- hero: BREAKING pill, navy headline, deck, big photo ----
    hy = 150
    pill_w = 96
    d.rounded_rectangle([MX, hy, MX + pill_w, hy + 22], radius=11,
                        fill=RED)
    f_pill = serif("bold", 13)
    pw = d.textlength("BREAKING", font=f_pill)
    d.text((MX + (pill_w - pw) // 2, hy + 4), "BREAKING", font=f_pill,
           fill=WHITE)
    d.text((MX + pill_w + 12, hy + 3), "UKRAINE", font=serif("bold", 15),
           fill=BLUE)
    f_head = serif("bold", 46)
    d.text((MX, hy + 30), "KYIV UNDER FIRE", font=f_head, fill=NAVY_INK)
    deck = ("Russian strikes kill 25 across Ukraine and damage the "
            "German embassy in Kyiv. A mall strike kills 4 more.")
    ty = hy + 92
    ty = text_block(d, MX, ty, deck, serif("regular", 18), BODY, 500, 25)
    d.text((MX, ty + 12), "Updated Thursday, 3 December 2026",
           font=serif("regular", 13), fill=GRAY)
    d.text((MX, ty + 34), "Read full story  ›", font=serif("bold", 14),
           fill=BLUE)
    photo_art_rect(img, d, KYIV_PHOTO, 572, hy, 404, 268, radius=12,
                   blend=0.0)
    d.line([MX, 432, W - MX, 432], fill=HAIR, width=1)

    # ---- top stories: 3 x 3 web cards ----
    f_sec = serif("bold", 18)
    d.text((MX, 444), "TOP STORIES", font=f_sec, fill=NAVY_INK)
    more = "See all  ›"
    mw = d.textlength(more, font=serif("bold", 14))
    d.text((W - MX - mw, 448), more, font=serif("bold", 14), fill=BLUE)
    d.line([MX, 470, W - MX, 470], fill=HAIR, width=1)
    col_w = 296
    xs = [48, 364, 680]
    rows = [
        [(("photo", BOAT_PHOTO), "AFRICA", "224 DEAD OFF MAURITANIA",
          "Boat from Senegal capsizes."),
         (("photo", HEAT_PHOTO), "CLIMATE", "NOVEMBER PAST 2°C",
          "First month over 2°C warming."),
         (("photo", BUFFETT_PHOTO), "BUSINESS", "BUFFETT DIES AT 96",
          "Oracle of Omaha, dies aged 96.")],
        [(("photo", CAPITOL_PHOTO), "WASHINGTON", "EPSTEIN BILL PASSES",
          "Congress forces files release."),
         (("photo", KIM_PHOTO), "ASIA", "KIM ENDS BEIJING VISIT",
          "Kim, Xi pledge closer ties."),
         (("photo", RIYADH_AI), "MIDDLE EAST", "RIYADH MISSILE DEBRIS",
          "Houthi debris injures four.")],
        [(("photo", NEPAL_AI), "ASIA", "NEPAL: 3,915 DEAD",
          "Flood missing declared dead."),
         (("photo", PAPUA_PHOTO), "ASIA", "PAPUA UNREST: 38 DEAD",
          "Riots displace 9,000 people."),
         (("photo", CLIPPER_PHOTO), "SCIENCE", "CLIPPER FLIES BY EARTH",
          "NASA probe skims past tonight.")],
    ]
    grid_top = 482
    for ri, row in enumerate(rows):
        yy = grid_top + ri * 100
        for ci, (icon, kick, head, deck) in enumerate(row):
            web_card(img, d, xs[ci], yy, col_w, icon, 88, kick, head, deck)
    for vx in (354, 670):
        d.line([vx, grid_top, vx, grid_top + 300], fill=HAIR, width=1)
    for hy2 in (grid_top + 96, grid_top + 196):
        d.line([MX, hy2, W - MX, hy2], fill=HAIR, width=1)

    # ---- latest rail: blue header bar + 2 cols x 10 rows ----
    bar_y = 786
    d.rectangle([MX, bar_y, W - MX, bar_y + 30], fill=BLUE)
    d.text((MX + 12, bar_y + 7), "LATEST", font=serif("bold", 16),
           fill=WHITE)
    upd = "Updated 3 Dec 2026"
    uw = d.textlength(upd, font=serif("regular", 12))
    d.text((W - MX - 12 - uw, bar_y + 9), upd, font=serif("regular", 12),
           fill=WHITE)
    brief_left = [
        ("AFRICA", "UAE quits Sudan peace group"),
        ("MIDEAST", "Gaza storm floods 67 camps"),
        ("ASIA", "Kim Keon Hee: 5-year term upheld"),
        ("SPACE", "Pentagon: China tested space weapon"),
        ("U.S.", "First federal ultra-processed food rule"),
        ("INDIA", "Lawmakers vote to expand parliament"),
        ("PACIFIC", "PNG rejects Bougainville independence"),
        ("ASIA", "China patrols as Japan tensions rise"),
        ("U.S.", "Supreme Court hears AR-15 ban cases"),
        ("EUROPE", "Nobel chair Frydnes not reappointed"),
    ]
    brief_right = [
        ("SPORT", "Hakimi is African Player of the Year"),
        ("AFRICA", "Congo begins Ebola vaccine trial"),
        ("U.S.", "Record storm floods Southern California"),
        ("AMERICAS", "El Salvador tries 500+ gang suspects"),
        ("MIDEAST", "Pope condemns settler church attacks"),
        ("BUSINESS", "Nvidia chief: chips reached China"),
        ("MARKETS", "Brent crude tops $96 a barrel"),
        ("U.S.", "Gunman kills 2 children, officer in N.J."),
        ("EUROPE", "EU boards shadow-fleet tanker off Oman"),
        ("ISRAEL", "Bennett allies break to back Eisenkot"),
    ]
    f_tag = serif("bold", 13)
    f_txt = serif("regular", 13)
    by = bar_y + 38
    for r in range(10):
        if r % 2 == 0:
            d.rectangle([MX, by - 2, W - MX, by + 15], fill=ROW_BG)
        for cx, lst in ((MX, brief_left), (524, brief_right)):
            tag, txt = lst[r]
            d.text((cx, by), tag, font=f_tag, fill=BLUE)
            tw = d.textlength(tag + " ", font=f_tag)
            d.text((cx + tw, by), txt, font=f_txt, fill=INK)
        by += 17

    d.line([MX, 998, W - MX, 998], fill=HAIR, width=1)
    d.text((W // 2, 1004),
           "Sources: BBC, Reuters, AP, Copernicus, Yonhap, Korea Herald",
           font=serif("regular", 11), fill=GRAY, anchor="ma")

    img.save(OUT, format="PNG", optimize=True)
    print("wrote", OUT, img.size, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
