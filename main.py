#!/usr/bin/env python3
"""29 November 2026 world news in one image.

Generates entry.png: a news-poster infographic summarising the top world
news stories of 29 November 2026 (UTC), researched from real reporting on
that morning. Pure Python standard library only: no third-party packages,
no network access, no timestamps, no randomness -- two runs are
byte-identical.

Run:  python3 main.py        (writes $MAKEFUN_OUTPUT_DIR/entry.png,
                              defaulting to ./output/entry.png)
"""

import os
import struct
import zlib

WIDTH = 1600
HEIGHT = 1800

NAVY = (11, 31, 58)
GOLD = (201, 162, 39)
WHITE = (255, 255, 255)
INK = (22, 22, 22)
MUTED = (96, 96, 96)
LIGHT = (238, 240, 243)
RED = (178, 34, 34)
BLUE = (30, 90, 168)
ORANGE = (198, 106, 18)
PURPLE = (110, 60, 160)
GREEN = (28, 128, 62)
TEAL = (0, 122, 122)
DARKGOLD = (158, 118, 16)

# 5x7 bitmap font. Each glyph is 7 rows of 5 characters ('#' = on).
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
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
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
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    ">": ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
}

# Stories researched on the morning of 29 Nov 2026 (UTC). Every headline and
# figure comes from a named source; the full source list is in README.md.
STORIES = [
    {
        "tag": "ASIA  |  TAIWAN",
        "color": TEAL,
        "headline": "TAIWAN VOTES: KMT WINS 11 OF 22 RACES",
        "body": "The opposition KMT took 11 of 22 mayor and county posts, the DPP 10 and an "
                "independent 1. Voters also passed the nuclear referendum, 7.43m yes to 4.56m "
                "no (62%), backing a return to nuclear power.",
    },
    {
        "tag": "EUROPE  |  SPAIN",
        "color": BLUE,
        "headline": "SPAIN VOTES TODAY IN SNAP ELECTION",
        "body": "Polls are open 09:00-20:00 CET for all 350 Congress seats, 176 for a majority. "
                "Final polls put the conservative PP first, with PP and Vox together projected "
                "at around 190-200 seats.",
    },
    {
        "tag": "ASIA  |  AFGHANISTAN",
        "color": RED,
        "headline": "SCHOOL BLAST IN KUNAR KILLS AT LEAST 10",
        "body": "An explosion at a mining-explosives depot beside a school in Asadabad killed at "
                "least 10 people and wounded more than 100, most of them children, officials "
                "said on Saturday.",
    },
    {
        "tag": "AMERICAS  |  USA",
        "color": ORANGE,
        "headline": "5.0 QUAKE RATTLES SOUTHERN CALIFORNIA",
        "body": "A magnitude 5.0 earthquake struck off the California coast and was felt across "
                "the Los Angeles area, the USGS reported on 29 November.",
    },
    {
        "tag": "MIDDLE EAST  |  ISRAEL",
        "color": PURPLE,
        "headline": "NETANYAHU OFFERS RIVAL EISENKOT TOP JOB",
        "body": "In unity-government talks, PM Netanyahu is reported willing to let ex-military "
                "chief Gadi Eisenkot serve first as prime minister in a rotation deal, but the "
                "talks have stalled over the rotation.",
    },
    {
        "tag": "TECH  |  USA",
        "color": GREEN,
        "headline": "HACKERS BREACH US AIR FORCE CLOUD",
        "body": "Hackers breached Cloud One, the US Air Force's flagship cloud platform, Reuters "
                "reported on Friday, citing three people familiar with the matter. "
                "(Reported 27-28 Nov.)",
    },
    {
        "tag": "SPORT  |  DAVIS CUP",
        "color": DARKGOLD,
        "headline": "SPAIN INTO DAVIS CUP FINAL",
        "body": "Spain beat Great Britain 2-0 in Bologna on Saturday - Jodar beat Norrie and "
                "Alcaraz beat Fery - to reach the Davis Cup final.",
    },
]

FOOTER_LINES = [
    "Coverage: world news as reported on 29 Nov 2026 (UTC), researched about 00:00-01:00 UTC.",
    "Late-28-Nov items are marked. Sources: Taiwan CEC; Reuters; BBC; The New York Times;",
    "The Hindu; India Today; USGS. Full source list in the repo README.md.",
]


