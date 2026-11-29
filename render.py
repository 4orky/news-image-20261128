#!/usr/bin/env python3
"""Draw the one-page newspaper front page for Saturday 28 November 2026.

Run once at build time with Pillow; the PNG it writes is then frozen
as entry.png and main.py only ever copies that frozen file.
"""

import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

PAGE = 1024
EDGE = 40
RIGHT = PAGE - EDGE
PAPER = (247, 243, 233)
INK = (26, 24, 20)
FADED = (92, 86, 74)
ACCENT = (164, 32, 28)
RULE = (60, 56, 48)
SKY = (198, 214, 222)
HILL_FAR = (148, 158, 148)
HILL_NEAR = (104, 116, 100)
SMOKE = (120, 116, 110)

FONT_DIRS = (
    "/usr/share/fonts/truetype/noto",
    "/usr/share/fonts/truetype/dejavu",
)
SERIF_CANDIDATES = {
    ("bold", False): ("NotoSerif-Bold.ttf", "DejaVuSerif-Bold.ttf"),
    ("regular", False): ("NotoSerif-Regular.ttf", "DejaVuSerif.ttf"),
    ("regular", True): ("NotoSerif-Italic.ttf", "DejaVuSerif-Oblique.ttf"),
}
SANS_CANDIDATES = {
    ("bold", False): ("NotoSans-Bold.ttf", "DejaVuSans-Bold.ttf"),
    ("regular", False): ("NotoSans-Regular.ttf", "DejaVuSans.ttf"),
}


def locate_file(names):
    """Search the known font folders for the first name that exists."""
    for folder in FONT_DIRS:
        for name in names:
            candidate = os.path.join(folder, name)
            if os.path.isfile(candidate):
                return candidate
    return None


def get_font(size, serif=True, bold=False, italic=False):
    """Load a serif or sans font with a graceful fallback chain."""
    table = SERIF_CANDIDATES if serif else SANS_CANDIDATES
    key = ("bold" if bold else "regular", italic)
    path = locate_file(table.get(key, table[("regular", False)]))
    if path is None:
        path = locate_file(table[("regular", False)])
    if path is None:
        return ImageFont.load_default()
    return ImageFont.truetype(path, size)


def wrap_to_width(draw, text, font, max_width):
    """Fold text into lines that fit max_width, measured in pixels."""
    lines = []
    for paragraph in text.split("\n"):
        current = ""
        for word in paragraph.split():
            trial = f"{current} {word}".strip()
            if draw.textlength(trial, font=font) <= max_width:
                current = trial
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
    return lines


def draw_centered(draw, y, text, font, fill=INK):
    """Draw one line of text centred on the page; return its height."""
    width = draw.textlength(text, font=font)
    draw.text(((PAGE - width) / 2, y), text, font=font, fill=fill)
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[3] - bbox[1]


def draw_block(draw, x, y, text, font, width, fill=INK, leading=1.25):
    """Draw wrapped text at x/y and return the y just below it."""
    line_height = int(font.size * leading)
    for line in wrap_to_width(draw, text, font, width):
        draw.text((x, y), line, font=font, fill=fill)
        y += line_height
    return y


def frame_page(draw):
    """Outer thick rule plus a thinner inner rule, like old broadsheets."""
    draw.rectangle([14, 14, PAGE - 14, PAGE - 14], outline=INK, width=4)
    draw.rectangle([22, 22, PAGE - 22, PAGE - 22], outline=INK, width=1)


def masthead(draw):
    """Newspaper nameplate block; returns the y below its rule."""
    y = EDGE + 6
    small = get_font(17, serif=False, bold=True)
    y += draw_centered(draw, y, "ONE DAY \u2022 ONE PAGE \u2022 THE WORLD", small, FADED) + 10
    title = get_font(74, bold=True)
    y += draw_centered(draw, y, "THE WORLD TODAY", title) + 8
    date_font = get_font(24, serif=False, bold=True)
    y += draw_centered(draw, y, "SATURDAY, 28 NOVEMBER 2026", date_font, ACCENT) + 8
    sub = get_font(21, italic=True)
    y += draw_centered(draw, y, "The day's world news, summed up in one page", sub, FADED) + 12
    draw.line([EDGE, y, RIGHT, y], fill=RULE, width=2)
    return y + 14


