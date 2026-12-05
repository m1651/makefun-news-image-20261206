#!/usr/bin/env python3
"""The World Today - Sunday 6 December 2026 in one page.

Stdlib-only newspaper front page: an RGB bytearray canvas, a hand-written
rect/line/ellipse/polygon rasteriser, a vector stroke font invented for this
entry, and a PNG encoder built from struct + zlib. No Pillow, no network,
no third-party imports at all, so it runs in the grader's bare python3.13
sandbox (python3 -P -s) as user 65534 with a read-only repo.

Writes 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png (default
/output/entry.png), under the 1 MiB gate. All news text is embedded here:
stories gathered live on the morning of 6 December 2026 from Reuters, the
Associated Press, US Central Command, Nvidia and market reports. Every
story names its source; the edition is dated 6 December 2026 and each
story states the day its events happened (Saturday 5 December for most,
as a Sunday paper reports Saturday's news).
"""

import os
import struct
import zlib

W = H = 1024
MARGIN = 30
CONTENT = W - 2 * MARGIN  # 964

PAPER = (247, 243, 234)
INK = (26, 26, 26)
MUTED = (90, 84, 72)
RED = (176, 42, 30)
RULE = (26, 26, 26)
CARD_BG = (255, 253, 247)
BAND_DARK = (31, 42, 56)

# ---------------------------------------------------------------- canvas

pix = bytearray(W * H * 3)


def _idx(x, y):
    return (y * W + x) * 3


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = _idx(x, y)
        pix[i] = c[0]
        pix[i + 1] = c[1]
        pix[i + 2] = c[2]


def fill_rect(x0, y0, x1, y1, c):
    """Fill the half-open rectangle [x0, x1) x [y0, y1), clipped."""
    if x0 < 0:
        x0 = 0
    if y0 < 0:
        y0 = 0
    if x1 > W:
        x1 = W
    if y1 > H:
        y1 = H
    if x0 >= x1 or y0 >= y1:
        return
    r, g, b = c
    row = bytes((r, g, b)) * (x1 - x0)
    for y in range(y0, y1):
        i = _idx(x0, y)
        pix[i:i + len(row)] = row


def _stamp(x, y, c, w):
    r = w // 2
    fill_rect(x - r, y - r, x - r + w, y - r + w, c)


def line(x0, y0, x1, y1, c, w=1):
    """Bresenham line, thickness w stamped as squares along the path."""
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        _stamp(x0, y0, c, w)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def ellipse_fill(cx, cy, rx, ry, c):
    if rx <= 0 or ry <= 0:
        return
    for dy in range(-ry, ry + 1):
        t = 1.0 - (dy * dy) / float(ry * ry)
        dx = int(rx * (t ** 0.5)) if t > 0 else 0
        fill_rect(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, c)


def ellipse_outline(cx, cy, rx, ry, c, w=1):
    if rx <= 0 or ry <= 0:
        return
    # Sample the ellipse densely; stamping keeps the ring continuous.
    import math
    steps = max(24, int(2.0 * 3.141592653589793 * max(rx, ry)))
    for i in range(steps + 1):
        a = 2.0 * 3.141592653589793 * i / steps
        _stamp(int(round(cx + rx * math.cos(a))),
               int(round(cy + ry * math.sin(a))), c, w)


def polygon(points, c):
    """Scanline fill of a simple polygon (even-odd rule), clipped."""
    if len(points) < 3:
        return
    ys = [p[1] for p in points]
    y0 = max(0, min(ys))
    y1 = min(H - 1, max(ys))
    n = len(points)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x1, y1p = points[i]
            x2, y2p = points[(i + 1) % n]
            if (y1p <= y < y2p) or (y2p <= y < y1p):
                xs.append(x1 + (y - y1p) * (x2 - x1) / float(y2p - y1p))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            fill_rect(int(round(xs[i])), y, int(round(xs[i + 1])) + 1,
                      y + 1, c)


# Short aliases used by the scene painters.
def rect(x0, y0, x1, y1, c):
    fill_rect(x0, y0, x1, y1, c)


def ell(cx, cy, rx, ry, c):
    ellipse_fill(cx, cy, rx, ry, c)


