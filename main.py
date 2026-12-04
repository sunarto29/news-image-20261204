#!/usr/bin/env python3
"""THE WORLD - Friday 4 December 2026.

A make.fun bounty entry: "Sum up 4 December's world news in one image".

Second edition (4 Dec, after the user said it looked too much like the
3 December entry): inverted masthead bar, "Also today" strip moved to the
top, lead story with a vertical stat rail, three-column middle, and a
pull-number band for the US pledge — a visibly different layout, same five
stories. The lowercase "g" glyph was also redrawn (clean bowl + single
pixel descender foot) so it no longer reads as "9".

The program draws a newspaper front page with five stories that were
verified against live news coverage of Friday 4 December 2026, and writes
it as a 1024x1024 PNG. Standard library only, no network, no clock, no
randomness: every run writes exactly the same bytes.

Stories (all dated Friday 4 December 2026 in their sources):
  1. Kyiv declares 4 December a day of mourning after three days of
     Russian strikes killed at least 33 people across Ukraine; a shopping
     mall, the National Opera and the German embassy were hit.
  2. US Secretary of State Marco Rubio told NATO allies that Vladimir
     Putin is not genuinely interested in ending the war (Wall Street
     Journal, published 4 December); envoys Witkoff and Kushner meet
     Ukrainian officials in Miami the same day.
  3. Philippine Vice President Sara Duterte testified under oath on day 49
     of her impeachment trial, over about P817 million in alleged
     unexplained wealth (ABS-CBN live, 4 December).
  4. Malacanang called the "tax evader" tag against President Marcos Jr
     libellous as a P203-billion family estate-tax deadline lapsed
     (Philippine Star, 4 December).
  5. The United States pledged $126 million for Philippine infrastructure
     and economic projects (BusinessWorld, 4 December).

Run:  python3 main.py            # writes /output/entry.png
      OUTPUT_PATH=./news.png python3 main.py
"""

import hashlib
import os
import struct
import zlib
from binascii import crc32

WIDTH = 1024
HEIGHT = 1024

PAPER = (247, 242, 231)   # warm newsprint cream
INK = (20, 20, 20)        # near-black
NAVY = (26, 47, 90)       # masthead blue
RED = (163, 18, 18)       # kicker red (kept, unused in second edition)
FOREST = (0, 102, 51)      # accent green (second edition kickers/numbers)
GREY = (96, 92, 84)       # secondary ink


# ---------------------------------------------------------------- font
# A hand-drawn 5x7 bitmap font. Each glyph is seven rows of five cells;
# "1" is ink, "0" is paper. Uppercase, lowercase, digits and punctuation.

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
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "00000", "01110", "10001", "10001", "01110", "10000"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "11110", "10000", "10000"),
    "q": ("00000", "00000", "01111", "10001", "01111", "00001", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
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
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "\u2014": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "\u2022": ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),
}

BLANK = ("00000", "00000", "00000", "00000", "00000", "00000", "00000")


# ---------------------------------------------------------------- canvas

class Canvas:
    """A plain RGB pixel buffer with rectangle and bitmap-text drawing."""

    def __init__(self, width, height, background):
        self.width = width
        self.height = height
        self.pixels = bytearray(background * (width * height))

    def _offset(self, x, y):
        return (y * self.width + x) * 3

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        r, g, b = color
        for yy in range(y0, y1):
            base = (yy * self.width + x0) * 3
            for xx in range(x0, x1):
                off = base + (xx - x0) * 3
                self.pixels[off] = r
                self.pixels[off + 1] = g
                self.pixels[off + 2] = b

    def hline(self, x, y, w, thickness, color):
        self.rect(x, y, w, thickness, color)

    def vline(self, x, y, h, thickness, color):
        self.rect(x, y, thickness, h, color)

    def frame(self, x, y, w, h, thickness, color):
        self.hline(x, y, w, thickness, color)
        self.hline(x, y + h - thickness, w, thickness, color)
        self.vline(x, y, h, thickness, color)
        self.vline(x + w - thickness, y, h, thickness, color)


def text_width(text, scale):
    """Pixel width of text drawn at the given scale."""
    return len(text) * 6 * scale - scale if text else 0


def draw_text(canvas, x, y, text, scale, color):
    """Draw text with its top-left corner at (x, y)."""
    cx = x
    for ch in text:
        glyph = FONT.get(ch, BLANK)
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    canvas.rect(cx + col * scale, y + row * scale,
                                scale, scale, color)
        cx += 6 * scale
    return cx


