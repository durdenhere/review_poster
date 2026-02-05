import math
from PIL import Image, ImageDraw, ImageFont
import textwrap

# =========================
# CONFIG (EDIT THESE)
# =========================

MOVIE_POSTER_PATH = "movie.jpg"
LOGO_PATH = "logo.png"        # set to None if no logo
OUTPUT_PATH = "movie_review_poster_portrait.png"

REVIEW_TEXT = (
    "An intense and beautifully shot thriller. "
    "Strong performances and a gripping soundtrack make it unforgettable."
)

RATING = 4.5  # out of 5

CANVAS_WIDTH = 1080
CANVAS_HEIGHT = 1350

BACKGROUND_COLOR = (20, 20, 40)
TEXT_COLOR = (255, 215, 0)     # gold
WHITE = (255, 255, 255)
BORDER_THICKNESS = 10
BORDER_COLOR = (255, 215, 0)  # gold


# Fonts (update paths if needed)
TITLE_FONT_SIZE = 48
TEXT_FONT_SIZE = 44
STAR_FONT_SIZE = 70

FONT_PATH = "FELIXTI.ttf"   # use any .ttf available on your system



# =========================
# CREATE CANVAS
# =========================

BACKGROUND_IMAGE_PATH = "background.jpg"

background = Image.open(BACKGROUND_IMAGE_PATH).convert("RGB")
background = background.resize((CANVAS_WIDTH, CANVAS_HEIGHT))

canvas = background.copy()
draw = ImageDraw.Draw(canvas)


# =========================
# LOAD FONTS
# =========================

title_font = ImageFont.truetype(FONT_PATH, TITLE_FONT_SIZE)
text_font = ImageFont.truetype(FONT_PATH, TEXT_FONT_SIZE)
star_font = ImageFont.truetype(FONT_PATH, STAR_FONT_SIZE)

# =========================
# ADD MOVIE POSTER
# =========================
poster = Image.open(MOVIE_POSTER_PATH).convert("RGB")

poster_width = 500
poster_height = 650
poster = poster.resize((poster_width, poster_height))

# Create bordered poster
bordered_width = poster_width + 2 * BORDER_THICKNESS
bordered_height = poster_height + 2 * BORDER_THICKNESS

bordered_poster = Image.new(
    "RGB",
    (bordered_width, bordered_height),
    BORDER_COLOR
)

# Paste poster inside border
bordered_poster.paste(
    poster,
    (BORDER_THICKNESS, BORDER_THICKNESS)
)

poster_x = (CANVAS_WIDTH - bordered_width) // 2
poster_y = 80

canvas.paste(bordered_poster, (poster_x, poster_y))


# =========================
# ADD LOGO (OPTIONAL)
# =========================

if LOGO_PATH:
    logo = Image.open(LOGO_PATH).convert("RGBA")

    logo_width = 160
    logo_height = 160
    logo = logo.resize((logo_width, logo_height))

    # Bottom-center position
    logo_x = (CANVAS_WIDTH - logo_width) // 2
    logo_y = CANVAS_HEIGHT - logo_height - 30  # padding from bottom

    canvas.paste(logo, (logo_x, logo_y), logo)


# =========================
# DRAW STAR RATING
# =========================

def draw_star(draw, center, radius, fill):
    cx, cy = center
    points = []

    for i in range(10):
        angle = math.radians(i * 36 - 90)
        r = radius if i % 2 == 0 else radius * 0.45
        x = cx + r * math.cos(angle)
        y = cy + r * math.sin(angle)
        points.append((x, y))

    draw.polygon(points, fill=fill)

def draw_rating_stars(
    canvas,
    rating,
    center_x,
    y,
    star_size=60,
    spacing=15,
    full_color=(255, 215, 0),
    empty_color=(80, 80, 80)
):
    draw = ImageDraw.Draw(canvas)

    full = int(rating)
    half = rating - full >= 0.5

    total_width = 5 * star_size + 4 * spacing
    start_x = center_x - total_width // 2

    for i in range(5):
        cx = start_x + i * (star_size + spacing) + star_size // 2
        cy = y + star_size // 2

        if i < full:
            draw_star(draw, (cx, cy), star_size // 2, full_color)

        elif i == full and half:
            # 1. draw empty star on base
            draw_star(draw, (cx, cy), star_size // 2, empty_color)

            # 2. create transparent layer for gold star
            gold_layer = Image.new("RGBA", (star_size, star_size), (0, 0, 0, 0))
            gold_draw = ImageDraw.Draw(gold_layer)

            # draw full gold star in its own layer
            draw_star(
                gold_draw,
                (star_size // 2, star_size // 2),
                star_size // 2,
                full_color
            )

            # 3. mask LEFT half cleanly
            half_mask = Image.new("L", (star_size, star_size), 0)
            ImageDraw.Draw(half_mask).rectangle(
                (0, 0, star_size // 2, star_size),
                fill=255
            )

            # 4. composite gold half ON TOP (no bleed)
            canvas.paste(
                gold_layer,
                (cx - star_size // 2, cy - star_size // 2),
                half_mask
            )


        else:
            draw_star(draw, (cx, cy), star_size // 2, empty_color)

rating_y = poster_y + poster_height + 40

draw_rating_stars(
    canvas=canvas,
    rating=RATING,
    center_x=CANVAS_WIDTH // 2,
    y=rating_y,
    star_size=70
)

draw.text(
    (CANVAS_WIDTH // 2 - 55, rating_y + 90),
    f"{RATING}/5",
    font=text_font,
    fill=TEXT_COLOR
)


# =========================
# DRAW REVIEW TEXT
# =========================

text_start_y = rating_y + 160
margin_x = 120
max_width = CANVAS_WIDTH - margin_x * 2

wrapped_lines = textwrap.wrap(REVIEW_TEXT, width=38)

for line in wrapped_lines:
    line_width = draw.textlength(line, text_font)
    draw.text(
        ((CANVAS_WIDTH - line_width) // 2, text_start_y),
        line,
        font=text_font,
        fill=WHITE
    )
    text_start_y += TEXT_FONT_SIZE + 12

# =========================
# SAVE POSTER
# =========================

canvas.save(OUTPUT_PATH, "PNG")
print(f"Poster created successfully: {OUTPUT_PATH}")