def ell_o(cx, cy, rx, ry, c, w=1):
    ellipse_outline(cx, cy, rx, ry, c, w)


def poly(points, c):
    polygon(points, c)


def ln(x0, y0, x1, y1, c, w=1):
    line(x0, y0, x1, y1, c, w)

# ---------------------------------------------------------------- stroke font
# A vector stroke font invented for this entry. Each glyph is a list of
# polylines on a 5-wide, 10-tall grid: x 0..4, y 0..9. Capitals span y 0..7,
# lowercase x-height y 3..7, descenders reach y 9. A glyph is scaled by
# size/10 per grid unit and advanced by 5.5 units, so text is monospace-ish
# and its width is exactly len(text) * 0.55 * size.

GLYPHS = {
    "0": [((0, 1), (0, 6), (1, 7), (3, 7), (4, 6), (4, 1), (3, 0), (1, 0),
           (0, 1)), ((1, 6), (3, 1))],
    "1": [((1, 1), (2, 0)), ((2, 0), (2, 7)), ((0, 7), (4, 7))],
    "2": [((0, 1), (1, 0), (3, 0), (4, 1), (4, 3), (0, 7), (4, 7))],
    "3": [((0, 1), (1, 0), (3, 0), (4, 1), (4, 3), (3, 4)),
          ((3, 4), (4, 5), (4, 6), (3, 7), (1, 7), (0, 6))],
    "4": [((0, 0), (0, 4), (4, 4)), ((3, 0), (3, 7))],
    "5": [((4, 0), (0, 0), (0, 3), (3, 3), (4, 4), (4, 6), (3, 7), (1, 7),
           (0, 6))],
    "6": [((4, 1), (3, 0), (1, 0), (0, 1), (0, 6), (1, 7), (3, 7), (4, 6),
           (4, 4), (3, 3), (1, 3), (0, 4))],
    "7": [((0, 0), (4, 0), (2, 7))],
    "8": [((1, 0), (3, 0), (4, 1), (4, 3), (3, 4), (1, 4), (0, 3), (0, 1),
           (1, 0)),
          ((1, 4), (3, 4), (4, 5), (4, 6), (3, 7), (1, 7), (0, 6), (0, 5),
           (1, 4))],
    "9": [((0, 6), (1, 7), (3, 7), (4, 6), (4, 1), (3, 0), (1, 0), (0, 1),
           (0, 3), (1, 4), (3, 4), (4, 3))],
    "A": [((0, 7), (2, 0), (4, 7)), ((1, 4), (3, 4))],
    "B": [((0, 0), (0, 7)), ((0, 0), (3, 0), (4, 1), (4, 3), (3, 4), (0, 4)),
          ((3, 4), (4, 5), (4, 6), (3, 7), (0, 7))],
    "C": [((4, 1), (3, 0), (1, 0), (0, 1), (0, 6), (1, 7), (3, 7), (4, 6))],
    "D": [((0, 0), (0, 7)), ((0, 0), (3, 0), (4, 1), (4, 6), (3, 7), (0, 7))],
    "E": [((0, 0), (0, 7)), ((0, 0), (4, 0)), ((0, 3), (3, 3)),
          ((0, 7), (4, 7))],
    "F": [((0, 0), (0, 7)), ((0, 0), (4, 0)), ((0, 3), (3, 3))],
    "G": [((4, 1), (3, 0), (1, 0), (0, 1), (0, 6), (1, 7), (3, 7), (4, 6),
           (4, 4), (2, 4))],
    "H": [((0, 0), (0, 7)), ((4, 0), (4, 7)), ((0, 3), (4, 3))],
    "I": [((1, 0), (3, 0)), ((2, 0), (2, 7)), ((1, 7), (3, 7))],
    "J": [((4, 0), (4, 6), (3, 7), (1, 7), (0, 6))],
    "K": [((0, 0), (0, 7)), ((4, 0), (0, 4)), ((1, 3), (4, 7))],
    "L": [((0, 0), (0, 7)), ((0, 7), (4, 7))],
    "M": [((0, 7), (0, 0), (2, 4), (4, 0), (4, 7))],
    "N": [((0, 7), (0, 0), (4, 7), (4, 0))],
    "O": [((1, 0), (3, 0), (4, 1), (4, 6), (3, 7), (1, 7), (0, 6), (0, 1),
           (1, 0))],
    "P": [((0, 0), (0, 7)), ((0, 0), (3, 0), (4, 1), (4, 3), (3, 4), (0, 4))],
    "Q": [((1, 0), (3, 0), (4, 1), (4, 6), (3, 7), (1, 7), (0, 6), (0, 1),
           (1, 0)), ((3, 5), (4, 7))],
    "R": [((0, 0), (0, 7)), ((0, 0), (3, 0), (4, 1), (4, 3), (3, 4), (0, 4)),
          ((2, 4), (4, 7))],
    "S": [((4, 1), (3, 0), (1, 0), (0, 1), (0, 3), (1, 4), (3, 4), (4, 5),
           (4, 6), (3, 7), (1, 7), (0, 6))],
    "T": [((0, 0), (4, 0)), ((2, 0), (2, 7))],
    "U": [((0, 0), (0, 6), (1, 7), (3, 7), (4, 6), (4, 0))],
    "V": [((0, 0), (2, 7), (4, 0))],
    "W": [((0, 0), (1, 7), (2, 3), (3, 7), (4, 0))],
    "X": [((0, 0), (4, 7)), ((4, 0), (0, 7))],
    "Y": [((0, 0), (2, 3), (4, 0)), ((2, 3), (2, 7))],
    "Z": [((0, 0), (4, 0), (0, 7), (4, 7))],
    "a": [((1, 3), (3, 3), (4, 4), (4, 6), (3, 7), (1, 7), (0, 6), (0, 4),
           (1, 3)), ((4, 3), (4, 7))],
    "b": [((0, 0), (0, 7)), ((0, 3), (2, 3), (3, 4), (3, 6), (2, 7), (0, 7))],
    "c": [((4, 4), (3, 3), (1, 3), (0, 4), (0, 6), (1, 7), (3, 7), (4, 6))],
    "d": [((4, 0), (4, 7)), ((3, 3), (1, 3), (0, 4), (0, 6), (1, 7), (3, 7),
           (4, 6))],
    "e": [((3, 3), (1, 3), (0, 4), (0, 6), (1, 7), (3, 7), (4, 6), (4, 4),
           (0, 4))],
    "f": [((3, 1), (2, 0), (1, 1), (1, 7)), ((0, 3), (3, 3))],
    "g": [((1, 3), (3, 3), (4, 4), (4, 6), (3, 7), (1, 7), (0, 6), (0, 4),
           (1, 3)), ((4, 6), (4, 8), (3, 9), (1, 9))],
    "h": [((0, 0), (0, 7)), ((0, 3), (2, 3), (3, 4), (4, 5), (4, 7))],
    "i": [((2, 3), (2, 7)), ((2, 1), (2, 1))],
    "j": [((3, 3), (3, 8), (2, 9), (1, 9)), ((3, 1), (3, 1))],
    "k": [((0, 0), (0, 7)), ((3, 3), (0, 5)), ((1, 4), (3, 7))],
    "l": [((2, 0), (2, 7))],
    "m": [((0, 3), (0, 7)), ((0, 3), (1, 3), (2, 4), (2, 7)),
          ((2, 3), (3, 3), (4, 4), (4, 7))],
    "n": [((0, 3), (0, 7)), ((0, 3), (2, 3), (3, 4), (4, 5), (4, 7))],
    "o": [((1, 3), (3, 3), (4, 4), (4, 6), (3, 7), (1, 7), (0, 6), (0, 4),
           (1, 3))],
    "p": [((0, 3), (0, 9)), ((0, 3), (2, 3), (3, 4), (3, 6), (2, 7), (0, 7))],
    "q": [((4, 3), (4, 9)), ((4, 3), (2, 3), (1, 4), (1, 6), (2, 7), (4, 7))],
    "r": [((0, 3), (0, 7)), ((0, 3), (2, 3), (3, 4), (3, 5))],
    "s": [((4, 4), (3, 3), (1, 3), (0, 4), (0, 5), (1, 6), (3, 6), (4, 7))],
    "t": [((2, 0), (2, 7)), ((0, 3), (3, 3)), ((1, 7), (3, 7))],
    "u": [((0, 3), (0, 6), (1, 7), (3, 7), (4, 6), (4, 3))],
    "v": [((0, 3), (2, 7), (4, 3))],
    "w": [((0, 3), (1, 7), (2, 4), (3, 7), (4, 3))],
    "x": [((0, 3), (4, 7)), ((4, 3), (0, 7))],
    "y": [((0, 3), (2, 6), (4, 3)), ((2, 6), (2, 9), (1, 9))],
    "z": [((0, 3), (4, 3), (0, 7), (4, 7))],
    " ": [],
    ".": [((2, 7), (2, 7))],
    ",": [((2, 7), (2, 7)), ((2, 7), (1, 9))],
    ";": [((2, 3), (2, 3)), ((2, 7), (2, 7)), ((2, 7), (1, 9))],
    ":": [((2, 3), (2, 3)), ((2, 6), (2, 6))],
    "'": [((2, 0), (2, 2))],
    '"': [((1, 0), (1, 2)), ((3, 0), (3, 2))],
    "!": [((2, 0), (2, 5)), ((2, 7), (2, 7))],
    "?": [((1, 1), (2, 0), (3, 0), (4, 1), (4, 2), (3, 3), (2, 4)),
          ((2, 7), (2, 7))],
    "-": [((0, 4), (4, 4))],
    "·": [((2, 3), (2, 3))],
    "(": [((3, 0), (2, 1), (2, 6), (3, 7))],
    ")": [((1, 0), (2, 1), (2, 6), (1, 7))],
    "/": [((4, 0), (0, 7))],
    "%": [((0, 0), (2, 0), (2, 2), (0, 2), (0, 0)),
          ((4, 7), (2, 7), (2, 5), (4, 5), (4, 7)), ((4, 0), (0, 7))],
    "$": [((2, 0), (2, 7)),
          ((4, 1), (3, 0), (1, 0), (0, 1), (0, 3), (1, 4), (3, 4), (4, 5),
           (4, 6), (3, 7), (1, 7), (0, 6))],
    "+": [((2, 0), (2, 7)), ((0, 3), (4, 3))],
    "=": [((0, 2), (4, 2)), ((0, 5), (4, 5))],
    "*": [((2, 0), (2, 7)), ((0, 2), (4, 5)), ((4, 2), (0, 5))],
    "_": [((0, 7), (4, 7))],
    "<": [((3, 0), (0, 3), (3, 7))],
    ">": [((1, 0), (4, 3), (1, 7))],
}