def lead_scene(draw, box):
    """Small framed picture for the lead story: hills, a house, smoke."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=SKY, outline=INK, width=2)
    draw.polygon([(x0, y1 - 90), (x0 + 120, y0 + 60), (x0 + 240, y1 - 90)], fill=HILL_FAR)
    draw.polygon([(x0 + 150, y1 - 70), (x0 + 280, y0 + 84), (x1, y1 - 70)], fill=HILL_NEAR)
    house_x, house_y = x0 + 56, y1 - 78
    draw.rectangle([house_x, house_y, house_x + 74, house_y + 46], fill=(232, 224, 200), outline=INK, width=2)
    draw.polygon([(house_x - 6, house_y), (house_x + 37, house_y - 26), (house_x + 80, house_y)], fill=ACCENT)
    draw.rectangle([house_x + 28, house_y + 18, house_x + 46, house_y + 46], fill=INK)
    for cx, cy, r in ((x0 + 210, y0 + 52, 30), (x0 + 262, y0 + 40, 40)):
        draw.ellipse([cx - r, cy - r // 2, cx + r, cy + r // 2], fill=SMOKE)
    draw.rectangle([x0, y1 - 26, x1, y1], fill=(238, 233, 220), outline=INK, width=1)
    caption = get_font(14, serif=False)
    draw.text((x0 + 8, y1 - 21), "Asadabad, Kunar province", font=caption, fill=FADED)


def lead_story(draw, top):
    """Headline block: text on the left, the framed scene on the right."""
    text_width = 560
    kicker = get_font(16, serif=False, bold=True)
    draw.text((EDGE, top), "AFGHANISTAN \u2022 KUNAR", font=kicker, fill=ACCENT)
    headline = get_font(41, bold=True)
    y = draw_block(draw, EDGE, top + 26,
                   "Blast beside a school in Kunar kills seven pupils, injures 97",
                   headline, text_width, leading=1.12)
    body = get_font(20)
    y = draw_block(draw, EDGE, y + 8,
                   "An explosives depot next to a middle school in Asadabad "
                   "blows up; officials blame negligence.",
                   body, text_width)
    note = get_font(17, italic=True)
    draw_block(draw, EDGE, y + 8,
               "Seven children dead, about 97 hurt; the toll may rise.",
               note, text_width, fill=FADED)
    lead_scene(draw, (640, top + 4, RIGHT, top + 218))
    bottom = top + 228
    draw.line([EDGE, bottom, RIGHT, bottom], fill=RULE, width=1)
    return bottom + 14


def icon_ballot(draw, box):
    """A ballot box with a paper slip going into the slot."""
    x0, y0, x1, y1 = box
    draw.rectangle([x0 + 30, y0 + 44, x1 - 30, y1 - 10], outline=INK, width=3)
    draw.rectangle([x0 + 52, y0 + 8, x0 + 118, y0 + 52], fill=PAPER, outline=INK, width=2)
    draw.line([x0 + 64, y0 + 30, x0 + 76, y0 + 42], fill=ACCENT, width=3)
    draw.line([x0 + 76, y0 + 42, x0 + 104, y0 + 14], fill=ACCENT, width=3)
    draw.line([x0 + 62, y0 + 24, x0 + 108, y0 + 24], fill=FADED, width=2)
    draw.line([x0 + 44, y0 + 56, x1 - 44, y0 + 56], fill=INK, width=4)


def icon_parliament(draw, box):
    """A small parliament: pediment, columns and steps."""
    x0, y0, x1, y1 = box
    mid = (x0 + x1) // 2
    draw.polygon([(x0 + 16, y0 + 34), (mid, y0 + 6), (x1 - 16, y0 + 34)], outline=INK, width=3)
    draw.line([x0 + 16, y0 + 42, x1 - 16, y0 + 42], fill=INK, width=3)
    for offset in (-56, -28, 0, 28, 56):
        draw.line([mid + offset, y0 + 50, mid + offset, y1 - 26], fill=INK, width=4)
    draw.line([x0 + 16, y1 - 20, x1 - 16, y1 - 20], fill=INK, width=3)
    draw.line([x0 + 10, y1 - 10, x1 - 10, y1 - 10], fill=INK, width=3)


def icon_drone(draw, box):
    """A quadcopter seen from the front: body, arms and four rotors."""
    x0, y0, x1, y1 = box
    mid_x, mid_y = (x0 + x1) // 2, (y0 + y1) // 2
    for dx, dy in ((-58, -22), (58, -22), (-58, 22), (58, 22)):
        draw.line([mid_x, mid_y, mid_x + dx, mid_y + dy], fill=INK, width=3)
        draw.ellipse([mid_x + dx - 17, mid_y + dy - 6, mid_x + dx + 17, mid_y + dy + 6], outline=INK, width=2)
    draw.rectangle([mid_x - 20, mid_y - 12, mid_x + 20, mid_y + 12], outline=INK, width=3)
    draw.ellipse([mid_x - 5, mid_y - 5, mid_x + 5, mid_y + 5], fill=ACCENT)


ICONS = {"ballot": icon_ballot, "parliament": icon_parliament, "drone": icon_drone}

COLUMNS = (
    (40, "POLITICS \u2022 TAIWAN", "Taiwan votes as China sends warplanes",
     "Local elections in 22 cities and counties; 33 warplanes and 8 warships circle the island.",
     "ballot"),
    (362, "AUSTRALIA \u2022 VICTORIA", "Labor loses Victoria after 12 years",
     "Liberal Jess Wilson to become the state's first popularly elected female premier.",
     "parliament"),
    (690, "WAR \u2022 UKRAINE", "Russia says it downed 1,246 drones",
     "Kyiv proposes a Black Sea ceasefire to let food exports flow; Moscow has not replied.",
     "drone"),
)


def three_columns(draw, top):
    """Three equal story columns, each with its own tall icon frame."""
    col_width = 294
    kicker_font = get_font(14, serif=False, bold=True)
    head_font = get_font(23, bold=True)
    body_font = get_font(16)
    bottom = top
    for x, kicker, headline, body, icon_name in COLUMNS:
        draw.text((x, top), kicker, font=kicker_font, fill=ACCENT)
        icon_box = (x, top + 24, x + col_width, top + 104)
        draw.rectangle(icon_box, outline=RULE, width=1)
        ICONS[icon_name](draw, icon_box)
        y = draw_block(draw, x, top + 114, headline, head_font, col_width, leading=1.15)
        y = draw_block(draw, x, y + 6, body, body_font, col_width)
        bottom = max(bottom, y)
    draw.line([EDGE, bottom + 8, RIGHT, bottom + 8], fill=RULE, width=1)
    return bottom + 22


BRIEFS = (
    ("MIDDLE EAST \u2022 GULF", "Missile over Riyadh destroyed",
     "Saudi defences down a Houthi cruise missile; US forces disable a ship breaching the Iran blockade."),
    ("EUROPE \u2022 SPAIN", "Spain votes Sunday in snap election",
     "Final polls put the conservatives ahead of PM Sanchez's Socialists, with Vox third."),
    ("UNITED STATES", "Bank seized in biggest failure since 2024",
     "United Fidelity Bank is seized by regulators; the first big US bank failure in two years."),
)


def briefs_row(draw, top):
    """Three short items in a row, text only, no pictures."""
    col_width = 294
    xs = (40, 362, 690)
    kicker_font = get_font(14, serif=False, bold=True)
    head_font = get_font(20, bold=True)
    body_font = get_font(15)
    bottom = top
    for x, (kicker, headline, body) in zip(xs, BRIEFS):
        draw.text((x, top), kicker, font=kicker_font, fill=ACCENT)
        y = draw_block(draw, x, top + 22, headline, head_font, col_width, leading=1.15)
        y = draw_block(draw, x, y + 5, body, body_font, col_width)
        bottom = max(bottom, y)
    return bottom + 16


def ticker(draw, top):
    """Footer strip carrying the smaller stories of the day."""
    draw.line([EDGE, top, RIGHT, top], fill=RULE, width=2)
    parts = [
        "Israeli strike kills two MSF staff in Gaza",
        "Germany passes a record 556bn euro budget",
        "Kenyan cult leader found guilty on 123 counts of manslaughter",
    ]
    line = "ALSO TODAY: " + " \u00b7 ".join(parts)
    font = get_font(16, serif=False, bold=True)
    draw_block(draw, EDGE, top + 12, line, font, RIGHT - EDGE, fill=INK, leading=1.3)


def build_page():
    """Assemble the whole front page top to bottom and save it."""
    image = Image.new("RGB", (PAGE, PAGE), PAPER)
    draw = ImageDraw.Draw(image)
    frame_page(draw)
    y = masthead(draw)
    y = lead_story(draw, y)
    y = three_columns(draw, y)
    y = briefs_row(draw, y)
    ticker(draw, y)
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    image.save(out_path, format="PNG")
    print(f"drew {out_path} ({PAGE}x{PAGE})")
    return out_path


if __name__ == "__main__":
    build_page()
