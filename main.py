#!/usr/bin/env python3
"""27 November 2026: The World in One Page.

A one-page morning-edition broadsheet drawn with nothing but the
Python standard library.  The page is painted pixel by pixel into an
RGB buffer -- a small 5x7 typeface described as rows of text, flat
colour scenes for the two biggest stories, a strip of the day's key
numbers and a ticker of shorter items -- and the buffer is then
packed into a PNG by hand (zlib + struct).  The program reads no
clock, no dice and no network, so every run writes identical bytes
to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
"""

import os
import struct
import zlib

PAGE_W = 1024
PAGE_H = 1024

# ------------------------------------------------------------- palette
# A daylight edition: warm paper, dark ink, one red, one navy.
PAPER = (243, 237, 221)    # page background
CARD = (252, 249, 239)     # panel background
INK = (29, 27, 23)         # headline ink
BODY = (92, 86, 74)        # body text grey-brown
HAIR = (172, 161, 138)     # hairline rules
RED = (176, 33, 28)        # accent red
NAVY = (31, 59, 112)       # accent navy
GOLD = (172, 124, 34)      # numbers gold
SKY = (169, 201, 227)      # pale sky
SEA = (58, 108, 152)       # strait water
DEEP = (40, 82, 122)       # darker water
SAND = (219, 196, 141)     # headland sand
ROCK = (168, 148, 106)     # headland shade
HULL = (44, 46, 52)        # tanker hull
FLAME = (233, 116, 34)     # fire orange
EMBER = (247, 178, 44)     # fire yellow
SMOKE = (128, 124, 116)    # smoke grey
RAIN = (110, 138, 168)     # rain streaks
GREY = (84, 96, 112)       # storm sky

canvas = bytearray(PAGE_W * PAGE_H * 3)


def px(x, y, colour):
    if 0 <= x < PAGE_W and 0 <= y < PAGE_H:
        i = (y * PAGE_W + x) * 3
        canvas[i:i + 3] = bytes(colour)


def box(x, y, w, h, colour):
    x_lo, x_hi = max(0, x), min(PAGE_W, x + w)
    y_lo, y_hi = max(0, y), min(PAGE_H, y + h)
    if x_lo >= x_hi or y_lo >= y_hi:
        return
    run = bytes(colour) * (x_hi - x_lo)
    for yy in range(y_lo, y_hi):
        i = (yy * PAGE_W + x_lo) * 3
        canvas[i:i + len(run)] = run


def outline(x, y, w, h, colour, t=2):
    box(x, y, w, t, colour)
    box(x, y + h - t, w, t, colour)
    box(x, y, t, h, colour)
    box(x + w - t, y, t, h, colour)


def seg(x0, y0, x1, y1, colour, t=1):
    """Bresenham line with a square brush of thickness t."""
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        box(x0, y0, t, t, colour)
        if x0 == x1 and y0 == y1:
            return
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def disc(cx, cy, r, colour, clip=None):
    """Filled circle, optionally clipped to a (x0, y0, x1, y1) box."""
    x_lo, x_hi = cx - r, cx + r
    y_lo, y_hi = cy - r, cy + r
    if clip is not None:
        x_lo = max(x_lo, clip[0])
        y_lo = max(y_lo, clip[1])
        x_hi = min(x_hi, clip[2] - 1)
        y_hi = min(y_hi, clip[3] - 1)
    for yy in range(y_lo, y_hi + 1):
        for xx in range(x_lo, x_hi + 1):
            if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                px(xx, yy, colour)


def tri(ax, ay, bx, by, cx, cy, colour):
    """Filled triangle via edge functions over its bounding box."""
    def side(px_, py_, qx, qy, rx, ry):
        return (rx - px_) * (qy - py_) - (ry - py_) * (qx - px_)

    for yy in range(min(ay, by, cy), max(ay, by, cy) + 1):
        for xx in range(min(ax, bx, cx), max(ax, bx, cx) + 1):
            d0 = side(ax, ay, bx, by, xx, yy)
            d1 = side(bx, by, cx, cy, xx, yy)
            d2 = side(cx, cy, ax, ay, xx, yy)
            if (d0 >= 0 and d1 >= 0 and d2 >= 0) or \
               (d0 <= 0 and d1 <= 0 and d2 <= 0):
                px(xx, yy, colour)


