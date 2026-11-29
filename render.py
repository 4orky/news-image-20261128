# Paint the Saturday 28 November 2026 front page at build time.
#
# This module draws the newspaper sheet with Pillow only. It is the
# build-time painter: the picture it produces is reviewed, and once a
# version is chosen it is frozen as "entry.png". "main.py" then ships
# that frozen file; this module is not part of the shipped run.
#
# Layout, top to bottom, on a 1024 by 1024 sheet:
#
# * a masthead with the paper name, the date line and the edition mark;
# * one large lead story with a drawn illustration panel;
# * three illustrated columns in the middle band;
# * three short briefs in a row;
# * a single-line ticker along the foot.
#
# All headlines and captions are paraphrased here in the painter's own
# words from the day's wire facts. Nothing is fetched from the network
# and nothing is read from disk except the fonts Pillow ships with.

from PIL import Image, ImageDraw, ImageFont

SHEET = 1024
MARGIN = 34
GUTTER = 18

PAPER = (250, 246, 236)
INK = (24, 24, 22)
SOFT_INK = (74, 70, 64)
RULE = (178, 170, 156)
ACCENT = (158, 28, 24)
SKY = (168, 196, 214)
SAND = (224, 200, 148)
LEAF = (96, 128, 84)
SLATE = (88, 102, 118)
CREAM = (238, 228, 204)


def _font(size, bold=False):
    """Pick a bundled TrueType face at the requested size."""
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    try:
        return ImageFont.truetype(name, size)
    except OSError:
        return ImageFont.load_default()


def _wrap(draw, text, font, width):
    """Split *text* into lines that fit *width* pixels."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        current = ""
        for word in words:
            trial = word if not current else current + " " + word
            if draw.textlength(trial, font=font) <= width:
                current = trial
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


def _para(draw, x, y, text, font, width, leading, fill=INK):
    """Draw a wrapped paragraph; return the y below its last line."""
    for row in _wrap(draw, text, font, width):
        draw.text((x, y), row, font=font, fill=fill)
        y += leading
    return y


def _headline(draw, x, y, text, size, width, fill=INK):
    """Draw a bold wrapped headline; return the y below it."""
    font = _font(size, bold=True)
    return _para(draw, x, y, text, font, width, int(size * 1.18), fill)


def _rule(draw, x0, y, x1, weight=2):
    draw.line([(x0, y), (x1, y)], fill=RULE, width=weight)


def _kicker(draw, x, y, text):
    font = _font(15, bold=True)
    draw.text((x, y), text.upper(), font=font, fill=ACCENT)
    return y + 22


def _masthead(draw):
    """Nameplate, date line and edition mark across the top."""
    top = 26
    draw.text((MARGIN, top), "THE WORLD TODAY", font=_font(64, bold=True), fill=INK)
    right = "SATURDAY EDITION"
    draw.text(
        (SHEET - MARGIN - draw.textlength(right, font=_font(17, bold=True)), top + 8),
        right,
        font=_font(17, bold=True),
        fill=ACCENT,
    )
    date_line = "Saturday, 28 November 2026  ·  World news in one page  ·  No. 332"
    draw.text((MARGIN, top + 74), date_line, font=_font(18), fill=SOFT_INK)
    _rule(draw, MARGIN, top + 104, SHEET - MARGIN, 4)
    _rule(draw, MARGIN, top + 110, SHEET - MARGIN, 1)
    return top + 124


def _lead_art(draw, x, y, w, h):
    """Drawn scene for the lead: hills, a schoolhouse and a dust plume."""
    draw.rectangle([x, y, x + w, y + h], fill=SKY)
    draw.ellipse([x + w - 110, y + 18, x + w - 30, y + 98], fill=(244, 226, 160))
    draw.polygon(
        [(x, y + h), (x + int(w * 0.28), y + int(h * 0.42)), (x + int(w * 0.55), y + h)],
        fill=(122, 138, 122),
    )
    draw.polygon(
        [(x + int(w * 0.42), y + h), (x + int(w * 0.68), y + int(h * 0.30)), (x + w, y + h)],
        fill=(98, 116, 100),
    )
    draw.rectangle([x + int(w * 0.30), y + int(h * 0.58), x + int(w * 0.62), y + h], fill=(196, 168, 128))
    draw.polygon(
        [
            (x + int(w * 0.27), y + int(h * 0.58)),
            (x + int(w * 0.46), y + int(h * 0.40)),
            (x + int(w * 0.65), y + int(h * 0.58)),
        ],
        fill=(146, 58, 48),
    )
    for i in range(3):
        bx = x + int(w * 0.35) + i * int(w * 0.08)
        draw.rectangle([bx, y + int(h * 0.68), bx + 16, y + int(h * 0.84)], fill=(52, 52, 48))
    for cx, cy, r in ((0.72, 0.30, 46), (0.80, 0.22, 34), (0.64, 0.22, 26)):
        px, py = x + int(w * cx), y + int(h * cy)
        draw.ellipse([px - r, py - r, px + r, py + r], fill=(226, 214, 196))
    draw.text((x + 12, y + h - 30), "KUNAR PROVINCE, AFGHANISTAN", font=_font(14, bold=True), fill=(255, 255, 255))
    return y + h


def _lead_story(draw, y):
    """The day's biggest story, spanning the full width."""
    y = _kicker(draw, MARGIN, y, "Lead story — Afghanistan")
    y = _headline(
        draw,
        MARGIN,
        y,
        "Blast beside a school in Kunar kills seven pupils and wounds about ninety-seven",
        40,
        SHEET - 2 * MARGIN,
    )
    y += 6
    art_h = 250
    _lead_art(draw, MARGIN, y, SHEET - 2 * MARGIN, art_h)
    y += art_h + 12
    y = _para(
        draw,
        MARGIN,
        y,
        "The explosion went off next to a school in the eastern province, "
        "killing seven children and injuring roughly ninety-seven people, "
        "in one of the deadliest attacks on a classroom in the country this year. "
        "Rescue teams carried the wounded to nearby clinics as families gathered "
        "outside the gates waiting for news.",
        _font(19),
        SHEET - 2 * MARGIN,
        26,
    )
    y += 8
    _rule(draw, MARGIN, y, SHEET - MARGIN, 2)
    return y + 14


