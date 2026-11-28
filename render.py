"""Paint a one-page newspaper front page for Saturday 28 November 2026.
This script is the build-time painter behind entry.png: it draws the whole
front page with Pillow, from the nameplate down to the foot ticker, and
writes a 1024 by 1024 PNG. The shipped entry.png was painted once by this
script and then frozen; main.py only copies the frozen bytes, so the two
can drift apart if fonts change. Run with an output path argument, or with
no argument to write rendered-entry.png into the system temp directory.
"""
import hashlib
import sys
import tempfile
from pathlib import Path
from PIL import Image
from PIL import ImageDraw, ImageFont
PAGE = 1024
EDGE = 34
PAPER = (247, 242, 231)
PANEL = (238, 232, 218)
INK = (26, 26, 26)
RULE = (26, 26, 26)
RED = (163, 18, 31)
MUTED = (107, 101, 88)
SKY = (214, 226, 232)
RIDGE_FAR = (148, 158, 150)
RIDGE_NEAR = (96, 104, 92)
HUT = (122, 94, 66)
BALLOT_BLUE = (38, 74, 138)
BALLOT_RED = (178, 34, 34)
DOME_GREEN = (32, 110, 96)
FONT_DIRS = ("/usr/share/fonts/truetype/noto", "/usr/share/fonts/truetype/dejavu")
SERIF_FILES = ("NotoSerif-Bold.ttf", "DejaVuSerif-Bold.ttf")
SERIF_PLAIN = ("NotoSerif-Regular.ttf", "DejaVuSerif.ttf")
SERIF_ITALIC = ("NotoSerif-Italic.ttf", "DejaVuSerif-Italic.ttf")
SANS_BOLD = ("NotoSans-Bold.ttf", "DejaVuSans-Bold.ttf")
SANS_PLAIN = ("NotoSans-Regular.ttf", "DejaVuSans.ttf")
LEAD_HEADLINE = "Blast beside a school in Kunar kills seven pupils, injures 97"
LEAD_STANDFIRST = "An explosives depot next to a middle school in Asadabad blows up; officials blame negligence."
LEAD_FOOTNOTE = "Seven children dead, about 97 hurt; the toll may rise."
COLUMN_ROWS = [
    {"x": EDGE, "kicker": "POLITICS  \u2022  TAIWAN", "headline": "Taiwan votes as China sends warplanes", "art": "ballot",
     "caption": "Local elections in 22 cities and counties; 33 warplanes and 8 warships circle the island."},
    {"x": 362, "kicker": "AUSTRALIA  \u2022  VICTORIA", "headline": "Labor loses Victoria after 12 years", "art": "parliament",
     "caption": "Liberal Jess Wilson to become the state's first popularly elected female premier."},
    {"x": 690, "kicker": "WAR  \u2022  UKRAINE", "headline": "Russia says it downed 1,246 drones", "art": "drone",
     "caption": "Kyiv proposes a Black Sea ceasefire to let food exports flow; Moscow has not replied."},
]
BRIEF_ROWS = [
    {"x": EDGE, "kicker": "MIDDLE EAST  \u2022  GULF", "headline": "Missile over Riyadh destroyed",
     "body": "Saudi defences down a Houthi cruise missile; US forces disable a ship breaching the Iran blockade."},
    {"x": 362, "kicker": "EUROPE  \u2022  SPAIN", "headline": "Spain votes Sunday in snap election",
     "body": "Final polls put the conservatives ahead of PM Sanchez's Socialists, with Vox third."},
    {"x": 690, "kicker": "UNITED STATES", "headline": "Bank seized in biggest failure since 2024",
     "body": "United Fidelity Bank is seized by regulators; the first big US bank failure in two years."},
]
TICKER_TEXT = ("ALSO TODAY: Israeli strike kills two MSF staff in Gaza  \u00b7  "
               "Germany passes a record 556bn euro budget  \u00b7  "
               "Kenya cult leader guilty of 123 deaths")
def pick_font(candidates, size):
    for folder in FONT_DIRS:
        for name in candidates:
            path = Path(folder) / name
            if path.exists():
                return ImageFont.truetype(str(path), size)
    return ImageFont.load_default(size)
def serif_bold(size):
    return pick_font(SERIF_FILES, size)
def serif_plain(size):
    return pick_font(SERIF_PLAIN, size)
def serif_italic(size):
    return pick_font(SERIF_ITALIC, size)
def sans_bold(size):
    return pick_font(SANS_BOLD, size)
def sans_plain(size):
    return pick_font(SANS_PLAIN, size)
def wrap_text(draw, text, font, width):
    pieces = text.split()
    collected = []
    current = ""
    for token in pieces:
        trial = f"{current} {token}".strip()
        if draw.textlength(trial, font=font) > width and current:
            collected.append(current)
            current = token
            continue
        current = trial
    if current:
        collected.append(current)
    return tuple(collected)
