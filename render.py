# Front-page painter for news-image-20261128, written from scratch in this
# session: it draws one 1024 by 1024 newspaper sheet summing up Saturday
# 28 November 2026. Layout: masthead, a lead story with a media-generated
# illustration, three stories across the middle, three short items, and an
# "also today" ticker along the foot. Every element sits at a fixed
# coordinate, so the picture is byte-identical on every run; it is painted
# once here and the entrypoint main.py only copies the finished bytes onward.
# Lead art is media-generation-news28-lead-art-*.png (generated this session:
# a damaged schoolhouse in a mountain valley, rescue workers with a
# stretcher, no text); it is cropped to the lead panel at fixed coordinates.
# News as reported on 28 November 2026 (Reuters / AP / SCMP / Japan Times /
# The Hindu / One Turn day reports): blast beside a school in Kunar,
# Afghanistan kills 7 pupils and injures ~97; Taiwan votes in local
# elections as China sends 33 warplanes and 8 warships; Labor loses
# Victoria after 12 years, Jess Wilson to become first popularly elected
# female premier; Russia says it downed 1,246 Ukrainian drones, Kyiv
# proposes a Black Sea ceasefire; Saudi air defences destroy a Houthi
# missile over Riyadh and US forces disable a ship breaching the Iran
# blockade; Spain votes Sunday in a snap election; Gaza strike kills two
# MSF staff; Germany passes a record 556bn euro budget; Kenya cult leader
# guilty of 123 manslaughter deaths; United Fidelity Bank seized, the
# biggest US bank failure since 2024.
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")
LEAD_ART = os.path.join(
    HERE, "media-generation-news28-lead-art-0-6f6befbd-59ee-4d67-893d-c5d055345fec.png")

