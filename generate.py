"""Deterministic GitHub profile artwork from the owner's unchanged photograph.

No network, account statistics, credentials, external fonts or generated headshots.
Character-cell geometry compensates for the width/height of a monospace glyph.
"""
from html import escape
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent
PHOTO = ROOT / "profile.jpg"
ASCII_CHARS = "@%#*+=-:. "
ASCII_WIDTH = 84
CELL_WIDTH = 5.4
CELL_HEIGHT = 10.2
ASCII_HEIGHT = round(ASCII_WIDTH * CELL_WIDTH / CELL_HEIGHT)
PHOTO_SHA256 = "2eb0bc361e8441c153f30c753e14a9d5b3bf0c2ea5fb0d190367c7e9508f0a70"


def image_to_ascii(dark=False):
    """Keep the source crop square; compress samples, not the displayed face."""
    with Image.open(PHOTO) as source:
        image = ImageOps.exif_transpose(source).convert("L")
        width, height = image.size
        # Head and shoulders from the existing portrait; the original is never saved/modified.
        side = min(width, height) * 0.74
        left = (width - side) / 2
        top = height * 0.015
        image = image.crop((left, top, left + side, top + side))
        image = ImageOps.autocontrast(image, cutoff=1)
        image = image.resize((ASCII_WIDTH, ASCII_HEIGHT), Image.Resampling.LANCZOS)
        pixels = list(image.get_flattened_data())
    rows = []
    for y in range(ASCII_HEIGHT):
        line = []
        for x in range(ASCII_WIDTH):
            value = pixels[y * ASCII_WIDTH + x]
            # Bright ink on dark, dark ink on light: preserve the photograph's tonal polarity.
            level = (255 - value) if dark else value
            line.append(ASCII_CHARS[round(level / 255 * (len(ASCII_CHARS) - 1))])
        rows.append("".join(line))
    return rows


def make_svg(dark=False, mobile=False):
    width, height = (600, 720) if mobile else (1200, 720)
    palette = dict(bg="#07131d", panel="#0b1c29", ink="#e8f4f7", muted="#b6cbd4", cyan="#67e8f9", gold="#f2cd72", border="#294957") if dark else dict(bg="#f4f8fa", panel="#ffffff", ink="#102d3a", muted="#405d6a", cyan="#006779", gold="#795511", border="#b9ccd4")
    p = palette
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title description">',
           '<title id="title">Hephzibah Behulah — ASCII portrait</title>',
           '<desc id="description">A head-and-shoulders character portrait made from the original profile photograph. Electronics, automation, software, data and security. No live statistics.</desc>',
           f'<rect width="{width}" height="{height}" rx="24" fill="{p["bg"]}"/>',
           f'<rect x="12" y="12" width="{width-24}" height="{height-24}" rx="20" fill="{p["panel"]}" stroke="{p["border"]}"/>']
    def text(x, y, value, size=20, color="ink", weight=400, mono=False):
        family = "ui-monospace,Consolas,monospace" if mono else "system-ui,Segoe UI,sans-serif"
        svg.append(f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" fill="{p[color]}">{escape(value)}</text>')
    text(32, 63, "HB", 28, "gold", 800, True)
    text(94, 58, "Hephzibah Behulah", 29 if mobile else 32, weight=750)
    text(94, 88, "ELECTRONICS → SYSTEMS", 13 if mobile else 15, "cyan", mono=True)
    svg.append(f'<path d="M32 111 H{width-32}" stroke="{p["border"]}"/>')
    px, py = ((73.2, 146) if mobile else (57.2, 176))
    frame_x, frame_y = ((42, 122) if mobile else (26, 152))
    svg.append(f'<rect x="{frame_x}" y="{frame_y}" width="516" height="500" rx="14" fill="{p["bg"]}" stroke="{p["border"]}"/>')
    for index, row in enumerate(image_to_ascii(dark)):
        svg.append(f'<text x="{px}" y="{py+index*CELL_HEIGHT:.1f}" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="600" fill="{p["cyan"] if dark else p["ink"]}" textLength="{ASCII_WIDTH*CELL_WIDTH:.1f}" lengthAdjust="spacingAndGlyphs" xml:space="preserve">{escape(row)}</text>')
    if mobile:
        text(42, 660, "Observe. Build. Test. Document.", 22, "ink", 650)
        text(42, 692, "Engineering · software · data · security", 17, "muted")
    else:
        text(600, 189, "FROM THE PHYSICAL LAYER UP", 15, "cyan", mono=True)
        for y, line in [(252,"Electronics."),(308,"Automation."),(364,"Software & systems.")]:
            text(600, y, line, 42, "ink", 750)
        text(600, 418, "A practical path through electrical systems,", 20, "muted")
        text(600, 450, "Python, data and cybersecurity learning.", 20, "muted")
        svg.append(f'<path d="M600 480 H1148" stroke="{p["border"]}"/>')
        text(600, 526, "OBSERVE → BUILD → TEST", 21, "gold", 650, True)
        text(600, 567, "Projects, experiments and continuing learning.", 19, "muted")
        text(600, 610, "Explore the public tools in the links below.", 19, "ink")
        text(32, 688, "ORIGINAL PORTRAIT / CHARACTER STUDY", 13, "muted", mono=True)
    svg.append('</svg>')
    return "\n".join(svg) + "\n"


def main():
    for mobile in (False, True):
        for dark in (False, True):
            name = ("dark" if dark else "light") + ("_mobile.svg" if mobile else "_mode.svg")
            (ROOT / name).write_text(make_svg(dark, mobile), encoding="utf-8")
    print("Generated four deterministic profile SVGs from the unchanged portrait.")


if __name__ == "__main__":
    main()