def draw_centred(canvas, centre_x, y, text, scale, color):
    draw_text(canvas, centre_x - text_width(text, scale) // 2, y,
              text, scale, color)


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns a list of lines fitting max_width."""
    char_w = 6 * scale
    max_chars = max(1, (max_width + scale) // char_w)
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split(" ")
        line = ""
        for word in words:
            trial = word if not line else line + " " + word
            if len(trial) <= max_chars:
                line = trial
            else:
                if line:
                    lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


def draw_block(canvas, x, y, width, text, scale, color, line_gap=3):
    """Draw wrapped body text; returns the y just below the last line."""
    line_height = 7 * scale + line_gap
    for i, line in enumerate(wrap_text(text, width, scale)):
        draw_text(canvas, x, y + i * line_height, line, scale, color)
    return y + len(wrap_text(text, width, scale)) * line_height


# ---------------------------------------------------------------- PNG

def _chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data +
            struct.pack(">I", crc32(kind + data) & 0xFFFFFFFF))


def encode_png(width, height, rgb):
    """Encode raw RGB bytes as a deterministic PNG (filter 0, level 9)."""
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) +
            _chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            _chunk(b"IEND", b""))


# ---------------------------------------------------------------- page

MARGIN = 36
CONTENT_W = WIDTH - 2 * MARGIN  # 952


def build_page():
    """Compose the front page and return the PNG bytes.

    Second edition layout (deliberately unlike the 3 December entry):
    inverted navy masthead bar, "Also today" strip moved to the top,
    lead story with a vertical stat rail on the right, three-column
    middle, and a pull-number band for the US pledge at the bottom.
    """
    cv = Canvas(WIDTH, HEIGHT, PAPER)

    # Single outer border (3 December used a double border).
    cv.frame(12, 12, WIDTH - 24, HEIGHT - 24, 3, INK)

    # ---- Masthead: inverted navy banner bar ---------------------------
    cv.rect(20, 20, WIDTH - 40, 84, NAVY)
    draw_text(cv, MARGIN, 38, "THE WORLD", 8, PAPER)
    date = "FRIDAY, 4 DECEMBER 2026"
    draw_text(cv, WIDTH - MARGIN - text_width(date, 2), 66, date, 2, PAPER)
    cv.hline(MARGIN, 116, CONTENT_W, 3, FOREST)

    # ---- "Also today" index strip (moved to the top) -------------------
    draw_centred(cv, WIDTH // 2, 128,
                 "ALSO TODAY: RBI RATE DECISION \u2022 US JOBS REPORT "
                 "\u2022 BOLOGNA v ROMA",
                 2, FOREST)
    cv.hline(MARGIN, 152, CONTENT_W, 1, GREY)

    # ---- Lead story: Kyiv, text left + vertical stat rail right -------
    lead_w = 692
    rail_x = MARGIN + lead_w + 24
    rail_w = WIDTH - MARGIN - rail_x
    draw_text(cv, MARGIN, 170, "UKRAINE \u2014 DAY OF MOURNING", 2, FOREST)
    draw_text(cv, MARGIN, 196, "KYIV MOURNS ITS DEAD", 5, INK)
    draw_text(cv, MARGIN, 238,
              "Three days of strikes leave at least 33 dead.", 2, GREY)
    draw_block(cv, MARGIN, 266, lead_w,
               "Kyiv declared Friday a day of mourning after three days of "
               "Russian strikes killed at least 33 people across Ukraine. "
               "A shopping mall, the National Opera and the German embassy "
               "were hit in the capital.",
               2, INK)

    # Three number boxes stacked vertically in the rail.
    stats = [
        ("33+", ("KILLED IN", "THREE DAYS")),
        ("13", ("KILLED IN KYIV,", "DEC 2-3")),
        ("3", ("DAYS OF DAYLIGHT", "STRIKES")),
    ]
    box_y = 170
    for number, caption_lines in stats:
        cv.frame(rail_x, box_y, rail_w, 76, 1, GREY)
        draw_centred(cv, rail_x + rail_w // 2, box_y + 8, number, 4, FOREST)
        draw_centred(cv, rail_x + rail_w // 2, box_y + 42,
                     caption_lines[0], 2, INK)
        draw_centred(cv, rail_x + rail_w // 2, box_y + 59,
                     caption_lines[1], 2, INK)
        box_y += 84
    cv.hline(MARGIN, 428, CONTENT_W, 1, INK)
    cv.hline(MARGIN, 432, CONTENT_W, 1, INK)

    # ---- Middle row: three columns ------------------------------------
    col_w = (CONTENT_W - 2 * 28) // 3
    col_x = [MARGIN, MARGIN + col_w + 28, MARGIN + 2 * (col_w + 28)]
    cv.vline(col_x[0] + col_w + 14, 452, 280, 1, GREY)
    cv.vline(col_x[1] + col_w + 14, 452, 280, 1, GREY)

    # Left: Rubio / Putin.
    draw_text(cv, col_x[0], 452, "UNITED STATES \u2014 NATO", 2, FOREST)
    draw_text(cv, col_x[0], 478, "RUBIO: PUTIN NOT", 3, INK)
    draw_text(cv, col_x[0], 502, "SERIOUS ABOUT", 3, INK)
    draw_text(cv, col_x[0], 526, "PEACE", 3, INK)
    draw_block(cv, col_x[0], 562, col_w,
               "Secretary of State Marco Rubio told NATO allies that "
               "Vladimir Putin is not genuinely interested in ending the "
               "war, the Wall Street Journal reported. Envoys Witkoff and "
               "Kushner meet Ukrainian officials in Miami today.",
               2, INK)

    # Middle: Duterte trial.
    draw_text(cv, col_x[1], 452, "PHILIPPINES \u2014 TRIAL", 2, FOREST)
    draw_text(cv, col_x[1], 478, "DUTERTE TAKES", 3, INK)
    draw_text(cv, col_x[1], 502, "THE STAND", 3, INK)
    draw_block(cv, col_x[1], 538, col_w,
               "Vice President Sara Duterte testified under oath on day 49 "
               "of her impeachment trial, facing questions over about "
               "P817 million in alleged unexplained wealth.",
               2, INK)
    draw_text(cv, col_x[1], 672, "TRIAL: DAY 49 \u2014 SENATE", 2, GREY)
    draw_text(cv, col_x[1], 689, "PASAY CITY", 2, GREY)

    # Right: Marcos estate-tax row.
    draw_text(cv, col_x[2], 452, "PHILIPPINES \u2014 MANILA", 2, FOREST)
    draw_text(cv, col_x[2], 478, "MARCOS", 3, INK)
    draw_text(cv, col_x[2], 502, "ESTATE-TAX ROW", 3, INK)
    draw_block(cv, col_x[2], 538, col_w,
               "Malacanang called the 'tax evader' tag against President "
               "Marcos Jr libellous as a P203-billion family estate-tax "
               "deadline lapsed.",
               2, INK)
    cv.hline(MARGIN, 748, CONTENT_W, 1, INK)
    cv.hline(MARGIN, 752, CONTENT_W, 1, INK)

    # ---- Bottom band: US pledge as a pull-number ----------------------
    draw_text(cv, MARGIN, 772, "ECONOMY \u2014 AID", 2, FOREST)
    draw_text(cv, MARGIN, 798, "$126M", 8, FOREST)
    draw_text(cv, MARGIN, 864, "PLEDGED BY WASHINGTON", 2, INK)
    draw_text(cv, 364, 772, "US PLEDGES $126M", 4, INK)
    draw_block(cv, 364, 812, 624,
               "Washington pledged $126 million for Philippine "
               "infrastructure and economic projects, Manila said, in a "
               "boost to development spending.",
               2, INK)
    cv.hline(MARGIN, 896, CONTENT_W, 1, INK)
    cv.hline(MARGIN, 900, CONTENT_W, 1, INK)

    # ---- Sources footer -------------------------------------------------
    draw_centred(cv, WIDTH // 2, 916,
                 "SOURCES: AL JAZEERA \u2022 WALL STREET JOURNAL \u2022 ABS-CBN",
                 2, GREY)
    draw_centred(cv, WIDTH // 2, 934,
                 "PHILIPPINE STAR \u2022 BUSINESSWORLD \u2022 "
                 "FRIDAY 4 DECEMBER 2026",
                 2, GREY)

    return encode_png(WIDTH, HEIGHT, cv.pixels)


# ---------------------------------------------------------------- entry

def main():
    out_path = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    data = build_page()
    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out_path, "wb") as fh:
        fh.write(data)

    # Self-check: valid PNG signature and the required 1024x1024 size.
    with open(out_path, "rb") as fh:
        blob = fh.read()
    assert blob[:8] == b"\x89PNG\r\n\x1a\n", "bad PNG signature"
    width, height = struct.unpack(">II", blob[16:24])
    assert (width, height) == (WIDTH, HEIGHT), "wrong dimensions"
    assert len(blob) <= 1024 * 1024, "image over the 1 MiB limit"
    digest = hashlib.sha256(blob).hexdigest()
    print("WROTE %s %d bytes sha256=%s" % (out_path, len(blob), digest))


if __name__ == "__main__":
    main()
