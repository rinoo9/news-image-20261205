#!/usr/bin/env python3
"""Draw the news-image-20261205 v2 entry: Bitcoin below $41K.

Story (Dec 6, 2026): Bitcoin trades below $41,000, cut in half in one
month, as AI models are found to threaten internet encryption.
Flat illustration, 1024x1024, fully deterministic (no randomness).
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

PAPER = (246, 238, 220)
NAVY = (20, 33, 61)
NAVY_LIGHT = (38, 54, 92)
GOLD = (242, 169, 0)
GOLD_DARK = (199, 127, 0)
GOLD_LIGHT = (252, 196, 76)
RED = (214, 40, 40)
RED_DARK = (168, 28, 28)
WHITE = (255, 255, 255)
INK = (30, 30, 30)
GRAY = (141, 153, 174)
GRAY_DARK = (90, 100, 122)
CYAN = (0, 229, 255)
BRASS = (233, 196, 106)
GREEN = (43, 160, 90)


def load_font(bold, size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def centered(draw, cx, y, text, font, fill):
    box = draw.textbbox((0, 0), text, font=font)
    w = box[2] - box[0]
    draw.text((cx - w / 2, y), text, font=font, fill=fill)
    return w


def draw_crash_chart(draw):
    pts = [(70, 300), (230, 345), (370, 330), (510, 470),
           (650, 540), (800, 645), (930, 760)]
    for i in range(len(pts) - 1):
        draw.line([pts[i], pts[i + 1]], fill=RED, width=7)
    # Arrowhead at the end, pointing down-right.
    tip = pts[-1]
    draw.polygon([(tip[0] + 26, tip[1] + 2), (tip[0] - 8, tip[1] - 22),
                  (tip[0] - 20, tip[1] + 14)], fill=RED)
    # Faint grid lines.
    for gy in (300, 450, 600, 750):
        draw.line([(60, gy), (964, gy)], fill=(226, 214, 190), width=2)


def draw_bitcoin(draw, cx, cy, r):
    # Outer coin.
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD,
                 outline=GOLD_DARK, width=8)
    # Inner ring.
    draw.ellipse([cx - r + 26, cy - r + 26, cx + r - 26, cy + r - 26],
                 outline=GOLD_DARK, width=4)
    # The B with two strokes (the Bitcoin mark, drawn by hand).
    font_b = load_font(True, 190)
    box = draw.textbbox((0, 0), "B", font=font_b)
    bw, bh = box[2] - box[0], box[3] - box[1]
    bx, by = cx - bw / 2 - box[0], cy - bh / 2 - box[1] - 8
    draw.text((bx, by), "B", font=font_b, fill=(255, 255, 255))
    for dx in (-46, 46):
        draw.line([(cx + dx, cy - 88), (cx + dx, cy + 88)],
                  fill=WHITE, width=12)
    # Worried eyes above the B.
    for ex in (cx - 62, cx + 62):
        draw.ellipse([ex - 16, cy - 108, ex + 16, cy - 76],
                     fill=WHITE, outline=INK, width=3)
        draw.ellipse([ex - 6, cy - 96, ex + 6, cy - 84], fill=INK)
    # Slanted worried eyebrows.
    draw.line([(cx - 82, cy - 128), (cx - 44, cy - 112)], fill=INK, width=6)
    draw.line([(cx + 82, cy - 128), (cx + 44, cy - 112)], fill=INK, width=6)
    # Sweat drops on the coin's rim.
    for sx, sy in ((cx + r - 18, cy - 70), (cx + r - 52, cy - 118)):
        draw.ellipse([sx - 9, sy - 14, sx + 9, sy + 12], fill=(120, 200, 255),
                     outline=(60, 140, 220), width=2)
    # Fever thermometer sticking out of the coin's top-left (clear of
    # the crash chart, which crosses the coin's top-right).
    draw.line([(cx - 92, cy - r + 42), (cx - 128, cy - r - 34)],
              fill=WHITE, width=12)
    draw.ellipse([cx - 142, cy - r - 52, cx - 114, cy - r - 24],
                 fill=RED, outline=WHITE, width=3)
    draw.line([(cx - 92, cy - r + 42), (cx - 128, cy - r - 34)],
              fill=RED, width=4)


def draw_robot(draw, x, y):
    # Antenna.
    draw.line([(x + 60, y), (x + 60, y - 34)], fill=GRAY_DARK, width=6)
    draw.ellipse([x + 48, y - 50, x + 72, y - 26], fill=RED)
    # Head.
    draw.rounded_rectangle([x, y, x + 120, y + 78], radius=18,
                           fill=GRAY, outline=GRAY_DARK, width=4)
    # Glowing eyes.
    for ex in (x + 34, x + 86):
        draw.ellipse([ex - 13, y + 26, ex + 13, y + 52], fill=CYAN)
        draw.ellipse([ex - 5, y + 34, ex + 5, y + 44], fill=NAVY)
    # Body.
    draw.rounded_rectangle([x + 12, y + 86, x + 108, y + 196], radius=16,
                           fill=GRAY, outline=GRAY_DARK, width=4)
    # Chest panel with a tiny lock icon.
    draw.rounded_rectangle([x + 34, y + 112, x + 86, y + 164], radius=8,
                           fill=NAVY)
    draw.ellipse([x + 52, y + 126, x + 68, y + 142], fill=CYAN)
    draw.rectangle([x + 57, y + 138, x + 63, y + 154], fill=CYAN)
    # Arm reaching left toward the padlock.
    draw.line([(x + 12, y + 130), (x - 52, y + 150)], fill=GRAY_DARK, width=12)
    draw.ellipse([x - 64, y + 138, x - 40, y + 162], fill=GRAY_DARK)
    return x - 52, y + 150


def draw_padlock(draw, cx, cy):
    # Shackle.
    draw.arc([cx - 34, cy - 58, cx + 34, cy + 6], start=180, end=360,
             fill=GRAY_DARK, width=10)
    # Body.
    draw.rounded_rectangle([cx - 52, cy - 8, cx + 52, cy + 72], radius=12,
                           fill=BRASS, outline=(180, 140, 60), width=4)
    # Crack across the body.
    draw.line([(cx - 30, cy + 6), (cx - 8, cy + 26), (cx - 22, cy + 44),
               (cx + 4, cy + 62)], fill=(90, 60, 20), width=5)
    # Keyhole.
    draw.ellipse([cx - 9, cy + 18, cx + 9, cy + 36], fill=INK)
    draw.polygon([(cx - 5, cy + 32), (cx + 5, cy + 32), (cx + 9, cy + 52),
                  (cx - 9, cy + 52)], fill=INK)


def draw_speech(draw, x, y, text):
    font = load_font(True, 34)
    box = draw.textbbox((0, 0), text, font=font)
    w, h = box[2] - box[0], box[3] - box[1]
    pad = 22
    draw.rounded_rectangle([x, y, x + w + pad * 2, y + h + pad * 2],
                           radius=18, fill=WHITE, outline=NAVY, width=4)
    draw.polygon([(x + 30, y + h + pad * 2), (x + 58, y + h + pad * 2),
                  (x + 36, y + h + pad * 2 + 26)], fill=WHITE,
                 outline=NAVY)
    draw.text((x + pad, y + pad), text, font=font, fill=NAVY)
    return w + pad * 2


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Masthead.
    draw.rectangle([0, 0, W, 150], fill=NAVY)
    draw.rectangle([0, 150, W, 158], fill=GOLD)
    centered(draw, W // 2, 18, "THE DAILY COIN  •  DEC 6, 2026",
             load_font(True, 26), GOLD)
    centered(draw, W // 2, 58, "BITCOIN BELOW $41K",
             load_font(True, 62), WHITE)

    # Scene: crash chart, coin, robot, padlock.
    draw_crash_chart(draw)
    draw_bitcoin(draw, 360, 560, 150)

    # Red "-50% IN A MONTH" badge, right-aligned to the right margin.
    badge_font = load_font(True, 36)
    label = "-50% IN A MONTH"
    box = draw.textbbox((0, 0), label, font=badge_font)
    bw, bh = box[2] - box[0], box[3] - box[1]
    bx0, by0 = W - 40 - (bw + 44), 210
    draw.rounded_rectangle([bx0, by0, bx0 + bw + 44, by0 + bh + 30],
                           radius=16, fill=RED)
    draw.text((bx0 + 22, by0 + 15), label, font=badge_font, fill=WHITE)

    # Robot on the right, padlock under its hand, speech bubble above.
    hand_x, hand_y = draw_robot(draw, 800, 430)
    draw_padlock(draw, hand_x - 90, hand_y + 60)
    draw_speech(draw, 700, 300, "FOUND IT!")

    # Small gold coins scattered at the bottom of the scene.
    for cx, cy, r in ((120, 830, 26), (900, 840, 22), (820, 800, 16)):
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD,
                     outline=GOLD_DARK, width=4)
        draw.text((cx - 8, cy - 14), "B", font=load_font(True, 28),
                  fill=WHITE)

    # Bottom caption bar.
    draw.rectangle([0, 880, W, H], fill=NAVY)
    draw.rectangle([0, 880, W, 888], fill=GOLD)
    centered(draw, W // 2, 912, "AI PICKED THE LOCK — BTC CAUGHT A COLD",
             load_font(True, 40), WHITE)
    centered(draw, W // 2, 968, "CRYPTO DESK",
             load_font(True, 24), GOLD)

    img.save(OUT, "PNG")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
