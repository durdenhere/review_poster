import math
import textwrap
from PIL import Image, ImageDraw, ImageFont

# =========================
# CONFIG
# =========================

MOVIE_TITLE = "AASHAAN (2026)"

MOVIE_POSTER_PATH = "movie1.jpg"
BACKGROUND_IMAGE_PATH = "background.jpg"
LOGO_PATH = "logo.png"
OUTPUT_PATH = "movie_review_poster_landscape.png"

REVIEW_TEXT = (
    "An intense and beautifully shot thriller. "
    "Strong performances and a gripping soundtrack make it unforgettable."
)

RATING = 4.5

MAX_POSTER_HEIGHT = 900

TEXT_COLOR = (255, 215, 0)
WHITE = (255, 255, 255)
DARK_STAR = (70, 70, 70)

BORDER_COLOR = (255, 215, 0)
BORDER_THICKNESS = 10

TOP_PADDING = 40
TITLE_BOTTOM_GAP = 30
SIDE_PADDING = 120
TEXT_GAP = 40
LOGO_HEIGHT = 160
LOGO_BOTTOM_PADDING = 20

FONT_PATH = "YoungSerif-Regular.ttf"
TEXT_FONT_SIZE = 44

# =========================
# AUTO-FIT TITLE FUNCTION
# =========================

def draw_autofit_title(draw, text, font_path, max_width, y, canvas_width,
                       start_size=82, min_size=30, color=TEXT_COLOR):

    size = start_size
    while size >= min_size:
        font = ImageFont.truetype(font_path, size)
        if draw.textlength(text, font) <= max_width:
            break
        size -= 2

    height = size + 10
    x = (canvas_width - draw.textlength(text, font)) // 2
    draw.text((x, y), text, font=font, fill=color)
    return height

# =========================
# LOAD FONT
# =========================

text_font = ImageFont.truetype(FONT_PATH, TEXT_FONT_SIZE)

# =========================
# LOAD POSTER (SAFE SCALE)
# =========================

poster = Image.open(MOVIE_POSTER_PATH).convert("RGB")
pw, ph = poster.size

if ph > MAX_POSTER_HEIGHT:
    scale = MAX_POSTER_HEIGHT / ph
    poster = poster.resize((int(pw * scale), int(ph * scale)), Image.LANCZOS)
    pw, ph = poster.size

# =========================
# BORDERED POSTER
# =========================

bordered_poster = Image.new(
    "RGB",
    (pw + 2 * BORDER_THICKNESS, ph + 2 * BORDER_THICKNESS),
    BORDER_COLOR
)
bordered_poster.paste(poster, (BORDER_THICKNESS, BORDER_THICKNESS))

# =========================
# PRE-CALCULATE TEXT HEIGHT
# =========================

wrapped_lines = textwrap.wrap(REVIEW_TEXT, width=40)
line_height = TEXT_FONT_SIZE + 16
text_block_height = len(wrapped_lines) * line_height

# =========================
# CANVAS SIZE (CONTENT DRIVEN)
# =========================

CANVAS_WIDTH = bordered_poster.width + 2 * SIDE_PADDING

CANVAS_HEIGHT = (
    TOP_PADDING +
    110 +                       # title space (dynamic)
    bordered_poster.height +
    TEXT_GAP * 3 +
    160 +
    text_block_height +
    TEXT_GAP +
    LOGO_HEIGHT +
    LOGO_BOTTOM_PADDING
)

# =========================
# BACKGROUND
# =========================

background = Image.open(BACKGROUND_IMAGE_PATH).convert("RGB")
background = background.resize((CANVAS_WIDTH, CANVAS_HEIGHT))

canvas = background.copy()
draw = ImageDraw.Draw(canvas)

# =========================
# DRAW MOVIE TITLE (AUTO FIT)
# =========================

title_height = draw_autofit_title(
    draw=draw,
    text=MOVIE_TITLE,
    font_path=FONT_PATH,
    max_width=CANVAS_WIDTH - 2 * SIDE_PADDING,
    y=TOP_PADDING,
    canvas_width=CANVAS_WIDTH
)

poster_y = TOP_PADDING + title_height + TITLE_BOTTOM_GAP
poster_x = (CANVAS_WIDTH - bordered_poster.width) // 2

canvas.paste(bordered_poster, (poster_x, poster_y))

# =========================
# STAR FUNCTIONS
# =========================

def draw_star(draw, center, radius, color):
    cx, cy = center
    pts = []
    for i in range(10):
        angle = math.radians(i * 36 - 90)
        r = radius if i % 2 == 0 else radius * 0.45
        pts.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
    draw.polygon(pts, fill=color)

def draw_rating_stars(canvas, rating, center_x, y, size=70):
    draw = ImageDraw.Draw(canvas)
    spacing = 15
    full = int(rating)
    half = rating - full >= 0.5
    start_x = center_x - (5 * size + 4 * spacing) // 2

    for i in range(5):
        cx = start_x + i * (size + spacing) + size // 2
        cy = y + size // 2

        if i < full:
            draw_star(draw, (cx, cy), size // 2, TEXT_COLOR)
        elif i == full and half:
            draw_star(draw, (cx, cy), size // 2, DARK_STAR)
            gold = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            gd = ImageDraw.Draw(gold)
            draw_star(gd, (size // 2, size // 2), size // 2, TEXT_COLOR)
            mask = Image.new("L", (size, size), 0)
            ImageDraw.Draw(mask).rectangle((0, 0, size // 2, size), fill=255)
            canvas.paste(gold, (cx - size // 2, cy - size // 2), mask)
        else:
            draw_star(draw, (cx, cy), size // 2, DARK_STAR)

# =========================
# DRAW STARS, TEXT, LOGO
# =========================

stars_y = poster_y + bordered_poster.height + TEXT_GAP * 2
draw_rating_stars(canvas, RATING, CANVAS_WIDTH // 2, stars_y)

draw.text(
    (CANVAS_WIDTH // 2 - 55, stars_y + 90),
    f"{RATING}/5",
    font=text_font,
    fill=TEXT_COLOR
)

text_y = stars_y + 150 + TEXT_GAP
for line in wrapped_lines:
    w = draw.textlength(line, text_font)
    draw.text(((CANVAS_WIDTH - w) // 2, text_y), line, font=text_font, fill=WHITE)
    text_y += line_height

if LOGO_PATH:
    logo = Image.open(LOGO_PATH).convert("RGBA").resize((160, 160))
    logo_x = (CANVAS_WIDTH - 160) // 2
    logo_y = CANVAS_HEIGHT - LOGO_HEIGHT - LOGO_BOTTOM_PADDING
    canvas.paste(logo, (logo_x, logo_y), logo)

# =========================
# SAVE
# =========================

canvas.save(OUTPUT_PATH, "PNG")
print(f"Poster created successfully at {OUTPUT_PATH}.")
