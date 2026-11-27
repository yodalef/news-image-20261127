"""Draw one image summing up the world news of Friday 27 November 2026.

Stdlib-only: renders a newspaper-style front page (dated masthead plus
eight story cards with simple drawn icons) into a PNG written to
/output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png). The drawing is a
pure function of the constants below, so two runs write identical bytes.
"""

import os
import struct
import zlib

W = 1024
H = 1024

BG = (246, 243, 236)
PAPER = (255, 255, 255)
INK = (26, 28, 34)
BORDER = (198, 193, 182)
SUB = (92, 96, 104)
RED = (178, 44, 44)
WHITE = (255, 255, 255)

# 5x7 bitmap font; each glyph is 7 rows of 5 pixels, rows joined by "/".
FONT = {
    "A": "01110/10001/10001/11111/10001/10001/10001",
    "B": "11110/10001/10001/11110/10001/10001/11110",
    "C": "01110/10001/10000/10000/10000/10001/01110",
    "D": "11100/10010/10001/10001/10001/10010/11100",
    "E": "11111/10000/10000/11110/10000/10000/11111",
    "F": "11111/10000/10000/11110/10000/10000/10000",
    "G": "01110/10001/10000/10111/10001/10001/01111",
    "H": "10001/10001/10001/11111/10001/10001/10001",
    "I": "01110/00100/00100/00100/00100/00100/01110",
    "J": "00111/00010/00010/00010/00010/10010/01100",
    "K": "10001/10010/10100/11000/10100/10010/10001",
    "L": "10000/10000/10000/10000/10000/10000/11111",
    "M": "10001/11011/10101/10101/10001/10001/10001",
    "N": "10001/11001/10101/10011/10001/10001/10001",
    "O": "01110/10001/10001/10001/10001/10001/01110",
    "P": "11110/10001/10001/11110/10000/10000/10000",
    "Q": "01110/10001/10001/10001/10101/10010/01101",
    "R": "11110/10001/10001/11110/10100/10010/10001",
    "S": "01111/10000/10000/01110/00001/00001/11110",
    "T": "11111/00100/00100/00100/00100/00100/00100",
    "U": "10001/10001/10001/10001/10001/10001/01110",
    "V": "10001/10001/10001/10001/10001/01010/00100",
    "W": "10001/10001/10001/10101/10101/10101/01010",
    "X": "10001/01010/00100/00100/01010/10001/10001",
    "Y": "10001/01010/00100/00100/00100/00100/00100",
    "Z": "11111/00001/00010/00100/01000/10000/11111",
    "0": "01110/10001/10011/10101/11001/10001/01110",
    "1": "00100/01100/00100/00100/00100/00100/01110",
    "2": "01110/10001/00001/00110/01000/10000/11111",
    "3": "11111/00010/00100/00010/00001/10001/01110",
    "4": "00010/00110/01010/10010/11111/00010/00010",
    "5": "11111/10000/11110/00001/00001/10001/01110",
    "6": "00110/01000/10000/11110/10001/10001/01110",
    "7": "11111/00001/00010/00100/01000/01000/01000",
    "8": "01110/10001/10001/01110/10001/10001/01110",
    "9": "01110/10001/10001/01111/00001/00010/01100",
    " ": "00000/00000/00000/00000/00000/00000/00000",
    ".": "00000/00000/00000/00000/00000/01100/01100",
    ",": "00000/00000/00000/00000/01100/00100/01000",
    ";": "00000/01100/01100/00000/01100/00100/01000",
    ":": "00000/01100/01100/00000/01100/01100/00000",
    "-": "00000/00000/00000/01110/00000/00000/00000",
    "/": "00001/00010/00010/00100/01000/01000/10000",
    "%": "11001/11010/00010/00100/01000/01011/10011",
    "+": "00000/00100/00100/01110/00100/00100/00000",
    "'": "00100/00100/01000/00000/00000/00000/00000",
}
GLYPHS = {ch: spec.split("/") for ch, spec in FONT.items()}


def tint(color, frac=0.86):
    return tuple(round(c + (255 - c) * frac) for c in color)