def text_width(text, scale):
    return len(text) * 6 * scale


def draw_text(canvas, x, y, text, scale, color):
    """Draw ASCII text with the embedded 5x7 font. Unknown chars -> '?'.

    The font only carries capitals, so text is upper-cased first: the whole
    poster is set in capitals, which keeps body copy legible at small sizes.
    """
    text = text.upper()
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT["?"])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    fill_rect(canvas, cx + col * scale, y + row * scale,
                              scale, scale, color)
        cx += 6 * scale
    return cx


def draw_text_centered(canvas, y, text, scale, color):
    x = (WIDTH - text_width(text, scale)) // 2
    draw_text(canvas, x, y, text, scale, color)


def fill_rect(canvas, x, y, w, h, color):
    if w <= 0 or h <= 0:
        return
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(WIDTH, x + w)
    y1 = min(HEIGHT, y + h)
    if x0 >= x1 or y0 >= y1:
        return
    r, g, b = color
    for yy in range(y0, y1):
        base = (yy * WIDTH + x0) * 3
        for xx in range(x0, x1):
            off = base + (xx - x0) * 3
            canvas[off] = r
            canvas[off + 1] = g
            canvas[off + 2] = b


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns a list of lines that fit max_width px."""
    words = text.split(" ")
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if text_width(trial, scale) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def png_bytes(canvas):
    """Encode an RGB canvas as a deterministic PNG (fixed zlib level)."""
    raw = bytearray()
    stride = WIDTH * 3
    for y in range(HEIGHT):
        raw.append(0)  # filter: none
        raw.extend(canvas[y * stride:(y + 1) * stride])
    compressed = zlib.compress(bytes(raw), 6)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", compressed)
    png += chunk(b"IEND", b"")
    return png


def render():
    canvas = bytearray(b"\xff" * (WIDTH * HEIGHT * 3))

    # ---- Header band -------------------------------------------------
    fill_rect(canvas, 0, 0, WIDTH, 340, NAVY)
    draw_text_centered(canvas, 56, "A ONE-PAGE POSTER OF THE DAY'S WORLD NEWS", 2, GOLD)
    draw_text_centered(canvas, 100, "29 NOVEMBER 2026", 9, WHITE)
    draw_text_centered(canvas, 196, "THE WORLD IN ONE IMAGE", 5, GOLD)
    fill_rect(canvas, 550, 272, 500, 6, GOLD)
    draw_text_centered(canvas, 296, "SUNDAY  -  7 STORIES  -  ASIA  |  EUROPE  |  MIDDLE EAST  |  AMERICAS",
                       2, WHITE)

    # ---- Story blocks ------------------------------------------------
    margin = 70
    content_w = WIDTH - 2 * margin
    text_x = margin + 72
    text_w = WIDTH - margin - text_x
    y = 380
    for index, story in enumerate(STORIES):
        number = str(index + 1)
        # Number badge: coloured square with the story number.
        fill_rect(canvas, margin, y, 56, 56, story["color"])
        draw_text(canvas, margin + 20, y + 17, number, 3, WHITE)
        # Tag line.
        draw_text(canvas, text_x, y + 4, story["tag"], 3, story["color"])
        # Headline, wrapped to at most two lines.
        head_lines = wrap_text(story["headline"], text_w, 4)
        hy = y + 36
        for line in head_lines:
            draw_text(canvas, text_x, hy, line, 4, INK)
            hy += 34
        # Body text.
        body_lines = wrap_text(story["body"], text_w, 3)
        by = hy + 10
        for line in body_lines:
            draw_text(canvas, text_x, by, line, 3, MUTED)
            by += 26
        y = by + 30
        if index < len(STORIES) - 1:
            fill_rect(canvas, margin, y - 16, content_w, 2, LIGHT)

    # ---- Footer ------------------------------------------------------
    footer_y = HEIGHT - 150
    fill_rect(canvas, margin, footer_y - 14, content_w, 2, GOLD)
    fy = footer_y
    for line in FOOTER_LINES:
        draw_text(canvas, margin, fy, line, 2, MUTED)
        fy += 22
    return canvas


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(render())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(data), WIDTH, HEIGHT))


if __name__ == "__main__":
    main()
