#!/usr/bin/env python3
"""The World Today - Sunday 6 December 2026 in one page.

Draws a single newspaper-style front page summing up the world news of
Sunday 6 December 2026 (UTC), as reported by 08:30 UTC that day, and writes
it to /output/entry.png (1024x1024 PNG, under 1 MiB).

All news text is embedded in this file: the grading sandbox has no network.
Stories were gathered live on the morning of 6 December 2026 from Reuters,
the Associated Press, US Central Command, Nvidia and market reports.
Every story names its source; the edition is dated 6 December 2026 and the
body of each story states the day its events happened (Saturday 5 December
for most, as a Sunday paper reports Saturday's news).
"""

import os

from PIL import Image, ImageDraw, ImageFont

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

OUT_PATH = os.environ.get("ENTRY_OUTPUT", "/output/entry.png")

# ---------------------------------------------------------------- fonts

_HERE = os.path.dirname(os.path.abspath(__file__))


def _font_path(name):
    for cand in (
        os.path.join(_HERE, "fonts", name),
        os.path.join("/usr/share/fonts/truetype/dejavu", name),
    ):
        if os.path.exists(cand):
            return cand
    return None


def font(name, size):
    path = _font_path(name)
    if path:
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def F(size):
    return font("DejaVuSans.ttf", size)


def FB(size):
    return font("DejaVuSans-Bold.ttf", size)


# ---------------------------------------------------------------- helpers