# ------------------------------------------------------------ typeface
# Each glyph is seven strings of five marks; '#' is ink, '.' is blank.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#...#", ".###."),
    "D": ("####.", "#..##", "#...#", "#...#", "#...#", "#..##", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": (".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".##..", ".#...", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "'": (".##..", ".##..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "%": ("##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#..##"),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "*": (".....", "#.#.#", ".###.", "#.#.#", ".....", ".....", "....."),
    "•": (".....", ".....", ".##..", ".##..", ".....", ".....", "....."),
}


def measure(s, scale):
    return len(s) * 6 * scale - scale if s else 0


def stamp(x, y, s, scale, colour):
    """Draw one line of text; returns the x just past its end."""
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "#":
                    box(cx + col * scale, y + row * scale, scale, scale, colour)
        cx += 6 * scale
    return cx


def wrap(s, scale, max_w):
    lines = []
    current = ""
    for word in s.split():
        trial = word if not current else current + " " + word
        if measure(trial, scale) <= max_w:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def para(x, y, s, scale, colour, max_w, leading=None):
    step = leading if leading is not None else 9 * scale
    for ln in wrap(s, scale, max_w):
        stamp(x, y, ln, scale, colour)
        y += step
    return y


def centred(y, s, scale, colour):
    stamp((PAGE_W - measure(s, scale)) // 2, y, s, scale, colour)


# --------------------------------------------------------------- scenes
def strait_scene(x, y, w, h):
    """The lead picture: two headlands, a mined channel, burning ships."""
    clip = (x, y, x + w, y + h)
    box(x, y, w, h, SKY)
    disc(x + w - 64, y + 34, 20, EMBER, clip)          # low sun
    # headlands left and right, the strait between them
    tri(x, y + 52, x, y + h, x + 168, y + h, SAND)
    tri(x, y + 52, x + 168, y + h, x + 190, y + 52, ROCK)
    tri(x + w, y + 44, x + w, y + h, x + w - 178, y + h, SAND)
    tri(x + w, y + 44, x + w - 178, y + h, x + w - 200, y + 44, ROCK)
    # the water
    box(x, y + h - 62, w, 62, SEA)
    box(x, y + h - 62, w, 5, DEEP)
    for i in range(14):
        wx = x + 22 + (i * 61) % (w - 70)
        wy = y + h - 52 + (i * 13) % 40
        box(wx, wy, 30, 3, (122, 168, 205))
    # naval mines bobbing in the channel
    for mx, my in ((x + 218, y + h - 44), (x + 268, y + h - 26),
                   (x + w - 252, y + h - 38)):
        disc(mx, my, 8, HULL, clip)
        for dx, dy in ((-11, 0), (11, 0), (0, -11), (-8, -8), (8, -8)):
            seg(mx, my, mx + dx, my + dy, HULL, 2)
    # two tankers, both alight
    for tx, ty, tw in ((x + 70, y + h - 96, 192), (x + w - 308, y + h - 88, 184)):
        box(tx, ty + 18, tw, 20, HULL)                  # hull
        box(tx, ty + 12, tw, 7, RED)                    # red strake
        box(tx + tw - 40, ty - 8, 26, 22, CARD)         # stern castle
        box(tx + 22, ty + 4, 12, 10, CARD)              # deck block
        for k in range(4):                              # portholes
            disc(tx + 34 + k * 44, ty + 28, 4, EMBER, clip)
        # flames and smoke above the deck
        for fx in (tx + 52, tx + 96, tx + 140):
            tri(fx - 15, ty + 6, fx + 15, ty + 6, fx, ty - 34, FLAME)
            tri(fx - 8, ty + 6, fx + 8, ty + 6, fx, ty - 18, EMBER)
        for sx, sy, r in ((tx + 70, ty - 52, 17), (tx + 108, ty - 64, 22),
                          (tx + 150, ty - 50, 15)):
            disc(sx, sy, r, SMOKE, clip)


def storm_scene(x, y, w, h):
    """Right-rail picture: rain, lightning, a grounded parade balloon."""
    clip = (x, y, x + w, y + h)
    box(x, y, w, h, GREY)
    for i in range(34):
        sx = x + (i * 29) % w
        sy = y + (i * 17) % (h - 26)
        seg(sx, sy, sx - 4, sy + 13, RAIN, 2)
    # lightning in the top corner
    bx, by = x + w - 40, y + 6
    tri(bx, by, bx + 17, by, bx + 5, by + 22, EMBER)
    tri(bx - 3, by + 19, bx + 13, by + 19, bx - 6, by + 44, EMBER)
    # the balloon, slumped and sagging on the street
    disc(x + 66, y + h - 36, 30, RED, clip)
    disc(x + 108, y + h - 28, 22, (198, 74, 52), clip)
    disc(x + 44, y + h - 22, 15, (198, 74, 52), clip)
    box(x + 58, y + h - 14, 18, 6, GOLD)                # its gondola, tipped over
    box(x + 16, y + h - 9, 190, 5, (196, 200, 204))
    seg(x + 62, y + h - 58, x + 48, y + h - 78, (196, 200, 204), 2)
    seg(x + 96, y + h - 46, x + 112, y + h - 66, (196, 200, 204), 2)


# ----------------------------------------------------------------- page
def masthead():
    box(0, 0, PAGE_W, 116, CARD)
    box(0, 0, PAGE_W, 6, RED)
    centred(18, "THE WORLD IN ONE PAGE", 7, INK)
    centred(80, "FRIDAY 27 NOVEMBER 2026  •  MORNING EDITION  •  NO. 27", 2, RED)
    box(0, 112, PAGE_W, 4, INK)


def kicker(x, y, s, colour=RED):
    box(x, y + 1, 24, 11, colour)
    stamp(x + 34, y, s, 2, colour)


def story_card(x, y, w, h, kick, head, body, head_scale=3):
    box(x, y, w, h, CARD)
    outline(x, y, w, h, HAIR, 2)
    kicker(x + 16, y + 14, kick)
    yy = para(x + 16, y + 42, head, head_scale, INK, w - 32)
    box(x + 16, yy + 3, w - 32, 2, HAIR)
    para(x + 16, yy + 14, body, 2, BODY, w - 32)


def build_page():
    box(0, 0, PAGE_W, PAGE_H, PAPER)
    masthead()

    # ---- lead story, left two-thirds
    lx, ly, lw = 28, 136, 624
    box(lx, ly, lw, 432, CARD)
    outline(lx, ly, lw, 432, HAIR, 2)
    kicker(lx + 18, ly + 16, "LEAD  •  STRAIT OF HORMUZ")
    para(lx + 18, ly + 48, "TANKERS BURN ON MINES IN HORMUZ AS GULF WAR WIDENS",
         4, INK, lw - 36)
    strait_scene(lx + 18, ly + 168, lw - 36, 158)
    para(lx + 18, ly + 342,
         "Iran's Guards said two oil tankers exploded and caught fire "
         "after striking naval mines near Khasab and east of the strait. "
         "Kuwait summoned Iran's envoy over the drone that killed two "
         "Italian technicians.",
         2, BODY, lw - 36)

    # ---- right rail: storm card with picture, then Spain
    rx, rw = 672, 324
    box(rx, ly, rw, 200, CARD)
    outline(rx, ly, rw, 200, HAIR, 2)
    storm_scene(rx + 14, ly + 12, rw - 28, 74)
    kicker(rx + 16, ly + 98, "UNITED STATES  •  STORM")
    para(rx + 16, ly + 124, "STORM SPOILS THANKSGIVING", 3, INK, rw - 32)
    para(rx + 16, ly + 182, "Parade moved to Saturday", 2, BODY, rw - 32)

    story_card(rx, ly + 216, rw, 216, "SPAIN  •  ELECTION",
               "SPAIN VOTES SUNDAY AMID HOUSING ANGER",
               "The snap vote follows a migrant boat tragedy off the "
               "Canary Islands that killed at least 10.")

    # ---- middle row: three text cards
    my, mh, mw = 584, 216, 317
    story_card(28, my, mw, mh, "RUSSIA  •  WAR",
               "RUSSIA SETS RECORD DEFENCE BUDGET",
               "Spending may top $1.3 trillion, a Soviet-era high, as "
               "strikes on Ukraine killed five.")
    story_card(353, my, mw, mh, "COLOMBIA  •  SIEGE OVER",
               "ALL HOSTAGES FREED IN COLOMBIA SIEGE",
               "Every hostage was freed after gunmen held a supermarket "
               "for 16 hours.")
    story_card(679, my, mw, mh, "TECH  •  COURTS",
               "OPENAI SUES APPLE OVER TRADE SECRETS",
               "OpenAI accused Apple of stealing trade secrets and "
               "blocking its access to suppliers.")

    # ---- numbers strip
    ny = 816
    box(28, ny, PAGE_W - 56, 80, INK)
    outline(28, ny, PAGE_W - 56, 80, GOLD, 2)
    stats = [("$1.3 TN", "RUSSIA DEFENCE BUDGET", 4),
             ("724,000", "US HOMES WITHOUT POWER", 3),
             ("104", "ATTACKS IN YEMEN IN 24 HOURS", 4),
             ("16", "COUNTRIES FACE WORSE HUNGER - UN", 4)]
    cell = (PAGE_W - 56) // 4
    for i, (num, lab, ns) in enumerate(stats):
        sx = 28 + i * cell + 18
        stamp(sx, ny + 13, num, ns, GOLD)
        para(sx, ny + 50, lab, 1, (238, 232, 216), cell - 32)

    # ---- ticker
    ty = 912
    box(0, ty, PAGE_W, PAGE_H - ty, CARD)
    box(0, ty, PAGE_W, 4, RED)
    stamp(28, ty + 12, "ALSO TODAY", 2, RED)
    stamp(28, ty + 38, "NORTH KOREA: KIM CALLS FOR EXPANSION OF NUCLEAR PROGRAMME", 2, BODY)
    stamp(28, ty + 64, "UKRAINE AND RUSSIA EXCHANGE REMAINS OF FALLEN SOLDIERS", 2, BODY)
    stamp(28, ty + 90, "PUERTO RICO: THOUSANDS MARCH OVER SOARING POWER BILLS", 2, BODY)


def png_bytes():
    rows = bytearray()
    stride = PAGE_W * 3
    for yy in range(PAGE_H):
        rows.append(0)
        rows += canvas[yy * stride:(yy + 1) * stride]

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    header = struct.pack(">IIBBBBB", PAGE_W, PAGE_H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(bytes(rows), 9))
            + chunk(b"IEND", b""))


def main():
    build_page()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(png_bytes())
    print("wrote", path)


if __name__ == "__main__":
    main()