def _mini_art(draw, x, y, w, h, kind):
    """Small drawn panel for a middle column."""
    if kind == "strait":
        draw.rectangle([x, y, x + w, y + h], fill=(150, 178, 198))
        draw.rectangle([x, y + int(h * 0.55), x + w, y + h], fill=(58, 92, 118))
        for i in range(3):
            jx = x + 24 + i * 52
            draw.polygon([(jx, y + 34), (jx + 26, y + 34), (jx + 13, y + 62)], fill=(40, 44, 48))
        for i in range(2):
            sx = x + 30 + i * 90
            draw.rectangle([sx, y + int(h * 0.62), sx + 54, y + int(h * 0.78)], fill=(220, 220, 214))
    elif kind == "ballot":
        draw.rectangle([x, y, x + w, y + h], fill=(214, 196, 158))
        draw.rectangle([x + 28, y + 26, x + w - 28, y + h - 26], fill=(250, 246, 236))
        draw.line([(x + 48, y + 58), (x + 74, y + 86), (x + 118, y + 40)], fill=ACCENT, width=7)
        draw.rectangle([x + 48, y + int(h * 0.62), x + w - 48, y + int(h * 0.62) + 8], fill=RULE)
    elif kind == "sea":
        draw.rectangle([x, y, x + w, y + h], fill=(148, 168, 158))
        draw.rectangle([x + 20, y + int(h * 0.52), x + w - 20, y + h - 18], fill=(70, 84, 78))
        for i in range(4):
            dx = x + 34 + i * 56
            draw.line([(dx, y + int(h * 0.52)), (dx + 26, y + 26)], fill=(240, 236, 222), width=3)
    return y + h


def _column(draw, x, y, w, kicker, head, body, art):
    """One illustrated middle column."""
    y = _kicker(draw, x, y, kicker)
    y = _headline(draw, x, y, head, 23, w)
    y += 4
    _mini_art(draw, x, y, w, 118, art)
    y += 118 + 10
    y = _para(draw, x, y, body, _font(16), w, 22)
    return y