# Characters that map onto a plain-ASCII glyph, plus accent folding.
_NORM = {
    "\u201c": '"', "\u201d": '"', "\u2018": "'", "\u2019": "'",
    "\u2013": "-", "\u2014": "-", "\u00a0": " ",
    "\u00e1": "a", "\u00e0": "a", "\u00e4": "a", "\u00e2": "a",
    "\u00e9": "e", "\u00e8": "e", "\u00eb": "e", "\u00ea": "e",
    "\u00ed": "i", "\u00ec": "i", "\u00f3": "o", "\u00f2": "o",
    "\u00f6": "o", "\u00fa": "u", "\u00f9": "u", "\u00fc": "u",
    "\u00f1": "n", "\u00e7": "c",
}


def _norm(ch):
    return _NORM.get(ch, ch)


def text_width(text, size):
    """Width in pixels of text at the given size (advance 0.55 * size)."""
    return len(text) * 5.5 * size / 10.0


def draw_text(x, y, text, size, color, bold=False):
    """Draw text with its top at y. Returns the x just past the last char."""
    unit = size / 10.0
    adv = 5.5 * unit
    wdt = max(1, int(round(size / 13.0))) + (1 if bold else 0)
    cx = float(x)
    for ch in text:
        strokes = GLYPHS.get(_norm(ch))
        if strokes:
            for stroke in strokes:
                pts = [(int(round(cx + gx * unit)),
                        int(round(y + gy * unit))) for gx, gy in stroke]
                if len(pts) == 1:
                    _stamp(pts[0][0], pts[0][1], color, wdt)
                else:
                    for i in range(len(pts) - 1):
                        line(pts[i][0], pts[i][1], pts[i + 1][0],
                             pts[i + 1][1], color, wdt)
        cx += adv
    return cx


