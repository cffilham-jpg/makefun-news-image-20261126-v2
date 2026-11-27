from hashlib import sha256
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


SIZE = 1024
BG = "#FAF7F0"
INK = "#161616"
RED = "#B3231B"
WHITE = "#FFFFFF"
CONDENSED = "/usr/share/fonts/truetype/noto/NotoSansDisplay-ExtraCondensedBold.ttf"
SEMIBOLD = "/usr/share/fonts/truetype/noto/NotoSans-ExtraCondensedSemiBold.ttf"

HEADLINE_SIZE = 50
BODY_SIZE = 42
HERO_SIZE = 84
HERO_SUB_SIZE = 38
DATE_SIZE = 58
KICKER_SIZE = 38

STORIES = [
    ("MISSILES HIT KYIV", "Power out in 5 regions"),
    ("PEACE TALKS STALL", "Abu Dhabi: no breakthrough"),
    ("U.S. TARIFFS: 14 HIT", "Stocks slide, S&P -2.1%"),
    ("TANKERS HIT MINES", "Strait of Hormuz danger"),
    ("KIM EXPANDS NUKES", "More tactical weapons"),
    ("NVIDIA ON WATCH", "Downgrade risk flagged"),
    ("BIRTHRIGHT BLOCKED", "2nd judge halts order"),
    ("NETANYAHU CASE EASES", "Judges urge dropping one"),
    ("ANDY TAYLOR DIES, 65", "Duran Duran guitarist"),
    ("ARMY BLAST IN IOWA", "68 barrels destroyed"),
    ("PROBE AT MERCURY", "8-year trip ends"),
    ("NIGERIA METH SEIZED", "$227M haul, 5 arrested"),
]


def font(path, size):
    return ImageFont.truetype(path, size)


def text_width(text, typeface):
    return typeface.getlength(text)


def centered_text(draw, text, x, box_width, center_y, typeface, color):
    bounds = draw.textbbox((0, 0), text, font=typeface)
    height = bounds[3] - bounds[1]
    y = center_y - (bounds[1] + bounds[3]) / 2
    assert text_width(text, typeface) <= box_width, (text, text_width(text, typeface), box_width)
    draw.text((x, y), text, font=typeface, fill=color)
    return height


def fit_report(draw, entries):
    for label, text, path, size, box_width, box_height in entries:
        typeface = font(path, size)
        bounds = draw.textbbox((0, 0), text, font=typeface)
        width = text_width(text, typeface)
        height = bounds[3] - bounds[1]
        fits = width <= box_width and height <= box_height
        print(f"FIT {label}: {width:.1f}/{box_width}px wide, {height}px/{box_height}px high: {'PASS' if fits else 'FAIL'}")
        assert fits, f"{label} does not fit at the required font size"


def draw_flames(draw):
    flames = [
        [(716, 278), (728, 251), (739, 268), (752, 235), (764, 277)],
        [(762, 278), (775, 247), (789, 263), (804, 231), (818, 278)],
        [(818, 278), (834, 250), (845, 266), (858, 241), (871, 278)],
        [(864, 278), (881, 255), (893, 268), (905, 247), (917, 278)],
    ]
    for points in flames:
        draw.polygon(points, fill=RED)
        inner = [(x, y + 9) for x, y in points[1:-1]]
        if len(inner) >= 2:
            draw.polygon([(points[0][0] + 5, 278), *inner, (points[-1][0] - 5, 278)], fill=BG)


def draw_tanker(draw):
    # A broad tank, square cab and two wheels keep the fire scene legible when reduced.
    draw.rounded_rectangle((645, 269, 859, 317), radius=23, fill=WHITE, outline=INK, width=5)
    draw.line((680, 271, 680, 315), fill=INK, width=4)
    draw.line((824, 271, 824, 315), fill=INK, width=4)
    draw.rectangle((857, 281, 940, 318), fill=INK)
    draw.polygon([(872, 281), (913, 281), (934, 297), (872, 297)], fill=INK)
    draw.polygon([(884, 284), (910, 284), (923, 294), (884, 294)], fill=BG)
    draw.rectangle((935, 302, 945, 308), fill=RED)
    for center_x in (700, 830, 895, 928):
        draw.ellipse((center_x - 15, 306, center_x + 15, 336), fill=INK)
        draw.ellipse((center_x - 6, 315, center_x + 6, 327), fill=BG)
    draw.line((618, 338, 988, 338), fill=INK, width=6)
    draw.line((631, 338, 676, 338), fill=BG, width=4)
    draw.line((764, 338, 811, 338), fill=BG, width=4)
    draw.line((906, 338, 953, 338), fill=BG, width=4)


