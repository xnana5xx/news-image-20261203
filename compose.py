"""Render the 3 December 2026 front page into assets/entry.png.

A newspaper front page for one day: masthead, red date line, a wide
banner cut from the generated hero artwork, one lead story, three
columns, and a ticker of the day's other headlines. All drawing is
Pillow; running this file again produces the identical PNG."""

import pathlib

from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
ART_DIR = HERE / "assets"
HERO_FILE = ART_DIR / "media-generation-news-20261203-hero-0-c7482ea5-5387-4d1c-a325-0670319e398f.webp"
OUT_FILE = ART_DIR / "entry.png"

PAGE_W, PAGE_H = 1024, 1024
MARGIN = 44
RIGHT = 980
BYTE_CAP = 1_048_576

CREAM = (244, 239, 228)
INK = (24, 24, 26)
BRICK = (178, 34, 34)
BODY_INK = (52, 50, 46)
MUTED = (96, 92, 84)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
FACES = {
    "serif_bold": FONT_DIR + "/DejaVuSerif-Bold.ttf",
    "serif": FONT_DIR + "/DejaVuSerif.ttf",
    "sans": FONT_DIR + "/DejaVuSans.ttf",
    "sans_bold": FONT_DIR + "/DejaVuSans-Bold.ttf",
}


def face(kind, size):
    return ImageFont.truetype(FACES[kind], size)


def fit_lines(draw, text, fnt, width):
    """Greedy word wrap: lines as wide as will fit, measured with draw."""
    out, current = [], ""
    for word in text.split():
        candidate = (current + " " + word).strip()
        if not current or draw.textlength(candidate, font=fnt) <= width:
            current = candidate
            continue
        out.append(current)
        current = word
    if current:
        out.append(current)
    return out


def story_block(draw, left, top, width, story, head_size, body_size):
    """One story: brick-red tag, serif headline, sans body. Returns the y below it."""
    tag = face("sans_bold", 20 if width >= 400 else 18)
    head = face("serif_bold", head_size)
    body = face("sans", body_size)
    draw.text((left, top), story["tag"], font=tag, fill=BRICK)
    y = top + 28
    for line in fit_lines(draw, story["head"], head, width):
        draw.text((left, y), line, font=head, fill=INK)
        y += head_size + 6
    y += 2
    for line in fit_lines(draw, story["body"], body, width):
        draw.text((left, y), line, font=body, fill=BODY_INK)
        y += body_size + 4
    return int(y)


def banner_block(page, draw):
    """Cut the hero art to a 936x280 banner under the masthead, plus caption."""
    if not HERO_FILE.is_file():
        raise SystemExit(f"hero artwork missing: {HERO_FILE}")
    hero = Image.open(HERO_FILE).convert("RGB")
    w, h = hero.size
    ratio = 936 / 280
    if w / h > ratio:
        keep = int(h * ratio)
        hero = hero.crop(((w - keep) // 2, 0, (w + keep) // 2, h))
    else:
        keep = int(w / ratio)
        hero = hero.crop((0, (h - keep) // 2, w, (h + keep) // 2))
    hero = hero.resize((936, 280), Image.LANCZOS)
    page.paste(hero, (MARGIN, 162))
    draw.rectangle([MARGIN, 162, RIGHT, 442], outline=INK, width=3)
    caption = "A handshake in Beijing, a bill in Washington: the day's two capitals"
    draw.text((512, 452), caption, font=face("serif", 24), fill=MUTED, anchor="ma")


LEAD_STORY = {
    "tag": "BEIJING",
    "head": "Kim's first state visit to Beijing in 15 years",
    "body": "Xi Jinping and Kim Jong Un agree to deepen ties as the North "
            "Korean leader makes his first state visit to China in fifteen "
            "years, a warm welcome that belies tensions over Russia and Trump.",
}

COLUMN_STORIES = [
    {
        "tag": "WASHINGTON",
        "head": "Senate passes Epstein files bill",
        "body": "The Senate passes a bill letting states and victims sue for the "
                "Epstein files, sending it to President Trump for his signature.",
    },
    {
        "tag": "SYRIA",
        "head": "Trump clears US military aid to Syria",
        "body": "President Trump authorizes US military assistance to Syria, the "
                "latest step toward normalizing ties with Damascus.",
    },
    {
        "tag": "CAPITOL HILL",
        "head": "Nvidia chief grilled over China chips",
        "body": "Chief executive Jensen Huang faces Congress as lawmakers probe "
                "how the company's coveted AI chips ended up in China.",
    },
]

TICKER_TEXT = ("Also: Pentagon says China tested a space weapon  •  "
               "Southern California floods  •  India passes delimitation bill")


def render():
    page = Image.new("RGB", (PAGE_W, PAGE_H), CREAM)
    draw = ImageDraw.Draw(page)
    draw.text((512, 24), "THE WORLD IN ONE PAGE", font=face("serif_bold", 60), fill=INK, anchor="ma")
    draw.text((512, 98), "THURSDAY 3 DECEMBER 2026", font=face("sans_bold", 28), fill=BRICK, anchor="ma")
    draw.line([(MARGIN, 140), (RIGHT, 140)], fill=INK, width=4)
    draw.line([(MARGIN, 148), (RIGHT, 148)], fill=INK, width=1)
    banner_block(page, draw)
    draw.line([(MARGIN, 486), (RIGHT, 486)], fill=INK, width=2)
    story_block(draw, MARGIN, 500, 936, LEAD_STORY, 32, 21)
    draw.line([(MARGIN, 656), (RIGHT, 656)], fill=MUTED, width=1)
    for index, story in enumerate(COLUMN_STORIES):
        story_block(draw, MARGIN + index * 324, 672, 288, story, 24, 19)
    draw.line([(MARGIN, 962), (RIGHT, 962)], fill=INK, width=2)
    draw.text((512, 974), TICKER_TEXT, font=face("sans", 16), fill=MUTED, anchor="ma")
    page.save(OUT_FILE, "PNG", optimize=True)
    size = OUT_FILE.stat().st_size
    print(f"wrote {OUT_FILE} ({PAGE_W}x{PAGE_H}, {size} bytes)")
    if size > BYTE_CAP:
        raise SystemExit(f"entry.png is {size} bytes, over the 1 MiB limit")


if __name__ == "__main__":
    render()