W, H = 1024, 1024
PAPER = (247, 242, 228)
INK = (24, 24, 24)
CRIMSON = (164, 24, 34)
NAVY = (30, 76, 134)
GOLD = (198, 148, 44)
MUTED = (96, 90, 78)
FAINT = (176, 168, 146)
TEAL = (32, 120, 110)
ORANGE = (214, 96, 32)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def face(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, font, limit):
    words = text.split()
    lines = []
    cur = ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= limit:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, font, limit, fill=INK, leading=None):
    if leading is None:
        leading = font.size + 7
    for line in wrap(draw, text, font, limit):
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def rule(draw, x0, y, x1, width=2, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def kicker(draw, x, y, text):
    font = face(SANS_B, 17)
    draw.text((x, y), text, font=font, fill=CRIMSON)
    return y + 24


def ballot(draw, x0, y0, x1, y1):
    # A ballot box with a paper going in: Taiwan votes.
    draw.rectangle([x0, y0, x1, y1], fill=(226, 232, 240))
    draw.rectangle([x0, y0, x1, y1], outline=FAINT, width=1)
    cx = (x0 + x1) // 2
    base = y1 - 18
    draw.rectangle([x0 + 52, base - 58, x1 - 52, base], fill=NAVY)
    draw.rectangle([x0 + 44, base - 72, x1 - 44, base - 58], fill=CRIMSON)
    draw.rectangle([cx - 30, base - 72, cx + 30, base - 66], fill=PAPER)
    # Big tick stamped on the box face.
    draw.line([(cx - 44, base - 34), (cx - 16, base - 14)], fill=(255, 255, 255), width=6)
    draw.line([(cx - 16, base - 14), (cx + 44, base - 48)], fill=(255, 255, 255), width=6)


def dome(draw, x0, y0, x1, y1):
    # A parliament dome on steps: Victoria changes government.
    draw.rectangle([x0, y0, x1, y1], fill=(232, 226, 210))
    draw.rectangle([x0, y0, x1, y1], outline=FAINT, width=1)
    cx = (x0 + x1) // 2
    base = y1 - 16
    draw.rectangle([x0 + 30, base - 12, x1 - 30, base], fill=INK)
    draw.rectangle([x0 + 44, base - 24, x1 - 44, base - 12], fill=INK)
    draw.rectangle([cx - 84, base - 66, cx + 84, base - 24], fill=(240, 236, 224),
                   outline=INK, width=2)
    for i in range(5):
        px = cx - 68 + i * 34
        draw.rectangle([px, base - 60, px + 12, base - 30], fill=INK)
    draw.pieslice([cx - 62, y0 + 26, cx + 62, y0 + 92], 180, 360, fill=TEAL)
    draw.rectangle([cx - 4, y0 + 14, cx + 4, y0 + 30], fill=GOLD)
    draw.ellipse([cx - 8, y0 + 6, cx + 8, y0 + 18], fill=GOLD)


def drone(draw, x0, y0, x1, y1):
    # A small drone over a shield: Ukraine's drone war, Black Sea talks.
    draw.rectangle([x0, y0, x1, y1], fill=(214, 230, 240))
    draw.rectangle([x0, y0, x1, y1], outline=FAINT, width=1)
    cx = (x0 + x1) // 2
    cy = y0 + 52
    draw.ellipse([cx - 26, cy - 10, cx + 26, cy + 10], fill=INK)
    for sx in (-58, 58):
        draw.ellipse([cx + sx - 14, cy - 16, cx + sx + 14, cy - 2], fill=FAINT)
        draw.line([(cx + sx, cy - 9), (cx - 22 if sx < 0 else cx + 22, cy - 4)],
                  fill=INK, width=3)
    draw.line([(cx, cy + 10), (cx, cy + 26)], fill=INK, width=3)
    draw.polygon([(cx - 44, cy + 30), (cx + 44, cy + 30), (cx + 44, cy + 52),
                  (cx, y1 - 16), (cx - 44, cy + 52)], fill=NAVY)
    draw.polygon([(cx - 30, cy + 38), (cx + 30, cy + 38), (cx + 30, cy + 50),
                  (cx, y1 - 26), (cx - 30, cy + 50)], fill=GOLD)


def paint():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # Double outer frame.
    d.rectangle([16, 16, W - 17, H - 17], outline=INK, width=3)
    d.rectangle([24, 24, W - 25, H - 25], outline=INK, width=1)

    # ---- Masthead ----
    d.text((512, 30), "ONE DAY  ·  ONE PAGE  ·  THE WORLD", font=face(SANS_B, 15),
           fill=MUTED, anchor="ma")
    d.text((512, 52), "THE WORLD TODAY", font=face(SERIF_B, 64), fill=INK, anchor="ma")
    rule(d, 44, 128, 980, 2)
    d.text((512, 136), "SATURDAY, 28 NOVEMBER 2026", font=face(SANS_B, 22), fill=CRIMSON, anchor="ma")
    d.text((512, 164), "The day's world news, summed up in one page",
           font=face(SERIF_R, 19), fill=MUTED, anchor="ma")
    rule(d, 44, 196, 980, 3)

    # ---- Lead story: Kunar school blast ----
    y = 214
    kicker(d, 44, y, "LEAD STORY  ·  AFGHANISTAN")
    d.text((44, y + 26), "Blast beside a school", font=face(SERIF_B, 36), fill=INK)
    d.text((44, y + 70), "in Kunar kills seven", font=face(SERIF_B, 36), fill=INK)
    d.text((44, y + 114), "pupils, injures 97", font=face(SERIF_B, 36), fill=INK)
    para(d, 44, y + 172,
         "An explosives depot next to a middle school in Asadabad blows "
         "up; officials blame negligence.",
         face(SANS_R, 20), 560)
    para(d, 44, y + 172 + 62,
         "Seven children dead, about 97 hurt; the toll may rise.",
         face(SANS_R, 15), 560, fill=MUTED)
    art = Image.open(LEAD_ART).convert("RGB")
    # Crop the 1920x1280 art to the 340x244 panel (drop the pale border).
    art = art.crop((60, 40, 1860, 1240))
    art = art.resize((340, 244), Image.LANCZOS)
    img.paste(art, (640, y + 8))
    d.rectangle([640, y + 8, 980, y + 252], outline=INK, width=2)
    rule(d, 44, 486, 980, 2)

    # ---- Three stories across ----
    cols = [
        ("POLITICS  ·  TAIWAN",
         "Taiwan votes as China sends warplanes",
         "Local elections in 22 cities and counties; 33 warplanes and "
         "8 warships circle the island.",
         ballot),
        ("AUSTRALIA  ·  VICTORIA",
         "Labor loses Victoria after 12 years",
         "Liberal Jess Wilson to become the state's first popularly "
         "elected female premier.",
         dome),
        ("WAR  ·  UKRAINE",
         "Russia says it downed 1,246 drones",
         "Kyiv proposes a Black Sea ceasefire to let food exports flow; "
         "Moscow has not replied.",
         drone),
    ]
    top = 504
    for i, (kick, head, body, art_fn) in enumerate(cols):
        x = 44 + i * 320
        kicker(d, x, top, kick)
        hy = para(d, x, top + 26, head, face(SERIF_B, 24), 292)
        art_fn(d, x, hy + 6, x + 292, hy + 6 + 108)
        para(d, x, hy + 6 + 120, body, face(SANS_R, 15), 292, leading=21)
    rule(d, 44, 824, 980, 2)

    # ---- Three short items ----
    shorts = [
        ("MIDDLE EAST  ·  GULF", "Missile over Riyadh destroyed",
         "Saudi defences down a Houthi cruise missile; US forces disable a ship breaching the Iran blockade."),
        ("EUROPE  ·  SPAIN", "Spain votes Sunday in snap election",
         "Final polls put the conservatives ahead of PM Sanchez's Socialists, with Vox third."),
        ("UNITED STATES", "Bank seized in biggest failure since 2024",
         "United Fidelity Bank is seized by regulators; the first big US bank failure in two years."),
    ]
    top = 838
    for i, (kick, head, body) in enumerate(shorts):
        x = 44 + i * 320
        kicker(d, x, top, kick)
        hy = para(d, x, top + 26, head, face(SERIF_B, 18), 292)
        para(d, x, hy + 4, body, face(SANS_R, 13), 292, leading=19)

    # ---- Footer ticker ----
    rule(d, 44, 976, 980, 1, fill=FAINT)
    d.text((512, 982), "ALSO TODAY: Israeli strike kills two MSF staff in Gaza  ·  "
           "Germany passes a record 556bn euro budget  ·  Kenya cult leader guilty of 123 deaths",
           font=face(SANS_R, 11), fill=MUTED, anchor="ma")

    img.save(OUT, "PNG", optimize=True)
    return OUT


if __name__ == "__main__":
    paint()
    print("wrote", OUT, os.path.getsize(OUT), "bytes")