def draw_lines(draw, x, y, lines, font, step, fill):
    for line in lines:
        draw.text(xy=(x, y), text=line, font=font, fill=fill)
        y += step
def draw_centred(draw, y, text, font, fill):
    width = draw.textlength(text, font=font)
    draw.text(xy=((PAGE - width) / 2, y), text=text, font=font, fill=fill)
    return y + font.size
def draw_rule(draw, y, weight=2):
    draw.line(xy=[(EDGE, y), (PAGE - EDGE, y)], fill=RULE, width=weight)
    return y + weight
def paint_frame(draw):
    draw.rectangle(xy=[6, 6, PAGE - 7, PAGE - 7], outline=INK, width=3)
    draw.rectangle(xy=[14, 14, PAGE - 15, PAGE - 15], outline=INK, width=1)
def paint_nameplate(draw):
    draw_centred(draw, 28, "ONE DAY  \u2022  ONE PAGE  \u2022  THE WORLD", sans_bold(17), MUTED)
    draw_centred(draw, 50, "THE WORLD TODAY", serif_bold(80), INK)
    draw_rule(draw, 140, 2)
    draw_centred(draw, 148, "SATURDAY, 28 NOVEMBER 2026", sans_bold(26), RED)
    draw_centred(draw, 180, "The day's world news, summed up in one page", serif_italic(21), MUTED)
    return draw_rule(draw, 206, 2)