def wrap(text, size, max_w):
    """Greedy word wrap; returns a list of lines."""
    adv = 5.5 * size / 10.0
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            trial = cur + " " + word
            if len(trial) * adv <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def draw_wrapped(text, size, x, y, max_w, line_h, color, max_lines=None,
                 bold=False):
    """Draw wrapped text; returns the y just below the last line drawn."""
    lines = wrap(text, size, max_w)
    if max_lines is not None:
        lines = lines[:max_lines]
    for ln_text in lines:
        draw_text(x, y, ln_text, size, color, bold=bold)
        y += line_h
    return y


def fit_size(text, start, minimum, max_w, max_lines, bold=False):
    """Largest size (<= start, >= minimum) fitting in max_lines lines."""
    for size in range(start, minimum - 1, -1):
        if len(wrap(text, size, max_w)) <= max_lines:
            return size
    return minimum

# ---------------------------------------------------------------- scenes
# Small flat illustrations, one per story, drawn with the rasteriser.

def scene_gambia(x, y, w, h):
    """Ballot drum and marbles under a morning sun (Gambia's marble vote)."""
    rect(x, y, x + w, y + h, (168, 205, 225))
    ell(x + w - 48, y + 48, 30, 30, (245, 196, 66))
    rect(x, y + h - 64, x + w, y + h, (112, 150, 84))
    px = x + 34
    rect(px, y + 30, px + 5, y + h - 64, (60, 60, 60))
    fx, fy = px + 5, y + 30
    fw = 92
    rect(fx, fy, fx + fw, fy + 18, (206, 17, 38))       # red
    rect(fx, fy + 18, fx + fw, fy + 22, (255, 255, 255))
    rect(fx, fy + 22, fx + fw, fy + 36, (12, 35, 99))   # blue
    rect(fx, fy + 36, fx + fw, fy + 40, (255, 255, 255))
    rect(fx, fy + 40, fx + fw, fy + 54, (0, 122, 61))   # green
    cx = x + w // 2 + 30
    top = y + h - 150
    ell(cx, top + 17, 78, 17, (74, 74, 74))
    rect(cx - 78, top + 16, cx + 78, y + h - 64, (52, 52, 52))
    ell_o(cx, top + 17, 78, 17, (20, 20, 20), 2)
    ell(cx, top + 17, 46, 10, (30, 30, 30))
    for mx, my, col in (
        (cx - 30, top - 52, (206, 17, 38)),
        (cx + 8, top - 78, (245, 196, 66)),
        (cx + 44, top - 44, (12, 35, 99)),
        (cx - 58, top - 26, (0, 122, 61)),
    ):
        ell(mx, my, 11, 11, col)
        ell_o(mx, my, 11, 11, (255, 255, 255), 2)
    for mx, col in ((cx - 58, (206, 17, 38)), (cx - 34, (245, 196, 66)),
                    (cx + 58, (0, 122, 61))):
        my = y + h - 78
        ell(mx, my, 9, 9, col)
        ell_o(mx, my, 9, 9, (255, 255, 255), 2)


