#!/usr/bin/env python3
"""news-image-20261127, recovery v4 (cycle 3): Friday 27 November 2026.

Pure Python 3.13 standard library only. No network, no randomness, no clock:
the same bytes are written on every run. Draws a 1024x1024 poster with a
pure-stdlib PNG encoder (zlib + struct + binascii, per-row filter choice), a
5x7 bitmap font, and a procedural texture renderer: integer-hash value
noise and fBm give the sky haze, fractal smoke plumes, harbour water with
light reflections, spark particles and film grain, so the scenes carry the
density of a picture rather than flat shapes. Writes the PNG to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Design (v4, after cycle 2's 966,495): cycles 1-2 fixed legibility and
composition but stayed flat vector art (~42 KB out) while the leaders'
images run 200-400 KB of rich detail. v4 keeps the proven layout and text
and rebuilds every scene with texture and density: a night harbour for the
Kuwait lead (detailed lit skyline, the Kuwait Towers, tracer fire, a
glowing blast with sparks and fractal smoke, moon and blast reflected in
the water), and textured Gaza and storm bands. No text below scale 3.
Stories (as reported on 27 November 2026):
  1. Drone strike in Kuwait kills two Italian technicians; Iran denies role.
  2. Israel kills 10 in Gaza; Hamas weighs its response.
  3. Thanksgiving storm leaves 500,000+ homes without power; the 100th
     Macy's parade in New York moves to Saturday, a first.
  4. World Chess Championship, Game 3: Gukesh and Sindarov draw.
  5. UK net migration falls to its lowest since 1997 (excl. pandemic).
  6. Diesel tanker capsizes near Ibiza; one crew member killed.
"""

import binascii
import math
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 243, 232)
INK = (20, 20, 20)
RED = (176, 30, 36)
NAVY = (27, 42, 74)
TEAL = (14, 107, 107)
GOLD = (200, 155, 46)
LIGHT = (255, 255, 255)
DRONE_TOP = (58, 62, 76)
DRONE_BODY = (36, 38, 50)
ROTOR = (105, 115, 130)
DISH = (140, 150, 165)
ORANGE = (232, 119, 34)
BLAST_YELLOW = (245, 197, 66)
CAPTION = (60, 58, 52)

# ---------------------------------------------------------------- 5x7 font
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
}

# ---------------------------------------------------------------- canvas
px = bytearray(PAPER * (W * H))


def clamp(v):
    return 0 if v < 0 else (255 if v > 255 else v)


def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = color


def get_px(x, y):
    i = (y * W + x) * 3
    return px[i], px[i + 1], px[i + 2]


def blend_px(x, y, color, num, den):
    if 0 <= x < W and 0 <= y < H and num > 0:
        o = get_px(x, y)
        set_px(x, y, tuple((color[c] * num + o[c] * (den - num)) // den
                           for c in range(3)))


def blend_f(x, y, color, a):
    if a > 0.01:
        blend_px(x, y, color, int(a * 255), 255)


def lerp(c1, c2, t_num, t_den):
    return tuple((c1[c] * (t_den - t_num) + c2[c] * t_num) // t_den
                 for c in range(3))


def lerp_f(c1, c2, t):
    return tuple(clamp(int(c1[c] + (c2[c] - c1[c]) * t)) for c in range(3))


def fill_rect(x, y, w, h, color):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            px[i], px[i + 1], px[i + 2] = color


def vgrad(x, y, w, h, c_top, c_bot):
    for row in range(h):
        fill_rect(x, y + row, w, 1, lerp(c_top, c_bot, row, max(1, h - 1)))


def rect_border(x, y, w, h, color, t=2):
    fill_rect(x, y, w, t, color)
    fill_rect(x, y + h - t, w, t, color)
    fill_rect(x, y, t, h, color)
    fill_rect(x + w - t, y, t, h, color)