class Canvas:
    def __init__(self, w, h, color):
        self.w = w
        self.h = h
        self.buf = bytearray(bytes(color) * (w * h))

    def set_px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(color)

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def fill_circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set_px(xx, yy, color)

    def ring(self, cx, cy, r, thick, color):
        lo = (r - thick) ** 2
        hi = r * r
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if lo <= d2 <= hi:
                    self.set_px(xx, yy, color)

    def line(self, x0, y0, x1, y1, thick, color):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        rad = max(1, thick // 2)
        for s in range(steps + 1):
            xx = round(x0 + (x1 - x0) * s / steps)
            yy = round(y0 + (y1 - y0) * s / steps)
            self.fill_circle(xx, yy, rad, color)

    def text_width(self, s, scale):
        return len(s) * 6 * scale

    def draw_text(self, x, y, s, scale, color):
        for ch in s:
            glyph = GLYPHS.get(ch, GLYPHS[" "])
            for r, row in enumerate(glyph):
                for c, bit in enumerate(row):
                    if bit == "1":
                        self.fill_rect(x + c * scale, y + r * scale,
                                       scale, scale, color)
            x += 6 * scale

    def draw_text_centered(self, cx, y, s, scale, color):
        self.draw_text(cx - self.text_width(s, scale) // 2, y, s, scale, color)


def wrap(s, max_chars):
    lines = []
    cur = ""
    for word in s.split(" "):
        nxt = word if not cur else cur + " " + word
        if len(nxt) <= max_chars:
            cur = nxt
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# --- icons: each draws inside a box centred on (cx, cy) -----------------

def icon_drone(cv, cx, cy, col):
    for dx, dy in ((-30, -30), (30, -30), (-30, 30), (30, 30)):
        cv.line(cx, cy, cx + dx, cy + dy, 5, col)
        cv.ring(cx + dx, cy + dy, 12, 3, col)
    cv.fill_circle(cx, cy, 10, col)
    cv.fill_circle(cx, cy, 4, WHITE)


def icon_tanker(cv, cx, cy, col):
    cv.fill_rect(cx - 32, cy - 4, 44, 11, col)
    cv.fill_rect(cx + 16, cy - 16, 13, 25, col)
    cv.fill_rect(cx - 24, cy - 13, 8, 9, col)
    cv.fill_rect(cx - 41, cy + 7, 82, 15, col)
    cv.line(cx - 38, cy + 33, cx - 14, cy + 33, 4, col)
    cv.line(cx - 6, cy + 37, cx + 18, cy + 37, 4, col)
    cv.line(cx + 24, cy + 33, cx + 40, cy + 33, 4, col)


def icon_skyline(cv, cx, cy, col):
    cv.fill_rect(cx - 42, cy + 4, 16, 28, col)
    cv.fill_rect(cx - 24, cy - 8, 14, 40, col)
    cv.fill_rect(cx - 8, cy + 8, 18, 24, col)
    cv.fill_rect(cx + 12, cy - 2, 13, 34, col)
    cv.fill_rect(cx - 44, cy + 32, 88, 3, col)
    bx, by = cx + 27, cy - 24
    cv.fill_circle(bx, by, 5, RED)
    for dx, dy in ((-13, 0), (13, 0), (0, -13), (0, 13),
                   (-9, -9), (9, -9), (-9, 9), (9, 9)):
        cv.line(bx, by, bx + dx, by + dy, 3, RED)


def icon_talks(cv, cx, cy, col):
    cv.fill_rect(cx - 42, cy - 28, 48, 30, col)
    cv.line(cx - 34, cy + 2, cx - 26, cy + 14, 4, col)
    for dx in (-30, -21, -12):
        cv.fill_circle(cx + dx, cy - 13, 3, WHITE)
    cv.fill_rect(cx - 4, cy + 2, 48, 30, INK)
    cv.line(cx + 36, cy + 32, cx + 28, cy + 42, 4, INK)
    for dx in (8, 17, 26):
        cv.fill_circle(cx + dx, cy + 17, 3, WHITE)


def icon_percent(cv, cx, cy, col):
    cv.ring(cx, cy, 41, 3, col)
    cv.draw_text(cx - 27, cy - 31, "%", 9, col)


def icon_cross(cv, cx, cy, col):
    cv.ring(cx, cy, 41, 3, col)
    cv.fill_rect(cx - 8, cy - 26, 16, 52, RED)
    cv.fill_rect(cx - 26, cy - 8, 52, 16, RED)


def icon_storm(cv, cx, cy, col):
    cv.fill_circle(cx - 18, cy - 8, 15, col)
    cv.fill_circle(cx + 4, cy - 16, 19, col)
    cv.fill_circle(cx + 24, cy - 8, 14, col)
    cv.fill_rect(cx - 33, cy - 8, 66, 13, col)
    bolt = (230, 160, 20)
    cv.line(cx + 4, cy + 10, cx - 6, cy + 24, 4, bolt)
    cv.line(cx - 6, cy + 24, cx + 3, cy + 24, 4, bolt)
    cv.line(cx + 3, cy + 24, cx - 8, cy + 40, 4, bolt)


def icon_ballot(cv, cx, cy, col):
    cv.fill_rect(cx - 17, cy - 36, 34, 36, INK)
    cv.fill_rect(cx - 15, cy - 34, 30, 32, WHITE)
    cv.fill_rect(cx - 9, cy - 26, 18, 3, SUB)
    cv.fill_rect(cx - 9, cy - 18, 18, 3, SUB)
    cv.fill_rect(cx - 9, cy - 10, 12, 3, SUB)
    cv.fill_rect(cx - 36, cy + 2, 72, 32, col)
    cv.fill_rect(cx - 18, cy + 2, 36, 5, INK)
    cv.fill_rect(cx - 40, cy + 34, 80, 4, INK)


STORIES = [
    ("KUWAIT", "DRONE KILLS 2 ITALIAN TECHNICIANS",
     "IRAN BLAMED; TEHRAN DENIES ROLE", (176, 44, 44), icon_drone),
    ("GULF / ENERGY", "TANKERS HIT MINES IN HORMUZ STRAIT",
     "SAUDI REFINERY ATTACK KILLS 1", (18, 92, 148), icon_tanker),
    ("MIDDLE EAST", "ISRAELI STRIKES KILL 10 IN GAZA",
     "HAMAS WEIGHS ITS RESPONSE", (168, 96, 22), icon_skyline),
    ("EUROPE / UKRAINE", "TRUMP URGES PUTIN TO END AGGRESSION",
     "PUTIN OPEN TO UKRAINE DEAL", (26, 116, 80), icon_talks),
    ("TRADE", "US TARIFFS UP TO 20 PERCENT",
     "CHINA, EU + 12 MORE; MANY OBJECT", (148, 42, 110), icon_percent),
    ("AFRICA / HEALTH", "CONGO EBOLA CASES PASS 12,000",
     "FIGHTING DISRUPTS AID WORK", (0, 128, 128), icon_cross),
    ("NORTH AMERICA", "BIG STORM BATTERS US AT THANKSGIVING",
     "THANKSGIVING PLANS DISRUPTED", (72, 84, 160), icon_storm),
    ("OCEANIA", "NZ ELECTION ENDS DEADLOCKED",
     "CENTRISTS HOLD THE BALANCE", (64, 64, 64), icon_ballot),
]

MARGIN = 20
GAP = 12
CARD_W = (W - 2 * MARGIN - GAP) // 2
GRID_TOP = 182
ROW_H = 198
ROW_GAP = 8


def draw_card(cv, x, y, story):
    cat, head, sub, accent, icon = story
    cv.fill_rect(x, y, CARD_W, ROW_H, PAPER)
    cv.fill_rect(x, y, CARD_W, 2, BORDER)
    cv.fill_rect(x, y + ROW_H - 2, CARD_W, 2, BORDER)
    cv.fill_rect(x, y, 2, ROW_H, BORDER)
    cv.fill_rect(x + CARD_W - 2, y, 2, ROW_H, BORDER)
    cv.fill_rect(x, y, 7, ROW_H, accent)
    cv.fill_rect(x + 16, y + 51, 92, 96, tint(accent))
    icon(cv, x + 62, y + 99, accent)
    tx = x + 124
    cv.draw_text(tx, y + 14, cat, 3, accent)
    for i, ln in enumerate(wrap(head, 14)):
        cv.draw_text(tx, y + 42 + i * 33, ln, 4, INK)
    for i, ln in enumerate(wrap(sub, 19)):
        cv.draw_text(tx, y + 146 + i * 25, ln, 3, SUB)


def render():
    cv = Canvas(W, H, BG)
    cv.draw_text_centered(W // 2, 30, "WORLD NEWS", 10, INK)
    cv.draw_text_centered(W // 2, 114, "FRIDAY 27 NOVEMBER 2026", 5, INK)
    cv.fill_rect(MARGIN, 160, W - 2 * MARGIN, 4, INK)
    cv.fill_rect(MARGIN, 168, W - 2 * MARGIN, 2, RED)
    for i, story in enumerate(STORIES):
        x = MARGIN + (i % 2) * (CARD_W + GAP)
        y = GRID_TOP + (i // 2) * (ROW_H + ROW_GAP)
        draw_card(cv, x, y, story)
    cv.draw_text_centered(W // 2, 1004,
                          "27 NOVEMBER 2026 - THE WORLD IN ONE IMAGE", 2, SUB)
    return cv


def encode_png(cv):
    raw = bytearray()
    row_bytes = cv.w * 3
    for yy in range(cv.h):
        raw.append(0)
        raw += cv.buf[yy * row_bytes:(yy + 1) * row_bytes]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    data = encode_png(render())
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
