#!/usr/bin/env python3
"""news-image-20261127, recovery v2: the day in one picture, Friday 27 Nov 2026.

Pure Python 3.13 standard library only. No network, no randomness, no clock:
the same bytes are written on every run. Draws a 1024x1024 poster with a
pure-stdlib PNG encoder (zlib + struct + binascii) and a 5x7 bitmap font,
then writes it to $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Design (v2, after v1's 9W/1D/2L dev record): one dominant night scene of the
day's lead story fills the top half, and no text anywhere is smaller than
scale 3, so the whole image still reads at about 300 pixels across.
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
NIGHT = (16, 22, 38)
GROUND = (26, 26, 30)
SILHOUETTE = (20, 20, 28)
DRONE_BODY = (44, 46, 58)
ROTOR = (105, 115, 130)
DISH = (140, 150, 165)
BEAM = (190, 180, 130)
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


def fill_rect(x, y, w, h, color):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            px[i], px[i + 1], px[i + 2] = color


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


def filled_circle(cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                set_px(xx, yy, color)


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
        line(cx, cy, rx, ry, DRONE_BODY, 8)
        filled_circle(rx, ry, rotor_r, ROTOR)
        filled_circle(rx, ry, rotor_r // 3, DRONE_BODY)
    bh = body_w // 5
    fill_rect(cx - body_w // 2, cy - bh // 2, body_w, bh, DRONE_BODY)
    rect_border(cx - body_w // 2, cy - bh // 2, body_w, bh, DISH, 2)
    filled_circle(cx + body_w // 4, cy, bh // 4, RED)


def draw_blast(cx, cy):
    for dx, dy in ((-64, -30), (64, -30), (-78, 6), (78, 6), (-40, -58),
                   (40, -58), (0, -72), (-52, 34), (52, 34)):
        line(cx, cy, cx + dx, cy + dy, ORANGE, 6)
    filled_circle(cx, cy, 54, RED)
    filled_circle(cx, cy, 40, ORANGE)
    filled_circle(cx, cy, 26, BLAST_YELLOW)
    filled_circle(cx, cy, 13, LIGHT)


def draw_hero(x, y, w, h):
    fill_rect(x, y, w, h, NIGHT)
    for i in range(70):
        sx = x + (i * 173 + i * i * 7) % w
        sy = y + (i * 97 + i * 31) % (h - 130)
        fill_rect(sx, sy, 3, 3, (150, 160, 180))
    filled_circle(x + 86, y + 40, 24, GOLD)
    filled_circle(x + 96, y + 32, 20, NIGHT)
    # skyline silhouettes along the ground line
    gy = y + h - 50
    for bx, bw, bh in ((30, 70, 60), (120, 54, 88), (196, 80, 44),
                       (520, 64, 70), (604, 48, 52), (880, 72, 64)):
        fill_rect(x + bx, gy - bh, bw, bh, SILHOUETTE)
        for wy in range(gy - bh + 10, gy - 12, 18):
            fill_rect(x + bx + 12, wy, 7, 9, GOLD)
            fill_rect(x + bx + bw - 20, wy, 7, 9, GOLD)
    # searchlight beams sweeping up to the drones
    line(x + 96, gy, x + 300, y + 120, BEAM, 5)
    line(x + 560, gy, x + 380, y + 130, BEAM, 5)
    # radar tower, centre-right
    fill_rect(x + 616, gy - 44, 92, 44, DRONE_BODY)
    line(x + 662, gy - 44, x + 662, gy - 104, DISH, 6)
    filled_circle(x + 662, gy - 116, 22, DISH)
    filled_circle(x + 666, gy - 120, 12, (90, 100, 115))
    # the blast, on the ground at the right
    draw_blast(x + 826, gy - 40)
    fill_rect(x, gy, w, 50, GROUND)
    draw_blast(x + 826, gy - 40)
    # drones: one large, one small behind it
    draw_drone(x + 730, y + 58, 96, 14, 62, 30)
    draw_drone(x + 306, y + 116, 220, 30, 150, 70)


# ---------------------------------------------------------------- panels
def story_panel(x, y, w, h, kicker, accent, head1, head2, cap1, cap2=None):
    fill_rect(x, y, w, h, LIGHT)
    rect_border(x, y, w, h, INK, 2)
    fill_rect(x, y, w, 36, accent)
    draw_text(x + 14, y + 8, kicker, 3, LIGHT)
    draw_text(x + 16, y + 52, head1, 4, INK)
    draw_text(x + 16, y + 88, head2, 4, INK)
    draw_text(x + 16, y + 128, cap1, 3, CAPTION)
    if cap2:
        draw_text(x + 16, y + 152, cap2, 3, CAPTION)


def ticker(x, y, w, accent, line1, line2):
    fill_rect(x, y, w, 72, LIGHT)
    rect_border(x, y, w, 72, INK, 2)
    fill_rect(x, y, 14, 72, accent)
    draw_text(x + 28, y + 8, line1, 3, INK)
    draw_text(x + 28, y + 40, line2, 3, INK)


# ---------------------------------------------------------------- page
def build():
    fill_rect(0, 0, W, H, PAPER)
    # masthead
    fill_rect(0, 0, W, 86, NAVY)
    draw_centered(0, 24, W, "THE WORLD TODAY", 5, LIGHT)
    fill_rect(0, 86, W, 6, GOLD)
    # date banner: the day, unmissable
    fill_rect(0, 92, W, 66, RED)
    draw_centered(0, 108, W, "FRIDAY 27 NOVEMBER 2026", 5, LIGHT)
    # hero scene: drones over Kuwait at night
    draw_hero(24, 174, 976, 300)
    rect_border(24, 174, 976, 300, INK, 3)
    # hero headline
    draw_text(24, 492, "LEAD STORY - KUWAIT", 3, RED)
    draw_text(24, 524, "DRONES HIT KUWAIT", 7, INK)
    draw_text(24, 586, "TWO ITALIANS KILLED", 5, RED)
    draw_text(24, 632, "ITALY + KUWAIT BLAME IRAN - TEHRAN DENIES ANY ROLE",
              3, CAPTION)
    fill_rect(24, 664, 976, 4, INK)
    # two mid stories
    story_panel(24, 682, 476, 180, "GAZA", NAVY,
                "10 KILLED IN", "ISRAELI STRIKE", "HAMAS WEIGHS ITS REPLY",
                "CEASEFIRE FEARS GROW")
    story_panel(524, 682, 476, 180, "UNITED STATES", TEAL,
                "STORM CUTS POWER", "TO 500,000 HOMES",
                "MACY'S PARADE MOVED TO", "SATURDAY - A FIRST")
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