def scene_redsea(x, y, w, h):
    """Farasan port pier on the Red Sea, missile trail overhead."""
    rect(x, y, x + w, y + h, (233, 196, 150))
    ell(x + w - 36, y + 24, 16, 16, (245, 196, 66))
    rect(x, y + h - 22, x + w, y + h, (46, 110, 150))
    ln(x + 18, y + 12, x + 76, y + 26, (176, 42, 30), 3)
    ell(x + 83, y + 26, 7, 6, (176, 42, 30))
    rect(x + 26, y + h - 38, x + w - 26, y + h - 26, (122, 84, 52))
    for px in range(x + 40, x + w - 30, 34):
        rect(px, y + h - 26, px + 6, y + h - 20, (90, 60, 36))
    bx = x + w // 2
    poly([(bx - 30, y + h - 20), (bx + 30, y + h - 20),
          (bx + 20, y + h - 8), (bx - 20, y + h - 8)], (240, 240, 240))
    rect(bx - 3, y + h - 36, bx + 3, y + h - 20, (60, 60, 60))


def scene_hormuz(x, y, w, h):
    """The Strait of Hormuz: tanker in a narrow channel between two shores."""
    rect(x, y, x + w, y + h, (214, 226, 232))
    poly([(x, y), (x + 70, y), (x + 40, y + h), (x, y + h)], (196, 178, 138))
    poly([(x + w, y), (x + w - 70, y), (x + w - 40, y + h),
          (x + w, y + h)], (196, 178, 138))
    poly([(x + 70, y), (x + w - 70, y), (x + w - 40, y + h),
          (x + 40, y + h)], (52, 116, 158))
    tx, ty = x + w // 2 - 85, y + h - 34
    rect(tx, ty, tx + 170, ty + 18, (38, 38, 44))
    for i, col in enumerate(((206, 60, 40), (245, 196, 66), (40, 120, 90))):
        rect(tx + 12 + i * 50, ty - 14, tx + 56 + i * 50, ty, col)
    rect(tx + 150, ty - 22, tx + 166, ty, (240, 240, 240))
    ln(tx - 26, ty + 22, tx + 6, ty + 22, (255, 255, 255), 2)
    ln(tx + 164, ty + 22, tx + 196, ty + 22, (255, 255, 255), 2)


