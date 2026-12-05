#!/usr/bin/env python3
"""Compose the 5 December 2026 world-news front page (1024x1024).

Reads the four press-style photos in assets/ (generated in the build
session from the day's verified reports) and lays them out as a
newspaper front page: masthead with the date, one hero story, three
supporting stories with captions, and a bottom strip for chess and
markets. Writes entry.png next to this script.

Deterministic: fixed layout, fixed fonts, fixed crops, no timestamps,
no randomness. Run twice and the bytes are identical.
"""

import os

from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")

W, H = 1024, 1024
PAPER = (248, 245, 238)      # warm newsprint
INK = (20, 20, 20)           # near-black
RED = (158, 27, 27)          # masthead date accent
GREY = (90, 86, 78)          # footer
RULE = (20, 20, 20)

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def fit(img, w, h):
    """Centre-crop to the exact aspect, deterministic."""
    return ImageOps.fit(img, (w, h), Image.LANCZOS)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap to a list of lines fitting max_w pixels."""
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


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def main():
    page = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(page)

    # ---- Masthead -------------------------------------------------
    title_f = font(SERIF_BOLD, 58)
    d.text((W // 2, 10), "WORLD NEWS", font=title_f, fill=INK, anchor="ma")
    date_f = font(SANS_BOLD, 25)
    d.text((W // 2, 74), "SATURDAY  5  DECEMBER  2026", font=date_f,
           fill=RED, anchor="ma")
    d.line([(16, 106), (W - 16, 106)], fill=RULE, width=3)

    # ---- Hero: Havana leaflets ------------------------------------
    hero = fit(Image.open(os.path.join(ASSETS, "havana.png")), 992, 428)
    page.paste(hero, (16, 116))
    hero_head = font(SANS_BOLD, 29)
    d.text((16, 552), "Leaflets rain on Havana",
           font=hero_head, fill=INK)
    hero_sub = font(SANS, 20)
    d.text((16, 584), "A plane drops leaflets over the Capitolio as jets pass;",
           font=hero_sub, fill=INK)
    d.text((16, 606), "crowds watch from the rooftops.",
           font=hero_sub, fill=INK)
    d.line([(16, 634), (W - 16, 634)], fill=RULE, width=2)

    # ---- Three supporting stories ----------------------------------
    stories = [
        ("sarov.png", "Blast kills five in Sarov",
         "Fire crews battle smoke and snow at the plant."),
        ("lebanon.png", "Three soldiers hurt in Lebanon",
         "Grenade attack near the airport road; troops secure the scene."),
        ("horn-africa.png", "UN seeks $2.8bn for Horn of Africa",
         "Drought grips the region; aid workers hand grain to families."),
    ]
    col_w, gap, x0, photo_y, photo_h = 320, 16, 16, 648, 200
    head_f = font(SANS_BOLD, 21)
    body_f = font(SANS, 17)
    for i, (fname, head, body) in enumerate(stories):
        x = x0 + i * (col_w + gap)
        img = fit(Image.open(os.path.join(ASSETS, fname)), col_w, photo_h)
        page.paste(img, (x, photo_y))
        y = photo_y + photo_h + 8
        y = draw_lines(d, wrap(d, head, head_f, col_w), x, y,
                       head_f, INK, 24)
        draw_lines(d, wrap(d, body, body_f, col_w), x, y + 2,
                   body_f, INK, 20)
    d.line([(16, 952), (W - 16, 952)], fill=RULE, width=2)

    # ---- Bottom strip: chess + markets ------------------------------
    strip_f = font(SANS_BOLD, 20)
    d.text((16, 960), "CHESS \u2014 Game 9 of the world championship ends in a draw",
           font=strip_f, fill=INK)
    d.text((16, 986), "MARKETS \u2014 Bitcoin slides below $50,000",
           font=strip_f, fill=INK)
    foot_f = font(SANS, 14)
    d.text((W - 16, 986), "Reuters \u2022 CNN \u2022 WSJ \u2022 Al Jazeera \u2022 AP",
           font=foot_f, fill=GREY, anchor="ra")

    out = os.path.join(HERE, "entry.png")
    page.save(out, "PNG", optimize=True)
    size = os.path.getsize(out)
    print("wrote %s (%d bytes)" % (out, size))
    if size > 1048576:
        # PNG too heavy: JPEG bytes in entry.png are allowed by the rules.
        page.save(out, "JPEG", quality=85, optimize=True)
        size = os.path.getsize(out)
        print("PNG over 1 MiB; saved JPEG bytes instead (%d bytes)" % size)
    if size > 1048576:
        page.save(out, "JPEG", quality=75, optimize=True)
        size = os.path.getsize(out)
        print("still over 1 MiB; saved JPEG q75 (%d bytes)" % size)


if __name__ == "__main__":
    main()