def paint_ridge_scene(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(xy=box, fill=SKY, outline=INK, width=2)
    draw.polygon(xy=[(x0, y1), (x0 + 90, y0 + 70), (x0 + 190, y1)], fill=RIDGE_FAR)
    draw.polygon(xy=[(x0 + 120, y1), (x0 + 250, y0 + 30), (x0 + 370, y1)], fill=RIDGE_FAR)
    draw.polygon(xy=[(x0 + 40, y1), (x0 + 180, y0 + 110), (x0 + 320, y1)], fill=RIDGE_NEAR)
    draw.polygon(xy=[(x0 + 60, y1 - 42), (x0 + 92, y1 - 62), (x0 + 124, y1 - 42)], fill=HUT)
    draw.rectangle(xy=[x0 + 68, y1 - 42, x0 + 116, y1 - 18], fill=HUT)
    draw.ellipse(xy=[x0 + 150, y0 + 96, x0 + 176, y0 + 118], fill=(235, 235, 228))
    draw.ellipse(xy=[x0 + 164, y0 + 80, x0 + 190, y0 + 102], fill=(235, 235, 228))
    draw.rectangle(xy=[x0 + 210, y1 - 26, x0 + 214, y1 - 8], fill=INK)
    draw.rectangle(xy=[x0 + 222, y1 - 26, x0 + 226, y1 - 8], fill=INK)
    draw.line(xy=[(x0 + 208, y1 - 8), (x0 + 236, y1 - 8)], fill=INK, width=3)
    draw.rectangle(xy=[x0 + 250, y1 - 24, x0 + 254, y1 - 8], fill=INK)
    draw.rectangle(xy=[x0 + 262, y1 - 24, x0 + 266, y1 - 8], fill=INK)
def paint_lead(draw, top):
    y = top
    draw.text(xy=(EDGE, y), text="LEAD STORY  \u2022  AFGHANISTAN", font=sans_bold(17), fill=RED)
    y += 24
    headline = wrap_text(draw, LEAD_HEADLINE, serif_bold(42), 560)
    draw_lines(draw, EDGE, y, headline, serif_bold(42), 48, INK)
    y += len(headline) * 48 + 6
    standfirst = wrap_text(draw, LEAD_STANDFIRST, serif_plain(19), 560)
    draw_lines(draw, EDGE, y, standfirst, serif_plain(19), 24, INK)
    y += len(standfirst) * 24 + 5
    draw.text(xy=(EDGE, y), text=LEAD_FOOTNOTE, font=serif_plain(16), fill=MUTED)
    text_bottom = y + 20
    paint_ridge_scene(draw, (620, top, 990, text_bottom))
    return text_bottom
def paint_ballot(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(xy=box, fill=(226, 232, 240), outline=INK, width=1)
    draw.rectangle(xy=[x0 + 70, y0 + 34, x0 + 226, y1 - 16], fill=BALLOT_BLUE)
    draw.rectangle(xy=[x0 + 60, y0 + 22, x0 + 236, y0 + 36], fill=BALLOT_RED)
    draw.rectangle(xy=[x0 + 128, y0 + 22, x0 + 168, y0 + 30], fill=(247, 242, 231))
    draw.line(xy=[(x0 + 110, y0 + 62), (x0 + 138, y0 + 84), (x0 + 190, y0 + 44)], fill=(247, 242, 231), width=5)
def paint_parliament(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(xy=box, fill=PANEL, outline=INK, width=1)
    draw.rectangle(xy=[x0 + 30, y1 - 30, x0 + 266, y1 - 14], fill=INK)
    draw.rectangle(xy=[x0 + 52, y1 - 46, x0 + 244, y1 - 30], fill=INK)
    draw.pieslice(xy=[x0 + 98, y0 + 22, x0 + 198, y0 + 78], start=180, end=360, fill=DOME_GREEN)
    draw.rectangle(xy=[x0 + 146, y0 + 8, x0 + 150, y0 + 26], fill=(212, 160, 32))
    draw.ellipse(xy=[x0 + 141, y0 + 2, x0 + 155, y0 + 12], fill=(212, 160, 32))
    for cx in (76, 108, 188, 220):
        draw.rectangle(xy=[x0 + cx, y0 + 52, x0 + cx + 8, y1 - 46], fill=(247, 242, 231))
def paint_drone(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(xy=box, fill=(214, 230, 240), outline=INK, width=1)
    draw.ellipse(xy=[x0 + 118, y0 + 40, x0 + 178, y0 + 62], fill=INK)
    draw.ellipse(xy=[x0 + 48, y0 + 30, x0 + 96, y0 + 44], fill=(150, 150, 148))
    draw.ellipse(xy=[x0 + 200, y0 + 30, x0 + 248, y0 + 44], fill=(150, 150, 148))
    draw.line(xy=[(x0 + 96, y0 + 37), (x0 + 118, y0 + 48)], fill=INK, width=3)
    draw.line(xy=[(x0 + 178, y0 + 48), (x0 + 200, y0 + 37)], fill=INK, width=3)
    draw.rectangle(xy=[x0 + 128, y0 + 62, x0 + 168, y0 + 76], fill=(38, 74, 138))
    draw.polygon(xy=[(x0 + 128, y0 + 76), (x0 + 148, y0 + 92), (x0 + 168, y0 + 76)], fill=(212, 160, 32))
ART_PAINTERS = {"ballot": paint_ballot, "parliament": paint_parliament, "drone": paint_drone}
def paint_column(draw, row, top):
    x = row["x"]
    width = 296
    draw.text(xy=(x, top), text=row["kicker"], font=sans_bold(16), fill=RED)
    y = top + 26
    lines = wrap_text(draw, row["headline"], serif_bold(27), width)
    draw_lines(draw, x, y, lines, serif_bold(27), 30, INK)
    y += len(lines) * 30 + 6
    ART_PAINTERS[row["art"]](draw, (x, y, x + width, y + 104))
    y += 112
    caption_lines = wrap_text(draw, row["caption"], serif_plain(17), width)
    draw_lines(draw, x, y, caption_lines, serif_plain(17), 19, INK)
    return y + len(caption_lines) * 19
def paint_columns(draw, top):
    bottom = top
    for row in COLUMN_ROWS:
        end = paint_column(draw, row, top)
        bottom = max(bottom, end)
    return bottom
def paint_brief(draw, row, top):
    x = row["x"]
    width = 296
    draw.text(xy=(x, top), text=row["kicker"], font=sans_bold(16), fill=RED)
    y = top + 26
    lines = wrap_text(draw, row["headline"], serif_bold(22), width)
    draw_lines(draw, x, y, lines, serif_bold(22), 24, INK)
    y += len(lines) * 24 + 5
    body_lines = wrap_text(draw, row["body"], serif_plain(15), width)
    draw_lines(draw, x, y, body_lines, serif_plain(15), 18, INK)
    return y + len(body_lines) * 18
def paint_briefs(draw, top):
    bottom = top
    for row in BRIEF_ROWS:
        end = paint_brief(draw, row, top)
        bottom = max(bottom, end)
    return bottom
def paint_ticker(draw, y):
    draw_rule(draw, y, 1)
    draw_centred(draw, y + 8, TICKER_TEXT, serif_plain(14), MUTED)
def build_front_page(path):
    canvas = Image.new("RGB", (PAGE, PAGE), PAPER)
    draw = ImageDraw.Draw(canvas)
    paint_frame(draw)
    after_nameplate = paint_nameplate(draw)
    after_lead = paint_lead(draw, after_nameplate + 14)
    rule_y = draw_rule(draw, after_lead + 12, 2)
    after_columns = paint_columns(draw, rule_y + 14)
    rule2_y = draw_rule(draw, after_columns + 14, 2)
    after_briefs = paint_briefs(draw, rule2_y + 14)
    paint_ticker(draw, after_briefs + 12)
    canvas.save(path, format="PNG")
    return path
def main(argv):
    if len(argv) > 1:
        target = Path(argv[1])
    else:
        target = Path(tempfile.gettempdir()) / "rendered-entry.png"
    built = build_front_page(target)
    raw = built.read_bytes()
    print(f"wrote {built} ({len(raw)} bytes, sha256 {hashlib.sha256(raw).hexdigest()})")
    return 0
if __name__ == "__main__": sys.exit(main(sys.argv))
