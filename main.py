#!/usr/bin/env python3
"""news-image-20261127: one image summing up world news for Friday 27 Nov 2026.

Pure Python 3.13 standard library only. No network, no randomness, no clock:
the same bytes are written on every run. Draws a 1024x1024 newspaper front
page with a pure-stdlib PNG encoder (zlib + struct + binascii) and a 5x7
bitmap font, then writes it to $MAKEFUN_OUTPUT_DIR/entry.png (default
/output/entry.png).

Stories (as reported on 27 November 2026):
  1. Drone strike in Kuwait kills two Italian technicians; Iran denies role.
  2. Israel kills 10 in Gaza; Hamas weighs its response.
  3. Thanksgiving storm leaves 500,000+ without power; the 100th Macy's
     parade in New York moves to Saturday, a first.
  4. World Chess Championship, Game 3: Gukesh and Sindarov draw again.
  5. UK net migration falls to its lowest since 1997 (excl. pandemic).
  6. Diesel tanker capsizes near Ibiza; one crew member killed.
  7. Gerard Depardieu to stand trial; Black Friday sales begin.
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
GREY = (90, 90, 86)
LIGHT = (255, 255, 255)
SKY = (168, 205, 225)
SEA = (46, 110, 150)
DARK = (38, 38, 44)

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


def wrap(text, max_chars):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(x, y, text, scale, color, max_chars, lh):
    cy = y
    for ln in wrap(text, max_chars):
        draw_text(x, cy, ln, scale, color)
        cy += lh
    return cy


def panel(x, y, w, h, kicker, accent):
    fill_rect(x, y, w, h, LIGHT)
    rect_border(x, y, w, h, INK, 2)
    fill_rect(x, y, w, 34, accent)
    draw_text(x + 12, y + 8, kicker, 2, LIGHT)


def headline(x, y, text, scale, color, max_chars, lh):
    return draw_wrapped(x, y, text, scale, color, max_chars, lh)


# ---------------------------------------------------------------- pictures
def draw_drone(x, y, w, h):
    fill_rect(x, y, w, h, SKY)
    filled_circle(x + 40, y + 26, 14, GOLD)
    fill_rect(x, y + h - 26, w, 26, (120, 150, 110))
    cx, cy = x + w // 2, y + h // 2 - 6
    fill_rect(cx - 58, cy - 12, 116, 26, DARK)
    filled_circle(cx - 58, cy - 22, 10, INK)
    filled_circle(cx + 58, cy - 22, 10, INK)
    filled_circle(cx - 58, cy + 22, 10, INK)
    filled_circle(cx + 58, cy + 22, 10, INK)
    line(cx - 58, cy - 22, cx - 58, cy - 12, INK, 3)
    line(cx + 58, cy - 22, cx + 58, cy - 12, INK, 3)
    line(cx - 58, cy + 12, cx - 58, cy + 22, INK, 3)
    line(cx + 58, cy + 12, cx + 58, cy + 22, INK, 3)
    line(cx - 78, cy - 24, cx - 38, cy - 24, INK, 3)
    line(cx + 38, cy - 24, cx + 78, cy - 24, INK, 3)
    line(cx - 78, cy + 24, cx - 38, cy + 24, INK, 3)
    line(cx + 38, cy + 24, cx + 78, cy + 24, INK, 3)
    filled_circle(cx, cy, 8, RED)


def draw_storm(x, y, w, h):
    fill_rect(x, y, w, h, NAVY)
    filled_circle(x + 26, y + 34, 17, (210, 220, 235))
    filled_circle(x + 46, y + 28, 20, (210, 220, 235))
    filled_circle(x + 64, y + 36, 16, (210, 220, 235))
    fill_rect(x + 12, y + 42, 66, 14, (210, 220, 235))
    for rx in (22, 38, 54, 70):
        line(rx + x, y + 66, rx + x - 6, y + 86, (140, 190, 240), 3)
    line(x + 58, y + 62, x + 46, y + 88, GOLD, 4)
    line(x + 46, y + 88, x + 58, y + 88, GOLD, 4)
    line(x + 58, y + 88, x + 44, y + 114, GOLD, 4)


def draw_chess(x, y, w, h):
    fill_rect(x, y, w, h, (232, 214, 170))
    s = 11
    for r in range(8):
        for c in range(8):
            if (r + c) % 2 == 0:
                fill_rect(x + c * s, y + r * s, s, s, (120, 84, 52))
    kx, ky = x + 3 * s + 2, y + 1 * s + 1
    fill_rect(kx, ky, 7, 9, INK)
    fill_rect(kx - 2, ky + 9, 11, 3, INK)
    qx, qy = x + 5 * s + 2, y + 5 * s + 1
    filled_circle(qx + 3, qy + 4, 5, LIGHT)
    rect_border(qx - 1, qy - 1, 10, 12, INK, 2)


def draw_bars(x, y, w, h):
    fill_rect(x, y, w, h, LIGHT)
    heights = (52, 44, 34, 24, 14)
    bw = max(8, (w - 12) // 5 - 4)
    for i, bh in enumerate(heights):
        bx = x + 6 + i * ((w - 12) // 5)
        fill_rect(bx, y + h - 14 - bh, bw, bh, TEAL if i < 4 else RED)
    line(x + 4, y + h - 14, x + w - 4, y + h - 14, INK, 2)


def draw_tanker(x, y, w, h):
    fill_rect(x, y, w, h, SKY)
    fill_rect(x, y + h - 34, w, 34, SEA)
    for wx in range(0, w, 22):
        line(x + wx, y + h - 26, x + wx + 12, y + h - 18, LIGHT, 2)
    hw = w - 16
    fill_rect(x + 8, y + h - 78, hw, 34, DARK)
    fill_rect(x + 8 + hw - 34, y + h - 100, 28, 24, DARK)
    fill_rect(x + 8, y + h - 44, hw, 8, RED)


# ---------------------------------------------------------------- page
def build():
    fill_rect(0, 0, W, H, PAPER)
    # masthead
    fill_rect(0, 0, W, 118, NAVY)
    draw_centered(0, 14, W, "THE WORLD TODAY", 6, LIGHT)
    draw_centered(0, 76, W, "FRIDAY 27 NOVEMBER 2026  -  ONE DAY, SIX STORIES",
                  2, GOLD)
    fill_rect(0, 118, W, 6, RED)

    # lead story: Kuwait
    panel(24, 140, 976, 268, "LEAD  -  MIDDLE EAST", RED)
    draw_drone(640, 190, 336, 196)
    y = headline(44, 196, "DRONES HIT KUWAIT:", 4, INK, 20, 36)
    y = headline(44, y + 2, "TWO ITALIANS KILLED", 4, INK, 20, 36)
    draw_wrapped(44, y + 14, "Two Italian technicians were killed in a drone "
                 "strike on an air-defence site. Kuwait and Italy blamed "
                 "Iran. Tehran denied any role.", 2, INK, 44, 22)

    # row 2: Gaza + storm
    panel(24, 424, 480, 252, "GAZA", NAVY)
    draw_text(44, 474, "10 KILLED AS HAMAS", 3, INK)
    draw_text(44, 506, "WEIGHS ITS REPLY", 3, INK)
    draw_wrapped(44, 552, "Israel killed 10 people in Gaza, Reuters "
                 "reported, as Hamas weighed its response and fears "
                 "for the ceasefire grew.", 2, INK, 34, 22)
    panel(520, 424, 480, 252, "UNITED STATES", TEAL)
    draw_storm(896, 474, 88, 150)
    draw_text(540, 474, "STORM CUTS POWER", 3, INK)
    draw_text(540, 506, "TO 500,000+", 3, INK)
    draw_wrapped(540, 552, "A Thanksgiving storm battered the US East "
                 "Coast. New York's 100th Macy's parade moves to "
                 "Saturday, a first.", 2, INK, 26, 22)

    # row 3: chess + UK + tanker
    panel(24, 692, 312, 196, "SPORT  -  CHESS", GOLD)
    draw_chess(236, 742, 88, 88)
    draw_text(44, 738, "GUKESH AND", 3, INK)
    draw_text(44, 770, "SINDAROV", 3, INK)
    draw_text(44, 802, "DRAW AGAIN", 3, INK)
    draw_wrapped(44, 830, "Game 3 ended in a marathon draw.", 2, INK, 15, 20)
    panel(352, 692, 312, 196, "BRITAIN", NAVY)
    draw_bars(606, 760, 56, 70)
    draw_text(372, 738, "UK MIGRATION", 3, INK)
    draw_text(372, 770, "FALLS TO 1997", 3, INK)
    draw_text(372, 802, "LOW", 3, INK)
    draw_wrapped(372, 830, "Lowest since 1997.", 2, INK, 15, 20)
    panel(680, 692, 320, 196, "MEDITERRANEAN", TEAL)
    draw_tanker(892, 790, 92, 60)
    draw_text(700, 738, "TANKER SINKS", 3, INK)
    draw_text(700, 770, "OFF IBIZA:", 3, INK)
    draw_text(700, 802, "ONE DEAD", 3, INK)
    draw_wrapped(700, 830, "Tanker capsized off Ibiza.", 2, INK, 15, 20)

    # bottom strip
    fill_rect(24, 904, 976, 58, INK)
    draw_text(44, 924, "ALSO TODAY: DEPARDIEU TO STAND TRIAL  -  BLACK "
              "FRIDAY SALES BEGIN", 2, LIGHT)
    fill_rect(24, 962, 976, 38, RED)
    draw_centered(24, 972, 976, "FRIDAY 27 NOVEMBER 2026", 3, LIGHT)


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