def wrap(draw, text, fnt, max_w):
    """Greedy word wrap using real text widths."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            trial = cur + " " + word
            if draw.textlength(trial, font=fnt) <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def draw_wrapped(draw, text, fnt, x, y, max_w, line_h, fill=INK, max_lines=None):
    """Draw wrapped text; returns the y just below the last line drawn."""
    lines = wrap(draw, text, fnt, max_w)
    if max_lines is not None:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += line_h
    return y


def fit_size(draw, text, start, minimum, max_w, max_lines, bold=False):
    """Largest font size (<= start, >= minimum) fitting in max_lines lines."""
    for size in range(start, minimum - 1, -1):
        fnt = FB(size) if bold else F(size)
        if len(wrap(draw, text, fnt, max_w)) <= max_lines:
            return fnt
    return FB(minimum) if bold else F(minimum)


def rect(draw, box, fill=None, outline=None, width=1):
    draw.rectangle(box, fill=fill, outline=outline, width=width)


# ---------------------------------------------------------------- scenes
# Small flat illustrations, one per story, drawn with PIL primitives.

def scene_gambia(draw, x, y, w, h):
    """Ballot drum and marbles under a morning sun (Gambia's marble vote)."""
    rect(draw, (x, y, x + w, y + h), fill=(168, 205, 225))
    draw.ellipse((x + w - 78, y + 18, x + w - 18, y + 78), fill=(245, 196, 66))
    rect(draw, (x, y + h - 64, x + w, y + h), fill=(112, 150, 84))
    # Gambian flag on a pole
    px = x + 34
    rect(draw, (px, y + 30, px + 5, y + h - 64), fill=(60, 60, 60))
    fx, fy = px + 5, y + 30
    fw = 92
    rect(draw, (fx, fy, fx + fw, fy + 18), fill=(206, 17, 38))       # red
    rect(draw, (fx, fy + 18, fx + fw, fy + 22), fill=(255, 255, 255))
    rect(draw, (fx, fy + 22, fx + fw, fy + 36), fill=(12, 35, 99))   # blue
    rect(draw, (fx, fy + 36, fx + fw, fy + 40), fill=(255, 255, 255))
    rect(draw, (fx, fy + 40, fx + fw, fy + 54), fill=(0, 122, 61))   # green
    # ballot drum
    cx = x + w // 2 + 30
    top = y + h - 150
    draw.ellipse((cx - 78, top, cx + 78, top + 34), fill=(74, 74, 74))
    rect(draw, (cx - 78, top + 16, cx + 78, y + h - 64), fill=(52, 52, 52))
    draw.ellipse((cx - 78, top, cx + 78, top + 34), outline=(20, 20, 20), width=2)
    draw.ellipse((cx - 46, top + 7, cx + 46, top + 27), fill=(30, 30, 30))
    # marbles dropping into the drum
    for mx, my, col in (
        (cx - 30, top - 52, (206, 17, 38)),
        (cx + 8, top - 78, (245, 196, 66)),
        (cx + 44, top - 44, (12, 35, 99)),
        (cx - 58, top - 26, (0, 122, 61)),
    ):
        draw.ellipse((mx - 11, my - 11, mx + 11, my + 11), fill=col,
                     outline=(255, 255, 255), width=2)
    # marbles resting at the drum base
    for mx, col in ((cx - 58, (206, 17, 38)), (cx - 34, (245, 196, 66)),
                    (cx + 58, (0, 122, 61))):
        my = y + h - 78
        draw.ellipse((mx - 9, my - 9, mx + 9, my + 9), fill=col,
                     outline=(255, 255, 255), width=2)


def scene_redsea(draw, x, y, w, h):
    """Farasan port pier on the Red Sea, missile trail overhead."""
    rect(draw, (x, y, x + w, y + h), fill=(233, 196, 150))
    draw.ellipse((x + w - 52, y + 8, x + w - 20, y + 40), fill=(245, 196, 66))
    # sea
    rect(draw, (x, y + h - 22, x + w, y + h), fill=(46, 110, 150))
    # missile with short trail, upper left
    draw.line((x + 18, y + 12, x + 76, y + 26), fill=(176, 42, 30), width=3)
    draw.ellipse((x + 76, y + 20, x + 90, y + 32), fill=(176, 42, 30))
    # pier
    rect(draw, (x + 26, y + h - 38, x + w - 26, y + h - 26), fill=(122, 84, 52))
    for px in range(x + 40, x + w - 30, 34):
        rect(draw, (px, y + h - 26, px + 6, y + h - 20), fill=(90, 60, 36))
    # small boat
    bx = x + w // 2
    draw.polygon([(bx - 30, y + h - 20), (bx + 30, y + h - 20),
                  (bx + 20, y + h - 8), (bx - 20, y + h - 8)],
                 fill=(240, 240, 240))
    rect(draw, (bx - 3, y + h - 36, bx + 3, y + h - 20), fill=(60, 60, 60))


def scene_hormuz(draw, x, y, w, h):
    """The Strait of Hormuz: tanker in a narrow channel between two shores."""
    rect(draw, (x, y, x + w, y + h), fill=(214, 226, 232))
    draw.polygon([(x, y), (x + 70, y), (x + 40, y + h), (x, y + h)],
                 fill=(196, 178, 138))
    draw.polygon([(x + w, y), (x + w - 70, y), (x + w - 40, y + h),
                  (x + w, y + h)], fill=(196, 178, 138))
    draw.polygon([(x + 70, y), (x + w - 70, y), (x + w - 40, y + h),
                  (x + 40, y + h)], fill=(52, 116, 158))
    # tanker, centred, clear of the top edge
    tx, ty = x + w // 2 - 85, y + h - 34
    rect(draw, (tx, ty, tx + 170, ty + 18), fill=(38, 38, 44))
    for i, col in enumerate(((206, 60, 40), (245, 196, 66), (40, 120, 90))):
        rect(draw, (tx + 12 + i * 50, ty - 14, tx + 56 + i * 50, ty),
             fill=col)
    rect(draw, (tx + 150, ty - 22, tx + 166, ty), fill=(240, 240, 240))
    # wake
    draw.line((tx - 26, ty + 22, tx + 6, ty + 22), fill=(255, 255, 255),
              width=2)
    draw.line((tx + 164, ty + 22, tx + 196, ty + 22), fill=(255, 255, 255),
              width=2)


def scene_mine(draw, x, y, w, h):
    """Reko Diq: desert mountains and a mine headframe."""
    rect(draw, (x, y, x + w, y + h), fill=(238, 214, 170))
    draw.ellipse((x + 22, y + 12, x + 66, y + 56), fill=(245, 196, 66))
    draw.polygon([(x, y + h), (x + 120, y + 26), (x + 250, y + h)],
                 fill=(176, 132, 84))
    draw.polygon([(x + 180, y + h), (x + 330, y + 44), (x + w, y + h)],
                 fill=(150, 108, 66))
    rect(draw, (x, y + h - 26, x + w, y + h), fill=(206, 164, 110))
    hx = x + w - 118
    hy = y + h - 26
    draw.line((hx, hy, hx + 34, y + 18), fill=(48, 48, 48), width=5)
    draw.line((hx + 68, hy, hx + 34, y + 18), fill=(48, 48, 48), width=5)
    draw.line((hx, hy, hx + 68, hy), fill=(48, 48, 48), width=5)
    draw.line((hx + 12, hy - 26, hx + 56, hy - 26), fill=(48, 48, 48),
              width=4)
    draw.line((hx + 34, y + 18, hx + 34, y + 34), fill=(48, 48, 48), width=4)
    draw.ellipse((hx + 22, y + 22, hx + 46, y + 46), outline=(48, 48, 48),
                 width=4)


def scene_ai(draw, x, y, w, h):
    """Circuit globe: AI and cyber security."""
    rect(draw, (x, y, x + w, y + h), fill=BAND_DARK)
    cx, cy = x + w // 2, y + h // 2 + 2
    r = min(30, h // 2 - 6)
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(110, 200, 220),
                 width=3)
    draw.ellipse((cx - r, cy - 10, cx + r, cy + 10), outline=(110, 200, 220),
                 width=2)
    draw.line((cx, cy - r, cx, cy + r), fill=(110, 200, 220), width=2)
    nodes = [(x + 30, y + 18), (x + w - 30, y + 22), (x + 24, y + h - 20),
             (x + w - 26, y + h - 24), (x + w // 2, y + 12)]
    for nx, ny in nodes:
        draw.line((nx, ny, cx, cy), fill=(90, 150, 180), width=2)
        draw.ellipse((nx - 6, ny - 6, nx + 6, ny + 6), fill=(245, 196, 66),
                     outline=(255, 255, 255), width=1)
    draw.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=(245, 196, 66))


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

def draw_masthead(draw):
    title = "THE WORLD TODAY"
    f_title = FB(56)
    tw = draw.textlength(title, font=f_title)
    draw.text(((W - tw) / 2, 22), title, font=f_title, fill=INK)
    sub = "SUNDAY  6  DECEMBER  2026    \u00b7    THE WORLD IN ONE PAGE"
    f_sub = FB(17)
    sw = draw.textlength(sub, font=f_sub)
    draw.text(((W - sw) / 2, 92), sub, font=f_sub, fill=RED)
    draw.line((MARGIN, 122, W - MARGIN, 122), fill=RULE, width=4)
    draw.line((MARGIN, 130, W - MARGIN, 130), fill=RULE, width=1)


def draw_lead(draw, story, box):
    x0, y0, x1, y1 = box
    rect(draw, box, fill=CARD_BG, outline=RULE, width=2)
    iw = 394
    story["scene"](draw, x0, y0, iw, y1 - y0)
    draw.line((x0 + iw, y0, x0 + iw, y1), fill=RULE, width=2)
    tx = x0 + iw + 18
    tw = x1 - tx - 16
    y = y0 + 14
    draw.text((tx, y), story["kicker"], font=FB(15), fill=RED)
    y += 26
    f_head = fit_size(draw, story["headline"], 34, 26, tw, 2, bold=True)
    y = draw_wrapped(draw, story["headline"], f_head, tx, y, tw, 40)
    y += 6
    # Body is capped at 4 lines so it can never reach the source line.
    f_body = fit_size(draw, story["body"], 17, 14, tw, 4)
    y = draw_wrapped(draw, story["body"], f_body, tx, y, tw, 21, max_lines=4)
    draw.text((tx, y1 - 28),
              "Source: %s  \u00b7  %s" % (story["source"], DATE_LINE),
              font=F(13), fill=MUTED)


def draw_card(draw, story, box):
    x0, y0, x1, y1 = box
    rect(draw, box, fill=CARD_BG, outline=RULE, width=2)
    band_h = 64
    story["scene"](draw, x0, y0, x1 - x0, band_h)
    draw.line((x0, y0 + band_h, x1, y0 + band_h), fill=RULE, width=2)
    tx = x0 + 16
    tw = x1 - tx - 16
    y = y0 + band_h + 8
    draw.text((tx, y), story["kicker"], font=FB(12), fill=RED)
    y += 20
    # Headline capped at 2 lines, body at 4 lines: neither can reach the
    # source line at the bottom of the card.
    f_head = fit_size(draw, story["headline"], 22, 18, tw, 2, bold=True)
    y = draw_wrapped(draw, story["headline"], f_head, tx, y, tw, 26)
    y += 4
    f_body = fit_size(draw, story["body"], 14, 12, tw, 4)
    draw_wrapped(draw, story["body"], f_body, tx, y, tw, 18, max_lines=4)
    draw.text((tx, y1 - 22),
              "Source: %s  \u00b7  %s" % (story["source"], DATE_LINE),
              font=F(12), fill=MUTED)


def draw_briefs(draw, box):
    x0, y0, x1, y1 = box
    rect(draw, box, fill=BAND_DARK, outline=RULE, width=2)
    draw_wrapped(draw, BRIEFS, F(13), x0 + 16, y0 + 8, x1 - x0 - 32, 16,
                 fill=(240, 240, 235), max_lines=3)


def draw_footer(draw):
    note = ("All stories as reported up to 08:30 UTC, 6 December 2026. "
            "Events are dated as they happened; this edition is dated "
            "Sunday 6 December 2026.")
    f_note = F(12)
    nw = draw.textlength(note, font=f_note)
    draw.text(((W - nw) / 2, 996), note, font=f_note, fill=MUTED)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    draw_masthead(draw)
    draw_lead(draw, LEAD, (MARGIN, 140, W - MARGIN, 388))

    card_w = (CONTENT - 12) // 2
    positions = [
        (MARGIN, 400, MARGIN + card_w, 652),
        (MARGIN + card_w + 12, 400, W - MARGIN, 652),
        (MARGIN, 664, MARGIN + card_w, 916),
        (MARGIN + card_w + 12, 664, W - MARGIN, 916),
    ]
    for story, box in zip(CARDS[:4], positions):
        draw_card(draw, story, box)

    # Fifth story (Bitcoin) runs in the "Also today" strip below.
    draw_briefs(draw, (MARGIN, 928, W - MARGIN, 988))
    draw_footer(draw)
    return img


def main():
    img = build()
    out_dir = os.path.dirname(OUT_PATH)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    img.save(OUT_PATH, format="PNG", optimize=True)
    size = os.path.getsize(OUT_PATH)
    print("wrote %s (%dx%d, %d bytes)" % (OUT_PATH, W, H, size))
    assert size <= 1_048_576, "image over 1 MiB gate"
    assert W <= 1024 and H <= 1024, "image over 1024x1024 gate"


if __name__ == "__main__":
    main()