def render():
    image = Image.new("RGB", (SIZE, SIZE), BG)
    draw = ImageDraw.Draw(image)
    headline_font = font(CONDENSED, HEADLINE_SIZE)
    body_font = font(SEMIBOLD, BODY_SIZE)
    hero_font = font(CONDENSED, HERO_SIZE)
    hero_sub_font = font(SEMIBOLD, HERO_SUB_SIZE)
    date_font = font(CONDENSED, DATE_SIZE)
    kicker_font = font(CONDENSED, KICKER_SIZE)

    # A generous title band lets the date lead the page.
    draw.text((24, 8), "THE WORLD IN ONE DAY", font=kicker_font, fill=INK)
    draw.text((24, 47), "Thursday, 26 November 2026", font=date_font, fill=RED)
    draw.line((24, 108, 1000, 108), fill=INK, width=2)

    # The main story gets room to breathe before the compact story cards begin.
    draw.text((24, 116), "TANKER FIRE KILLS 31", font=hero_font, fill=INK)
    draw.text((24, 211), "Egypt: 21 hurt, 27 vehicles burned", font=hero_sub_font, fill=INK)
    draw_flames(draw)
    draw_tanker(draw)
    draw.line((24, 348, 1000, 348), fill=INK, width=2)

    left = 24
    right = 1000
    column_gap = 16
    card_width = (right - left - column_gap) // 2
    grid_top = 360
    grid_bottom = 1000
    row_gap = 8
    row_height = (grid_bottom - grid_top - 5 * row_gap) // 6
    text_inset = 14
    text_width_available = card_width - text_inset * 2

    report = [
        ("title line", "THE WORLD IN ONE DAY", CONDENSED, KICKER_SIZE, 976, 50),
        ("date", "Thursday, 26 November 2026", CONDENSED, DATE_SIZE, 976, 68),
        ("hero headline", "TANKER FIRE KILLS 31", CONDENSED, HERO_SIZE, 976, 98),
        ("hero sub-line", "Egypt: 21 hurt, 27 vehicles burned", SEMIBOLD, HERO_SUB_SIZE, 590, 46),
    ]
    for index, (headline, body) in enumerate(STORIES, start=1):
        report.append((f"card {index:02} headline", headline, CONDENSED, HEADLINE_SIZE, text_width_available, row_height // 2))
        report.append((f"card {index:02} body", body, SEMIBOLD, BODY_SIZE, text_width_available, row_height // 2))
    fit_report(draw, report)

    for index, (headline, body) in enumerate(STORIES):
        column = index % 2
        row = index // 2
        x = left + column * (card_width + column_gap)
        y = grid_top + row * (row_height + row_gap)
        x2 = x + card_width
        y2 = y + row_height
        draw.rounded_rectangle((x, y, x2, y2), radius=6, fill=WHITE, outline=INK, width=2)
        draw.line((x + text_inset, y + 2, x + text_inset + 24, y + 2), fill=RED, width=4)
        headline_bounds = draw.textbbox((0, 0), headline, font=headline_font)
        body_bounds = draw.textbbox((0, 0), body, font=body_font)
        headline_height = headline_bounds[3] - headline_bounds[1]
        body_height = body_bounds[3] - body_bounds[1]
        pair_height = headline_height + body_height + 3
        start_y = y + (row_height - pair_height) / 2
        centered_text(draw, headline, x + text_inset, text_width_available,
                      start_y + headline_height / 2, headline_font, INK)
        centered_text(draw, body, x + text_inset, text_width_available,
                      start_y + headline_height + 3 + body_height / 2, body_font, INK)

    output = Path(__file__).resolve().with_name("entry.png")
    image.save(output, format="PNG", optimize=True)
    data = output.read_bytes()
    print(f"Rendered {output} ({image.width}x{image.height}, {len(data)} bytes, sha256 {sha256(data).hexdigest()})")


if __name__ == "__main__":
    render()