def _middle_band(draw, y):
    """Three columns: Taiwan, Victoria, and the Black Sea."""
    col_w = (SHEET - 2 * MARGIN - 2 * GUTTER) // 3
    starts = [
        MARGIN,
        MARGIN + col_w + GUTTER,
        MARGIN + 2 * (col_w + GUTTER),
    ]
    ends = []
    ends.append(
        _column(
            draw,
            starts[0],
            y,
            col_w,
            "Taiwan votes",
            "Island goes to the polls as 33 jets and eight warships circle",
            "Voters in Taiwan cast ballots in local elections while "
            "thirty-three Chinese military aircraft and eight naval vessels "
            "were tracked operating around the island, keeping cross-strait "
            "tension in the background of polling day.",
            "strait",
        )
    )
    ends.append(
        _column(
            draw,
            starts[1],
            y,
            col_w,
            "Victoria turns",
            "After twelve years in power, Labor loses and Wilson makes history",
            "Victoria's Labor government fell after twelve years in office. "
            "Liberal leader Jess Wilson is set to become the state's first "
            "woman elected premier, ending one of Australia's longest runs "
            "of single-party rule.",
            "ballot",
        )
    )
    ends.append(
        _column(
            draw,
            starts[2],
            y,
            col_w,
            "War in Ukraine",
            "Moscow claims 1,246 drones downed in a night; Kyiv floats a sea truce",
            "Russia said its defences shot down 1,246 Ukrainian drones "
            "overnight, while Kyiv proposed a pause in fighting in the "
            "Black Sea to keep grain exports moving.",
            "sea",
        )
    )
    y = max(ends) + 10
    _rule(draw, MARGIN, y, SHEET - MARGIN, 2)
    return y + 14


def _briefs(draw, y):
    """Three short items in a row."""
    y = _kicker(draw, MARGIN, y, "In brief")
    col_w = (SHEET - 2 * MARGIN - 2 * GUTTER) // 3
    items = [
        (
            "Gulf tensions flare",
            "Saudi defences stopped a Houthi cruise missile aimed at "
            "Riyadh, and American forces seized a vessel accused of "
            "breaking the blockade on Iran.",
        ),
        (
            "Spain heads to the polls",
            "Spain will vote early on Sunday, with the conservative "
            "opposition ahead in the polls and the government fighting "
            "to hold on.",
        ),
        (
            "Biggest US bank failure since 2024",
            "Regulators took over United Fidelity Bank, the largest "
            "American bank collapse since 2024, and moved to protect "
            "depositors.",
        ),
    ]
    bottom = y
    for i, (head, body) in enumerate(items):
        x = MARGIN + i * (col_w + GUTTER)
        yy = _headline(draw, x, y, head, 19, col_w)
        yy = _para(draw, x, yy + 2, body, _font(15), col_w, 20, fill=SOFT_INK)
        bottom = max(bottom, yy)
    _rule(draw, MARGIN, bottom + 10, SHEET - MARGIN, 2)
    return bottom + 22


def _ticker(draw, y):
    """One-line ticker along the foot of the page."""
    text = (
        "TICKER  ·  Israeli strike kills two Médecins Sans Frontières staff in Gaza  ·  "
        "Germany passes a record €556 billion budget  ·  "
        "Kenyan cult leader convicted on 123 counts of manslaughter"
    )
    font = _font(16, bold=True)
    rows = _wrap(draw, text, font, SHEET - 2 * MARGIN)
    for row in rows:
        draw.text((MARGIN, y), row, font=font, fill=ACCENT)
        y += 22
    return y


def paint():
    """Draw the whole sheet and return the image."""
    canvas = Image.new("RGB", (SHEET, SHEET), PAPER)
    sheet_draw = ImageDraw.Draw(canvas)
    y = _masthead(sheet_draw)
    y = _lead_story(sheet_draw, y)
    y = _middle_band(sheet_draw, y)
    y = _briefs(sheet_draw, y)
    _ticker(sheet_draw, y)
    return canvas


if __name__ == "__main__":
    import sys

    destination = sys.argv[1] if len(sys.argv) > 1 else "front-page.png"
    paint().save(destination, "PNG")
    print("painted %s (1024x1024)" % destination)
