"""news-image-20261205 v3 — Strait of Hormuz, 6 Dec 2026.

Flat illustration: five oil tankers ablaze in the Strait of Hormuz at dusk,
a US F-16 trailing smoke overhead, and a small unmanned drone boat racing
to the rescue. Pure stdlib rasteriser + hand-rolled PNG encoder (no PIL).
"""

import math
import os
import random
import struct
import zlib

W = 1024
H = 1024
HORIZON = 560

BASE = os.path.dirname(os.path.abspath(__file__))
RNG = random.Random(20261206)

SKY_TOP = (16, 14, 48)
SKY_MID = (96, 38, 84)
SKY_LOW = (255, 122, 46)
SEA_TOP = (16, 96, 104)
SEA_BOT = (5, 40, 56)
HULL = (20, 17, 26)
HULL_DARK = (12, 11, 18)
SMOKE = (58, 56, 66)


def clamp_byte(v):
    v = int(round(v))
    return 0 if v < 0 else 255 if v > 255 else v


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c1, c2, t):
    return (clamp_byte(lerp(c1[0], c2[0], t)),
            clamp_byte(lerp(c1[1], c2[1], t)),
            clamp_byte(lerp(c1[2], c2[2], t)))


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)

    def _row(self, y, x0, x1, color):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, x0)
        x1 = min(self.w, x1)
        if x1 <= x0:
            return
        i0 = (y * self.w + x0) * 3
        self.px[i0:(y * self.w + x1) * 3] = bytes(color) * (x1 - x0)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(self.h, y1)):
            self._row(y, x0, x1, color)

    def rect_alpha(self, x0, y0, x1, y1, color, alpha):
        inv = 1.0 - alpha
        for y in range(max(0, y0), min(self.h, y1)):
            for x in range(max(0, x0), min(self.w, x1)):
                i = (y * self.w + x) * 3
                self.px[i] = clamp_byte(color[0] * alpha + self.px[i] * inv)
                self.px[i + 1] = clamp_byte(color[1] * alpha + self.px[i + 1] * inv)
                self.px[i + 2] = clamp_byte(color[2] * alpha + self.px[i + 2] * inv)

    def circle(self, cx, cy, r, color):
        r = int(r)
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self._row(y, cx - dx, cx + dx + 1, color)

    def disc_alpha(self, cx, cy, r, color, alpha):
        r = int(r)
        inv = 1.0 - alpha
        for y in range(cy - r, cy + r + 1):
            if y < 0 or y >= self.h:
                continue
            dy = y - cy
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            for x in range(max(0, cx - dx), min(self.w, cx + dx + 1)):
                i = (y * self.w + x) * 3
                self.px[i] = clamp_byte(color[0] * alpha + self.px[i] * inv)
                self.px[i + 1] = clamp_byte(color[1] * alpha + self.px[i + 1] * inv)
                self.px[i + 2] = clamp_byte(color[2] * alpha + self.px[i + 2] * inv)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(cy - ry, cy + ry + 1):
            dy = (y - cy) / float(ry)
            if abs(dy) > 1:
                continue
            dx = int(rx * math.sqrt(1.0 - dy * dy))
            self._row(y, cx - dx, cx + dx + 1, color)

    def poly(self, pts, color):
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for k in range(n):
                x0, y0 = pts[k]
                x1, y1 = pts[(k + 1) % n]
                if y0 == y1:
                    continue
                if min(y0, y1) <= y < max(y0, y1):
                    xs.append(x0 + (y - y0) * (x1 - x0) / float(y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self._row(y, int(math.floor(xs[k])), int(math.ceil(xs[k + 1])) + 1, color)


def flame(cv, x, y_base, height, width):
    """Layered teardrop flame: red outer, orange mid, yellow core."""
    layers = [((214, 32, 22), 1.00, 1.00),
              ((255, 122, 26), 0.62, 0.92),
              ((255, 214, 90), 0.34, 0.78)]
    for color, wf, hf in layers:
        w = width * wf
        h = height * hf
        steps = 16
        for s in range(steps):
            t = s / float(steps - 1)
            yy = y_base - int(t * h)
            bulge = math.sin(math.pi * (1.0 - t)) ** 0.6
            r = max(1, int(w * (0.28 + 0.72 * bulge) * (1.0 - 0.55 * t)))
            xx = x + int(10 * t)
            cv.circle(xx, yy, r, color)


def smoke(cv, x, y_base, height):
    puffs = 13
    for s in range(puffs):
        t = s / float(puffs - 1)
        yy = y_base - int(t * height)
        xx = x + int(150 * t * t) + RNG.randint(-8, 8)
        rr = int(16 + t * 52)
        cv.disc_alpha(xx, yy, rr, SMOKE, 0.5)


def tanker(cv, x, y, w, h, funnel=True):
    """Dark tanker silhouette; y is the deck line, hull extends down h."""
    cv.poly([(x, y), (x + w, y), (x + w - int(0.07 * w), y + h),
             (x + int(0.03 * w), y + h)], HULL)
    cv.rect(x, y - 4, x + w, y + 2, HULL_DARK)
    sw = int(0.20 * w)
    sh = int(0.62 * h) + 12
    cv.rect(x + int(0.06 * w), y - sh, x + int(0.06 * w) + sw, y, (34, 30, 44))
    for k in range(3):
        wx = x + int(0.06 * w) + 6 + k * max(1, sw // 3)
        cv.rect(wx, y - sh + 6, wx + 6, y - sh + 12, (255, 170, 60))
    if funnel:
        fw = int(0.09 * w)
        fx = x + int(0.30 * w)
        cv.rect(fx, y - int(0.9 * h), fx + fw, y, (40, 34, 40))
        cv.rect(fx, y - int(0.9 * h), fx + fw, y - int(0.9 * h) + 6, (255, 110, 30))
    cv.rect(x + w - 8, y - int(0.7 * h), x + w - 6, y, HULL_DARK)


def jet(cv):
    """Diving F-16 silhouette, nose down-right, smoke trail behind."""
    cv.poly([(350, 230), (255, 158), (300, 246)], (16, 14, 24))
    cv.poly([(310, 214), (252, 196), (296, 240)], (16, 14, 24))
    for s in range(9):
        t = s / 8.0
        xx = int(300 - t * 130) + RNG.randint(-4, 4)
        yy = int(200 - t * 55) + RNG.randint(-4, 4)
        cv.disc_alpha(xx, yy, int(6 + t * 14), (120, 118, 128), 0.45)


def drone_boat(cv, x, y):
    """Small white unmanned rescue boat, bow left, wake trailing right."""
    cv.poly([(x + 34, y + 8), (x + 150, y + 26), (x + 150, y + 34),
             (x + 34, y + 14)], (220, 235, 235))
    cv.poly([(x + 34, y + 8), (x + 150, y - 6), (x + 150, y + 2),
             (x + 34, y + 12)], (200, 220, 222))
    cv.poly([(x, y), (x + 66, y), (x + 58, y + 20), (x + 8, y + 20)],
            (232, 232, 226))
    cv.rect(x + 8, y, x + 58, y + 4, (255, 110, 30))
    cv.rect(x + 22, y - 14, x + 44, y, (210, 210, 204))
    cv.rect(x + 32, y - 26, x + 34, y - 14, (60, 60, 66))
    cv.poly([(x + 34, y - 26), (x + 50, y - 21), (x + 34, y - 16)],
            (255, 110, 30))


def wave_rows(cv):
    for y, n, col in [(648, 6, (22, 112, 122)), (716, 7, (18, 100, 110)),
                      (800, 7, (14, 88, 100)), (884, 8, (12, 76, 90)),
                      (962, 8, (10, 64, 80))]:
        for _ in range(n):
            x = RNG.randint(0, W)
            w = RNG.randint(90, 260)
            cv.ellipse(x, y + RNG.randint(-6, 6), w, RNG.randint(5, 9), col)


def reflection(cv, x0, x1, y0):
    for x in range(x0, x1, 12):
        h = RNG.randint(50, 130)
        cv.rect_alpha(x, y0, x + 5, y0 + h, (255, 122, 40), 0.35)


def draw():
    cv = Canvas(W, H)
    # Sky: dusk gradient, deep indigo down to burnt orange at the horizon.
    for y in range(HORIZON):
        if y < 300:
            col = mix(SKY_TOP, SKY_MID, y / 300.0)
        else:
            col = mix(SKY_MID, SKY_LOW, (y - 300) / float(HORIZON - 300))
        cv._row(y, 0, W, col)
    # Clouds.
    cv.ellipse(180, 150, 150, 16, (52, 32, 74))
    cv.ellipse(330, 132, 110, 12, (52, 32, 74))
    cv.ellipse(760, 210, 190, 18, (64, 38, 84))
    cv.ellipse(880, 96, 120, 12, (44, 28, 66))
    # Low sun over the strait.
    cv.disc_alpha(700, 470, 175, (255, 150, 60), 0.30)
    cv.circle(700, 470, 90, (255, 200, 110))
    cv.circle(700, 470, 62, (255, 228, 155))
    # Diving jet + birds.
    jet(cv)
    for bx, by in [(180, 140), (224, 118), (148, 196)]:
        cv.poly([(bx, by), (bx + 8, by - 6), (bx + 16, by)], (20, 18, 30))
    # Sea: teal darkening with depth.
    for y in range(HORIZON, H):
        col = mix(SEA_TOP, SEA_BOT, (y - HORIZON) / float(H - HORIZON))
        cv._row(y, 0, W, col)
    wave_rows(cv)
    # Two distant tankers on the horizon, already burning.
    tanker(cv, 90, 566, 120, 20, funnel=False)
    flame(cv, 140, 566, 46, 18)
    tanker(cv, 880, 568, 130, 22, funnel=False)
    flame(cv, 930, 568, 50, 20)
    # Left tanker, mid-ground, burning.
    tanker(cv, 30, 628, 340, 54)
    flame(cv, 300, 628, 100, 38)
    smoke(cv, 300, 560, 260)
    # Main tanker, right, the biggest blaze.
    tanker(cv, 545, 612, 370, 62)
    flame(cv, 690, 612, 190, 64)
    flame(cv, 820, 612, 120, 44)
    smoke(cv, 690, 470, 300)
    smoke(cv, 820, 520, 240)
    # Firelight shimmering on the water.
    reflection(cv, 660, 790, 676)
    reflection(cv, 270, 330, 684)
    # Foreground swell.
    cv.ellipse(200, 1010, 260, 22, (8, 52, 66))
    cv.ellipse(800, 1020, 300, 24, (8, 52, 66))
    # Drone rescue boat racing toward the burning tankers.
    drone_boat(cv, 840, 800)
    for _ in range(10):
        fx = RNG.randint(880, 1010)
        fy = RNG.randint(790, 850)
        cv.circle(fx, fy, RNG.randint(2, 4), (235, 245, 245))
    return cv


def png_bytes(w, h, rgb):
    raw = b"".join(b"\x00" + bytes(rgb[y * w * 3:(y + 1) * w * 3])
                   for y in range(h))

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def verify_png(path):
    """Read back the written PNG and assert its header dimensions."""
    with open(path, "rb") as f:
        head = f.read(33)
    assert head[:8] == b"\x89PNG\r\n\x1a\n", "bad PNG signature"
    w, h = struct.unpack(">II", head[16:24])
    assert (w, h) == (W, H), "wrong dimensions %dx%d" % (w, h)
    print("verified: %s is %dx%d" % (path, w, h))


def main():
    cv = draw()
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    data = png_bytes(W, H, cv.px)
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)
    verify_png(path)
    print("wrote %s (%d bytes, script dir %s)" % (path, len(data), BASE))


if __name__ == "__main__":
    main()