def scene_mine(x, y, w, h):
    """Reko Diq: desert mountains and a mine headframe."""
    rect(x, y, x + w, y + h, (238, 214, 170))
    ell(x + 44, y + 34, 22, 22, (245, 196, 66))
    poly([(x, y + h), (x + 120, y + 26), (x + 250, y + h)], (176, 132, 84))
    poly([(x + 180, y + h), (x + 330, y + 44), (x + w, y + h)],
         (150, 108, 66))
    rect(x, y + h - 26, x + w, y + h, (206, 164, 110))
    hx = x + w - 118
    hy = y + h - 26
    ln(hx, hy, hx + 34, y + 18, (48, 48, 48), 5)
    ln(hx + 68, hy, hx + 34, y + 18, (48, 48, 48), 5)
    ln(hx, hy, hx + 68, hy, (48, 48, 48), 5)
    ln(hx + 12, hy - 26, hx + 56, hy - 26, (48, 48, 48), 4)
    ln(hx + 34, y + 18, hx + 34, y + 34, (48, 48, 48), 4)
    ell_o(hx + 34, y + 34, 12, 12, (48, 48, 48), 4)


def scene_ai(x, y, w, h):
    """Circuit globe: AI and cyber security."""
    rect(x, y, x + w, y + h, BAND_DARK)
    cx, cy = x + w // 2, y + h // 2 + 2
    r = min(30, h // 2 - 6)
    ell_o(cx, cy, r, r, (110, 200, 220), 3)
    ell_o(cx, cy, r, 10, (110, 200, 220), 2)
    ln(cx, cy - r, cx, cy + r, (110, 200, 220), 2)
    nodes = [(x + 30, y + 18), (x + w - 30, y + 22), (x + 24, y + h - 20),
             (x + w - 26, y + h - 24), (x + w // 2, y + 12)]
    for nx, ny in nodes:
        ln(nx, ny, cx, cy, (90, 150, 180), 2)
        ell(nx, ny, 6, 6, (245, 196, 66))
        ell_o(nx, ny, 6, 6, (255, 255, 255), 1)
    ell(cx, cy, 5, 5, (245, 196, 66))


# ---------------------------------------------------------------- stories

LEAD = {
    "kicker": "THE GAMBIA  \u00b7  ELECTION",
    "headline": "Gambia awaits its verdict as Barrow seeks a third term",
    "body": ("Polls closed on Saturday after Gambians voted in a presidential "
             "election with 1.15 million people registered, many dropping a "
             "glass marble into a drum for their candidate. President Adama "
             "Barrow, in office since 2017, is favoured to win a third "
             "five-year term; final results are due tonight."),
    "source": "Reuters",
    "scene": scene_gambia,
}

CARDS = [
    {
        "kicker": "YEMEN  \u00b7  RED SEA",
        "headline": "Saudi coalition vows \u201cdecisive response\u201d after Houthi strikes",
        "body": ("The Saudi-led coalition said on Saturday it had launched a "
                 "decisive military response after a Houthi missile hit a pier "
                 "at Farasan port. Saudi defences intercepted a missile fired "
                 "at Riyadh; nobody was hurt at the port."),
        "source": "Reuters",
        "scene": scene_redsea,
    },
    {
        "kicker": "STRAIT OF HORMUZ  \u00b7  STANDOFF",
        "headline": "UN chief floats Hormuz trade as US confirms pilot safe",
        "body": ("Secretary-General Ant\u00f3nio Guterres said reopening the "
                 "Strait of Hormuz could be traded for Iranian enrichment "
                 "rights as the US blockade continues. US Central Command "
                 "confirmed an F-16 pilot ejected off Oman after his jet "
                 "went down on Friday."),
        "source": "Reuters / US Central Command",
        "scene": scene_hormuz,
    },
    {
        "kicker": "PAKISTAN  \u00b7  HOSTAGES",
        "headline": "Mine hostage standoff enters a fourth day",
        "body": ("Militants who stormed Barrick\u2019s Reko Diq copper mine in "
                 "Balochistan on Thursday are still holding about two dozen "
                 "staff, including two Australians. Five people have been "
                 "killed; a security operation to free the hostages continues."),
        "source": "Associated Press",
        "scene": scene_mine,
    },
    {
        "kicker": "LONDON  \u00b7  SECURITY",
        "headline": "MI6 chief warns AI could bring \u201ccatastrophic\u201d cyber disruption",
        "body": ("Speaking at the Doha Forum on Saturday, MI6 chief Blaise "
                 "Metreweli said artificial intelligence could fuel catastrophic "
                 "risks and broad cyber disruption, urging international "
                 "cooperation and human oversight of the technology."),
        "source": "Reuters",
        "scene": scene_ai,
    },
]

BRIEFS = (
    "ALSO TODAY   \u00b7   Bitcoin below $50,000 for the first time since "
    "2024, to about $41,700 (market reports)   \u00b7   Nvidia delays its "
    "10-Q, flags weak financial controls (Nvidia)   \u00b7   MI6: more than "
    "600,000 Russian soldiers have died in Ukraine (Reuters)   \u00b7   US "
    "payrolls fell by 6,000 in November; unemployment 4.0% (BLS)"
)

DATE_LINE = "Sunday 6 December 2026"


# ---------------------------------------------------------------- drawing

def draw_masthead():
    title = "THE WORLD TODAY"
    tw = text_width(title, 56)
    draw_text((W - tw) / 2, 22, title, 56, INK, bold=True)
    sub = "SUNDAY  6  DECEMBER  2026    \u00b7    THE WORLD IN ONE PAGE"
    sw = text_width(sub, 17)
    draw_text((W - sw) / 2, 92, sub, 17, RED, bold=True)
    rect(MARGIN, 122, W - MARGIN, 126, RULE)
    rect(MARGIN, 130, W - MARGIN, 131, RULE)


def draw_lead(story, box):
    x0, y0, x1, y1 = box
    rect(x0, y0, x1, y1, CARD_BG)
    rect(x0, y0, x1, y0 + 2, RULE)
    rect(x0, y1 - 2, x1, y1, RULE)
    rect(x0, y0, x0 + 2, y1, RULE)
    rect(x1 - 2, y0, x1, y1, RULE)
    iw = 394
    story["scene"](x0, y0, iw, y1 - y0)
    rect(x0 + iw, y0, x0 + iw + 2, y1, RULE)
    tx = x0 + iw + 18
    tw = x1 - tx - 16
    y = y0 + 14
    draw_text(tx, y, story["kicker"], 15, RED, bold=True)
    y += 22
    f_head = fit_size(story["headline"], 34, 26, tw, 2, bold=True)
    y = draw_wrapped(story["headline"], f_head, tx, y, tw, f_head + 4, INK,
                     max_lines=2, bold=True)
    y += 6
    # Body capped at 5 lines so it can never reach the source line.
    f_body = fit_size(story["body"], 15, 13, tw, 5)
    y = draw_wrapped(story["body"], f_body, tx, y, tw, f_body + 3, INK,
                     max_lines=5)
    draw_text(tx, y1 - 28,
              "Source: %s  \u00b7  %s" % (story["source"], DATE_LINE),
              13, MUTED)


def draw_card(story, box):
    x0, y0, x1, y1 = box
    rect(x0, y0, x1, y1, CARD_BG)
    rect(x0, y0, x1, y0 + 2, RULE)
    rect(x0, y1 - 2, x1, y1, RULE)
    rect(x0, y0, x0 + 2, y1, RULE)
    rect(x1 - 2, y0, x1, y1, RULE)
    band_h = 64
    story["scene"](x0, y0, x1 - x0, band_h)
    rect(x0, y0 + band_h, x1, y0 + band_h + 2, RULE)
    tx = x0 + 16
    tw = x1 - tx - 16
    y = y0 + band_h + 8
    draw_text(tx, y, story["kicker"], 12, RED, bold=True)
    y += 20
    f_head = fit_size(story["headline"], 22, 18, tw, 2, bold=True)
    y = draw_wrapped(story["headline"], f_head, tx, y, tw, f_head + 4, INK,
                     max_lines=2, bold=True)
    y += 4
    # Body capped at 5 lines so it can never reach the source line.
    f_body = fit_size(story["body"], 13, 12, tw, 5)
    draw_wrapped(story["body"], f_body, tx, y, tw, f_body + 3, INK,
                 max_lines=5)
    draw_text(tx, y1 - 22,
              "Source: %s  \u00b7  %s" % (story["source"], DATE_LINE),
              12, MUTED)


def draw_briefs(box):
    x0, y0, x1, y1 = box
    rect(x0, y0, x1, y1, BAND_DARK)
    draw_wrapped(BRIEFS, 13, x0 + 16, y0 + 8, x1 - x0 - 32, 16,
                 (240, 240, 235), max_lines=3)


def draw_footer():
    note = ("All stories as reported up to 08:30 UTC, 6 December 2026. "
            "Events are dated as they happened; this edition is dated "
            "Sunday 6 December 2026.")
    size = 11
    nw = text_width(note, size)
    draw_text((W - nw) / 2, 996, note, size, MUTED)


def build():
    fill_rect(0, 0, W, H, PAPER)
    draw_masthead()
    draw_lead(LEAD, (MARGIN, 140, W - MARGIN, 388))

    card_w = (CONTENT - 12) // 2
    positions = [
        (MARGIN, 400, MARGIN + card_w, 652),
        (MARGIN + card_w + 12, 400, W - MARGIN, 652),
        (MARGIN, 664, MARGIN + card_w, 916),
        (MARGIN + card_w + 12, 664, W - MARGIN, 916),
    ]
    for story, box in zip(CARDS[:4], positions):
        draw_card(story, box)

    draw_briefs((MARGIN, 928, W - MARGIN, 988))
    draw_footer()


# ---------------------------------------------------------------- PNG encoder

def _chunk(tag, data):
    out = struct.pack(">I", len(data)) + tag + data
    return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def png_bytes():
    raw = bytearray()
    row_len = W * 3
    for yy in range(H):
        raw.append(0)  # filter: none
        raw += pix[yy * row_len:(yy + 1) * row_len]
    comp = zlib.compress(bytes(raw), 9)
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) +
            _chunk(b"IDAT", comp) + _chunk(b"IEND", b""))


def out_path():
    d = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if d:
        if d.endswith(".png"):
            return d
        return os.path.join(d, "entry.png")
    e = os.environ.get("ENTRY_OUTPUT")
    if e:
        return e
    return "/output/entry.png"


def main():
    build()
    data = png_bytes()
    out = out_path()
    out_dir = os.path.dirname(out)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(out, "wb") as f:
        f.write(data)
    os.chmod(out, 0o644)
    size = os.path.getsize(out)
    print("wrote %s (%dx%d, %d bytes)" % (out, W, H, size))
    assert size <= 1_048_576, "image over 1 MiB gate"
    assert W <= 1024 and H <= 1024, "image over 1024x1024 gate"


if __name__ == "__main__":
    main()