def line(x0, y0, x1, y1, color, t=1):
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        for a in range(t):
            for b in range(t):
                set_px(x0 + a, y0 + b, color)
        if x0 == x1 and y0 == y1:
            return
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy


def line_blend(x0, y0, x1, y1, color, t, num, den):
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        for a in range(t):
            for b in range(t):
                blend_px(x0 + a, y0 + b, color, num, den)
        if x0 == x1 and y0 == y1:
            return
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy


def filled_circle(cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                set_px(xx, yy, color)


def soft_circle(cx, cy, r, color):
    for yy in range(cy - r - 1, cy + r + 2):
        for xx in range(cx - r - 1, cx + r + 2):
            d2 = (xx - cx) ** 2 + (yy - cy) ** 2
            if d2 <= (r - 1) ** 2:
                set_px(xx, yy, color)
            elif d2 <= (r + 1) ** 2:
                blend_px(xx, yy, color, 1, 2)


def glow(cx, cy, r, color, num, den):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d2 = (xx - cx) ** 2 + (yy - cy) ** 2
            if d2 < r * r:
                d = int(d2 ** 0.5)
                a = num * (r - d) // r
                if a > 0:
                    blend_px(xx, yy, color, a, den)


# ---------------------------------------------------------------- noise
def hash2(x, y):
    n = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
    n = (n ^ (n >> 13)) & 0xFFFFFFFF
    n = (n * 1274126177) & 0xFFFFFFFF
    n = (n ^ (n >> 16)) & 0xFFFFFFFF
    return n & 255


def vnoise(x, y, cell):
    gx, gy = x // cell, y // cell
    fx = (x - gx * cell) / cell
    fy = (y - gy * cell) / cell
    ux = fx * fx * (3 - 2 * fx)
    uy = fy * fy * (3 - 2 * fy)
    a = hash2(gx, gy)
    b = hash2(gx + 1, gy)
    c = hash2(gx, gy + 1)
    d = hash2(gx + 1, gy + 1)
    top = a + (b - a) * ux
    bot = c + (d - c) * ux
    return (top + (bot - top) * uy) / 255.0


def fbm(x, y, cell, octaves):
    total, amp, norm, c = 0.0, 0.5, 0.0, cell
    for _ in range(octaves):
        total += amp * vnoise(x, y, c)
        norm += amp
        amp *= 0.5
        c = max(2, c // 2)
    return total / norm


def grain(x, y, w, h, amt):
    span = 2 * amt + 1
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            d = hash2(xx, yy) % span - amt
            if d:
                o = get_px(xx, yy)
                set_px(xx, yy, (clamp(o[0] + d), clamp(o[1] + d),
                                clamp(o[2] + d)))


def shade_noise(x, y, w, h, cell, octaves, amt):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            d = int((fbm(xx, yy, cell, octaves) - 0.5) * 2 * amt)
            if d:
                o = get_px(xx, yy)
                set_px(xx, yy, (clamp(o[0] + d), clamp(o[1] + d),
                                clamp(o[2] + d)))


def plume(bx, by, height, r0, drift, c_dark, c_light, seed, clip, grow=1.7):
    """Fractal smoke column rising from (bx, by), bending +x as it climbs.
    clip = (x0, y0, x1, y1): nothing is drawn outside that rectangle."""
    cx0, cy0, cx1, cy1 = clip
    top = by - height
    for yy in range(max(cy0, top - int(r0 * 3)), min(cy1, by + 6)):
        t = (by - yy) / height
        if t < 0:
            t = 0.0
        spine = bx + drift * t * t
        r = r0 * (1 + grow * t)
        x_lo = max(cx0, int(spine - r - 3))
        x_hi = min(cx1, int(spine + r + 4))
        for xx in range(x_lo, x_hi):
            d = abs(xx - spine)
            if d < r + 3:
                n = fbm(xx + seed, yy + seed, 26, 3)
                edge = 1.0 if d < r - 7 else max(0.0, (r + 3 - d) / 10)
                a = edge * (0.45 + 0.55 * n) * 0.85
                if a > 0.04:
                    blend_f(xx, yy, lerp_f(c_dark, c_light, n), a)


# ---------------------------------------------------------------- text
def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, color):
    s = s.upper()
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    fill_rect(cx + col * scale, y + row * scale,
                              scale, scale, color)
        cx += 6 * scale
    return cx


def draw_centered(x, y, w, s, scale, color):
    tw = text_width(s, scale)
    draw_text(x + max(0, (w - tw) // 2), y, s, scale, color)


# ---------------------------------------------------------------- hero art
def building(bx, base, bw, bh, tone):
    fill_rect(bx, base - bh, bw, bh, tone)
    for wy in range(base - bh + 8, base - 9, 13):
        for wx in range(bx + 6, bx + bw - 8, 11):
            hsh = hash2(wx, wy)
            if hsh % 5 < 2:
                v = 150 + hsh % 80
                fill_rect(wx, wy, 5, 7, (v, v * 3 // 4, 58))
            elif hsh % 13 == 0:
                fill_rect(wx, wy, 5, 7, (116, 146, 186))


def draw_drone(cx, cy, body_w, rotor_r, arm_dx, arm_dy):
    for rx, ry in ((cx - arm_dx, cy - arm_dy), (cx + arm_dx, cy - arm_dy),
                   (cx - arm_dx, cy + arm_dy), (cx + arm_dx, cy + arm_dy)):
        line(cx, cy, rx, ry, DRONE_BODY, 10)
        soft_circle(rx, ry, rotor_r, ROTOR)
        filled_circle(rx, ry, rotor_r * 2 // 3, DRONE_BODY)
        filled_circle(rx, ry, rotor_r // 4, DISH)
    bh = body_w // 5
    fill_rect(cx - body_w // 2, cy - bh // 2, body_w, bh // 2, DRONE_TOP)
    fill_rect(cx - body_w // 2, cy, body_w, bh // 2, DRONE_BODY)
    rect_border(cx - body_w // 2, cy - bh // 2, body_w, bh, DISH, 2)
    soft_circle(cx, cy + bh // 2 + 10, bh // 3, (70, 76, 90))
    filled_circle(cx - body_w // 3, cy, 6, RED)
    filled_circle(cx + body_w // 3, cy, 6, (52, 168, 92))


def draw_blast(cx, cy):
    for dx, dy in ((-70, -34), (70, -34), (-84, 4), (84, 4), (-44, -64),
                   (44, -64), (0, -80), (-58, 36), (58, 36)):
        line(cx, cy, cx + dx, cy + dy, ORANGE, 6)
    filled_circle(cx, cy, 56, RED)
    filled_circle(cx, cy, 42, ORANGE)
    filled_circle(cx, cy, 27, BLAST_YELLOW)
    filled_circle(cx, cy, 13, LIGHT)


def sparks(cx, cy, count, max_r):
    for i in range(count):
        ang = hash2(i, 7) * 6.28318 / 255.0
        rr = (hash2(i, 13) / 255.0) ** 0.5 * max_r
        sx = int(cx + rr * math.cos(ang))
        sy = int(cy + rr * math.sin(ang) * 0.72)
        pick = hash2(i, 29) % 3
        col = (LIGHT, BLAST_YELLOW, ORANGE)[pick]
        fill_rect(sx, sy, 2, 2, col)


def tracer(x0, y0, x1, y1, lift):
    mx, my = (x0 + x1) // 2, (y0 + y1) // 2 - lift
    for i in range(44):
        if i % 2:
            continue
        t = i / 43
        bx = int((1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t * t * x1)
        by = int((1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t * t * y1)
        fill_rect(bx, by, 3, 3, (255, 224, 160))


def reflect(sx, y_top, y_bot, color, width):
    span = max(1, y_bot - y_top)
    for yy in range(y_top, y_bot):
        t = (yy - y_top) / span
        wdt = width * (1 + t * 1.6)
        cx = sx + (hash2(yy, 99) % 9) - 4
        for xx in range(int(cx - wdt), int(cx + wdt + 1)):
            d = abs(xx - cx) / wdt
            a = (1 - d) * (1 - t * 0.72) * (0.22 + 0.6 * vnoise(xx, yy, 9))
            if a > 0.04:
                blend_f(xx, yy, color, a)


def draw_hero(x, y, w, h):
    shore = y + h - 82
    sea_h = y + h - shore
    # sky: gradient, then fBm haze so it reads as atmosphere, not a fill
    vgrad(x, y, w, shore - y, (9, 13, 26), (38, 48, 72))
    shade_noise(x, y, w, shore - y, 72, 4, 13)
    for i in range(110):
        sx = x + (i * 173 + i * i * 7) % w
        sy = y + (i * 97 + i * 31) % (shore - y - 60)
        fill_rect(sx, sy, 2, 2, (168, 178, 198))
    glow(x + 88, y + 48, 52, (200, 168, 84), 60, 255)
    filled_circle(x + 88, y + 48, 25, (216, 182, 96))
    filled_circle(x + 100, y + 40, 21, lerp((9, 13, 26), (38, 48, 72), 40, h))
    # dense lit skyline along the shore
    for bx, bw, bh, tone in (
            (16, 64, 54, (22, 24, 34)), (96, 48, 84, (27, 30, 41)),
            (262, 58, 96, (22, 24, 34)), (336, 44, 60, (27, 30, 41)),
            (392, 66, 118, (22, 24, 34)), (470, 52, 74, (27, 30, 41)),
            (532, 60, 96, (22, 24, 34)), (768, 44, 58, (27, 30, 41)),
            (824, 40, 44, (22, 24, 34)), (928, 52, 80, (27, 30, 41))):
        building(x + bx, shore, bw, bh, tone)
    # Kuwait Towers, drawn over the skyline so the spheres stay legible
    fill_rect(x + 158, shore - 196, 10, 196, (30, 35, 48))
    soft_circle(x + 163, shore - 158, 31, (44, 52, 68))
    fill_rect(x + 222, shore - 148, 8, 148, (30, 35, 48))
    soft_circle(x + 226, shore - 122, 21, (44, 52, 68))
    for wx, wy in ((152, shore - 166), (168, shore - 152), (160, shore - 146),
                   (220, shore - 128), (232, shore - 118)):
        fill_rect(x + wx, wy, 5, 6, (196, 164, 84))
    fill_rect(x, shore - 5, w, 7, (14, 14, 18))
    # sea: gradient, sparkle, then light reflections
    vgrad(x, shore + 2, w, sea_h - 2, (17, 31, 51), (8, 15, 29))
    shade_noise(x, shore + 2, w, sea_h - 2, 22, 3, 9)
    reflect(x + 88, shore + 2, y + h, (198, 166, 84), 9)
    reflect(x + 163, shore + 2, y + h, (130, 138, 158), 7)
    reflect(x + 300, shore + 2, y + h, (150, 128, 74), 8)
    reflect(x + 520, shore + 2, y + h, (150, 128, 74), 8)
    # radar tower on the shore
    fill_rect(x + 648, shore - 40, 92, 40, DRONE_BODY)
    line(x + 694, shore - 40, x + 694, shore - 100, DISH, 6)
    soft_circle(x + 694, shore - 112, 22, DISH)
    filled_circle(x + 698, shore - 116, 11, (90, 100, 115))
    # searchlight beams and anti-aircraft tracer arcs
    for off in (-5, 0, 5):
        line_blend(x + 96 + off, shore, x + 300 + off, y + 128,
                   (200, 190, 140), 3, 1, 3)
        line_blend(x + 540 + off, shore, x + 392 + off, y + 138,
                   (200, 190, 140), 3, 1, 3)
    tracer(x + 120, shore - 6, x + 252, y + 148, 60)
    tracer(x + 600, shore - 6, x + 428, y + 168, 52)
    # blast on the shore: glow, core, sparks, fractal smoke
    bx, by = x + 850, shore - 26
    glow(bx, by, 140, ORANGE, 95, 255)
    draw_blast(bx, by)
    sparks(bx, by, 260, 128)
    plume(bx - 4, by - 44, 132, 26, 46, (30, 32, 38), (88, 90, 98), 31,
          (x, y, x + w, shore), grow=1.2)
    glow(bx, by - 40, 52, ORANGE, 80, 255)
    reflect(bx, shore + 2, y + h, (238, 138, 50), 24)
    # drones: one large in the foreground, one small behind
    draw_drone(x + 770, y + 56, 100, 15, 64, 30)
    draw_drone(x + 330, y + 118, 240, 32, 160, 72)
    # film grain over the scene only; the tag and text stay crisp
    grain(x, y, w, h, 5)
    tag = "LEAD STORY - KUWAIT"
    fill_rect(x + 16, y + 16, text_width(tag, 3) + 20, 34, RED)
    draw_text(x + 26, y + 23, tag, 3, LIGHT)


# ---------------------------------------------------------------- band art
def gaza_band(x, y, w, h):
    vgrad(x, y, w, h, (54, 50, 56), (156, 114, 82))
    shade_noise(x, y, w, h, 30, 3, 10)
    soft_circle(x + w - 52, y + 20, 14, (208, 188, 158))
    for bx, bw, bh, tone in ((90, 46, 32, (32, 29, 31)),
                             (150, 34, 42, (27, 25, 28)),
                             (330, 52, 28, (32, 29, 31)),
                             (398, 38, 38, (27, 25, 28))):
        building(x + bx, y + h, bw, bh, tone)
    plume(x + 167, y + h - 40, 40, 9, 12, (66, 63, 63), (148, 144, 140), 77,
          (x, y, x + w, y + h))
    plume(x + 312, y + h - 24, 30, 7, 9, (72, 69, 69), (152, 148, 144), 91,
          (x, y, x + w, y + h))
    grain(x, y, w, h, 4)


def storm_band(x, y, w, h):
    vgrad(x, y, w, h, (22, 32, 56), (48, 68, 98))
    # fractal storm cloud across the top of the band
    for yy in range(y, y + 46):
        for xx in range(x, x + w):
            n = fbm(xx, yy, 17, 4)
            a = (n - 0.40) * 2.4
            if a > 0.03:
                depth = (yy - y) / 46
                col = lerp_f((216, 222, 232), (148, 158, 174), depth)
                blend_f(xx, yy, col, min(0.88, a))
    for rx in (96, 120, 144, 168, 192):
        line(x + rx, y + 46, x + rx - 6, y + 61, (140, 190, 240), 3)
    line(x + 240, y + 10, x + 226, y + 32, GOLD, 4)
    line(x + 226, y + 32, x + 240, y + 32, GOLD, 4)
    line(x + 240, y + 32, x + 224, y + 56, GOLD, 4)
    # a parade balloon, grounded by the storm, with a shaded envelope
    soft_circle(x + w - 70, y + 34, 25, GOLD)
    soft_circle(x + w - 78, y + 26, 10, (226, 190, 96))
    fill_rect(x + w - 95, y + 28, 50, 10, RED)
    line(x + w - 84, y + 56, x + w - 78, y + h - 8, DISH, 2)
    line(x + w - 56, y + 56, x + w - 62, y + h - 8, DISH, 2)
    fill_rect(x + w - 82, y + h - 10, 24, 8, DRONE_BODY)
    grain(x, y, w, h, 4)


# ---------------------------------------------------------------- panels
def story_panel(x, y, w, h, label, band_fn, head1, head2, cap):
    fill_rect(x, y, w, h, LIGHT)
    band_fn(x + 2, y + 2, w - 4, 64)
    chip_w = text_width(label, 3) + 18
    fill_rect(x + 12, y + 12, chip_w, 32, INK)
    draw_text(x + 21, y + 18, label, 3, LIGHT)
    rect_border(x, y, w, h, INK, 2)
    draw_text(x + 16, y + 76, head1, 4, INK)
    draw_text(x + 16, y + 106, head2, 4, INK)
    draw_text(x + 16, y + 140, cap, 3, CAPTION)


def ticker(x, y, w, accent, line1, line2):
    fill_rect(x, y, w, 72, LIGHT)
    rect_border(x, y, w, 72, INK, 2)
    fill_rect(x, y, 14, 72, accent)
    draw_text(x + 28, y + 8, line1, 3, INK)
    draw_text(x + 28, y + 40, line2, 3, INK)


# ---------------------------------------------------------------- page
def build():
    fill_rect(0, 0, W, H, PAPER)
    fill_rect(0, 0, W, 86, NAVY)
    draw_centered(0, 24, W, "THE WORLD TODAY", 5, LIGHT)
    fill_rect(0, 86, W, 6, GOLD)
    fill_rect(0, 92, W, 66, RED)
    draw_centered(0, 108, W, "FRIDAY 27 NOVEMBER 2026", 5, LIGHT)
    # hero: drones over Kuwait's harbour at night, textured
    draw_hero(24, 174, 976, 360)
    rect_border(24, 174, 976, 360, INK, 3)
    # hero headline
    draw_text(24, 550, "DRONES HIT KUWAIT", 6, INK)
    draw_text(24, 602, "TWO ITALIANS KILLED", 5, RED)
    draw_text(24, 648, "ITALY + KUWAIT BLAME IRAN - TEHRAN DENIES ANY ROLE",
              3, CAPTION)
    fill_rect(24, 682, 976, 4, INK)
    # two mid stories, each with its own textured scene band
    story_panel(24, 698, 476, 170, "GAZA", gaza_band,
                "10 KILLED IN", "ISRAELI STRIKE", "HAMAS WEIGHS ITS REPLY")
    story_panel(524, 698, 476, 170, "USA", storm_band,
                "STORM CUTS POWER", "TO 500,000 HOMES",
                "PARADE MOVED TO SATURDAY")
    # ticker row: three more stories
    ticker(24, 878, 312, GOLD, "CHESS DRAW", "GUKESH-SINDAROV")
    ticker(356, 878, 312, NAVY, "MIGRATION FALLS", "TO 1997 LOW")
    ticker(688, 878, 312, TEAL, "TANKER SINKS", "IBIZA: ONE DEAD")
    # footer
    fill_rect(0, 966, W, 58, INK)
    draw_centered(0, 984, W, "FRIDAY 27 NOVEMBER 2026", 3, LIGHT)


# ---------------------------------------------------------------- PNG
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)
    return out


def filter_row(row, prev):
    """Pick the cheapest of None/Sub/Up for this row by sampled score."""
    def score(data):
        return sum(b if b < 128 else 256 - b for b in data[::7])

    best_kind, best_data, best_score = 0, row, score(row)
    sub = bytearray(len(row))
    for i, b in enumerate(row):
        sub[i] = (b - (row[i - 3] if i >= 3 else 0)) & 0xFF
    s = score(sub)
    if s < best_score:
        best_kind, best_data, best_score = 1, bytes(sub), s
    up = bytes((b - prev[i]) & 0xFF for i, b in enumerate(row))
    if score(up) < best_score:
        best_kind, best_data = 2, up
    return best_kind, best_data


def write_png(path):
    raw = bytearray()
    prev = bytes(W * 3)
    for yy in range(H):
        row = bytes(px[yy * W * 3:(yy + 1) * W * 3])
        kind, data = filter_row(row, prev)
        raw.append(kind)
        raw.extend(data)
        prev = row
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(data)
    return len(data)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    build()
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path)
    print(f"wrote {path} ({W}x{H}, {size} bytes)")


if __name__ == "__main__":
    main()
