#!/usr/bin/env python3
"""news-image-20261127, recovery v3 (cycle 2): Friday 27 November 2026.

Pure Python 3.13 standard library only. No network, no randomness, no clock:
the same bytes are written on every run. Draws a 1024x1024 poster with a
pure-stdlib PNG encoder (zlib + struct + binascii), a 5x7 bitmap font, and a
small shading renderer (vertical gradients, radial glow, soft-edged circles,
alpha-blended light beams), then writes it to $MAKEFUN_OUTPUT_DIR/entry.png
(default /output/entry.png).

Design (v3, after cycle 1's 965,749 / 10W/1D/1L): cycle 1 fixed legibility
but its scene was flat diagram art. v3 keeps the proven layout and text, and
rebuilds the pictures: a taller hero with a gradient night sky, a glowing
blast with a smoke plume, the Kuwait Towers on the skyline for place, and
illustrated scene bands (not text-only panels) for Gaza and the US storm.
No text anywhere is smaller than scale 3.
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
GROUND = (24, 24, 28)
SILHOUETTE = (22, 24, 34)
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


def lerp(c1, c2, t_num, t_den):
    return tuple((c1[c] * (t_den - t_num) + c2[c] * t_num) // t_den
                 for c in range(3))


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


def smoke(cx, cy, r, shades):
    offsets = ((0, 0, r), (r // 3, -r * 4 // 5, r * 9 // 10),
               (r * 2 // 3, -r * 8 // 5, r * 3 // 4),
               (r, -r * 23 // 10, r * 3 // 5))
    for i, (ox, oy, rr) in enumerate(offsets):
        soft_circle(cx + ox, cy + oy, rr, shades[i % len(shades)])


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
    filled_circle(cx + body_w // 4, cy, bh // 5, RED)


def draw_blast(cx, cy):
    for dx, dy in ((-70, -34), (70, -34), (-84, 4), (84, 4), (-44, -64),
                   (44, -64), (0, -80), (-58, 36), (58, 36)):
        line(cx, cy, cx + dx, cy + dy, ORANGE, 6)
    filled_circle(cx, cy, 56, RED)
    filled_circle(cx, cy, 42, ORANGE)
    filled_circle(cx, cy, 27, BLAST_YELLOW)
    filled_circle(cx, cy, 13, LIGHT)


def draw_hero(x, y, w, h):
    gy = y + h - 46
    vgrad(x, y, w, h, (10, 14, 28), (40, 50, 74))
    for i in range(80):
        sx = x + (i * 173 + i * i * 7) % w
        sy = y + (i * 97 + i * 31) % (h - 170)
        fill_rect(sx, sy, 3, 3, (150, 160, 180))
    # crescent moon, cut from the local sky colour
    filled_circle(x + 88, y + 48, 26, GOLD)
    filled_circle(x + 100, y + 40, 22, lerp((10, 14, 28), (40, 50, 74), 40, h))
    # Kuwait Towers: the city's unmistakable silhouette
    fill_rect(x + 158, gy - 196, 10, 196, SILHOUETTE)
    soft_circle(x + 163, gy - 158, 31, (30, 36, 52))
    fill_rect(x + 222, gy - 148, 8, 148, SILHOUETTE)
    soft_circle(x + 226, gy - 122, 21, (30, 36, 52))
    # skyline
    for bx, bw, bh in ((30, 70, 60), (300, 54, 88), (376, 80, 44),
                       (470, 64, 70), (880, 72, 64)):
        fill_rect(x + bx, gy - bh, bw, bh, SILHOUETTE)
        for wy in range(gy - bh + 10, gy - 12, 18):
            fill_rect(x + bx + 12, wy, 7, 9, GOLD)
            fill_rect(x + bx + bw - 20, wy, 7, 9, GOLD)
    fill_rect(x, gy, w, 46, GROUND)
    # radar tower on the ground, centre-right
    fill_rect(x + 606, gy - 40, 92, 40, DRONE_BODY)
    line(x + 652, gy - 40, x + 652, gy - 100, DISH, 6)
    soft_circle(x + 652, gy - 112, 22, DISH)
    filled_circle(x + 656, gy - 116, 11, (90, 100, 115))
    # searchlight beams sweeping up
    for off in (-5, 0, 5):
        line_blend(x + 96 + off, gy, x + 300 + off, y + 130, (200, 190, 140),
                   3, 1, 3)
        line_blend(x + 540 + off, gy, x + 390 + off, y + 140,
                   (200, 190, 140), 3, 1, 3)
    # blast: glow, core, then its smoke plume
    bx, by = x + 826, gy - 30
    glow(bx, by, 130, ORANGE, 90, 255)
    draw_blast(bx, by)
    smoke(bx - 6, by - 66, 34, ((96, 98, 106), (112, 114, 122),
                               (128, 130, 138), (144, 146, 154)))
    # drones: one large in the foreground, one small behind
    draw_drone(x + 742, y + 66, 100, 15, 64, 30)
    draw_drone(x + 330, y + 118, 240, 32, 160, 72)
    # scene tag
    tag = "LEAD STORY - KUWAIT"
    fill_rect(x + 16, y + 16, text_width(tag, 3) + 20, 34, RED)
    draw_text(x + 26, y + 23, tag, 3, LIGHT)


# ---------------------------------------------------------------- band art
def gaza_band(x, y, w, h):
    vgrad(x, y, w, h, (52, 50, 58), (150, 110, 80))
    soft_circle(x + w - 52, y + 20, 14, (206, 186, 156))
    for bx, bw, bh in ((90, 46, 30), (150, 34, 40), (330, 52, 26),
                       (398, 38, 36)):
        fill_rect(x + bx, y + h - bh, bw, bh, (30, 28, 30))
    smoke(x + 167, y + h - 38, 12, ((72, 70, 72), (86, 84, 86),
                                    (100, 98, 100), (114, 112, 114)))
    smoke(x + 310, y + h - 22, 10, ((78, 76, 78), (92, 90, 92),
                                    (106, 104, 106), (120, 118, 120)))


def storm_band(x, y, w, h):
    vgrad(x, y, w, h, (24, 34, 58), (50, 70, 100))
    soft_circle(x + 110, y + 24, 20, (198, 206, 218))
    soft_circle(x + 140, y + 18, 24, (210, 218, 230))
    soft_circle(x + 170, y + 26, 18, (198, 206, 218))
    for rx in (96, 120, 144, 168, 192):
        line(x + rx, y + 44, x + rx - 6, y + 60, (140, 190, 240), 3)
    line(x + 240, y + 10, x + 226, y + 32, GOLD, 4)
    line(x + 226, y + 32, x + 240, y + 32, GOLD, 4)
    line(x + 240, y + 32, x + 224, y + 56, GOLD, 4)
    # a parade balloon, grounded by the storm
    soft_circle(x + w - 70, y + 34, 25, GOLD)
    fill_rect(x + w - 95, y + 28, 50, 10, RED)
    line(x + w - 84, y + 56, x + w - 78, y + h - 8, DISH, 2)
    line(x + w - 56, y + 56, x + w - 62, y + h - 8, DISH, 2)
    fill_rect(x + w - 82, y + h - 10, 24, 8, DRONE_BODY)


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
    # hero: drones over Kuwait at night, taller and shaded
    draw_hero(24, 174, 976, 360)
    rect_border(24, 174, 976, 360, INK, 3)
    # hero headline
    draw_text(24, 550, "DRONES HIT KUWAIT", 6, INK)
    draw_text(24, 602, "TWO ITALIANS KILLED", 5, RED)
    draw_text(24, 648, "ITALY + KUWAIT BLAME IRAN - TEHRAN DENIES ANY ROLE",
              3, CAPTION)
    fill_rect(24, 682, 976, 4, INK)
    # two mid stories, each with its own scene band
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


def write_png(path):
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw.extend(px[yy * W * 3:(yy + 1) * W * 3])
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
