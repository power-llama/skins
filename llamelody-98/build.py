"""Draws the Llamelody 98 skin: the picture of Llamelody behind everything, as skins did in the nineties.

    python3 build.py [FOLDER]

It takes the shapes of the Llamelody skin, beside this folder, and changes its colors and its surfaces. It
needs Pillow, to read the picture.
"""

import importlib.util
import sys
from pathlib import Path

from PIL import Image, ImageEnhance

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('llamelody', HERE.parent / 'llamelody' / 'build.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
rgb, mix = base.rgb, base.mix

LIME, LIME_LOW, YELLOW = rgb(0x39FF14), rgb(0x0E5A12), rgb(0xFFF200)
BLACK, WHITE = rgb(0x000000), rgb(0xFFFFFF)

base.LIGHT, base.FACE, base.FACE_LOW, base.DARK = rgb(0xA8B8D8), rgb(0x4A5C8C), rgb(0x1E2848), rgb(0x080C1C)
base.SHINE, base.SILVER, base.SILVER_LOW, base.STEEL = WHITE, rgb(0xD8DCE8), rgb(0x6C7490), rgb(0x20263C)
base.NAVY = rgb(0x080C1C)
base.LCD, base.LCD_DOTS = BLACK, rgb(0x0A3A10)
base.TEAL, base.TEAL_LOW = rgb(0x18A030), LIME_LOW
base.CYAN, base.GOLD, base.PINK = LIME, YELLOW, rgb(0xFF2A2A)
base.CREAM, base.CREAM_DIM = WHITE, rgb(0xA8B0C8)

# The picture goes on from the player to the equalizer, below it. Its bottom is for the playlist.
WIDTH, HEIGHT = 275, 116
PLACE = (145, 0, 865, 607)
PLAYLIST = (360, 560, 960, 643)


def picture():
    """The picture in a few colors, with the dots that the bitmaps of that time had."""
    source = Image.open(HERE / 'picture.jpg').convert('RGB')
    image = Image.new('RGB', (WIDTH, 2 * HEIGHT + 38))
    image.paste(source.crop(PLACE).resize((WIDTH, 2 * HEIGHT), Image.LANCZOS), (0, 0))
    image.paste(source.crop(PLAYLIST).resize((WIDTH, 38), Image.LANCZOS), (0, 2 * HEIGHT))
    image = ImageEnhance.Color(image).enhance(1.15)
    return image.quantize(48, dither=Image.FLOYDSTEINBERG, palette=image.quantize(48)).convert('RGB')


PICTURE = picture()

# For each bitmap, where its parts go on the picture: x, y, width, height, then the place on the picture.
EQ, PL = HEIGHT, 2 * HEIGHT
PARTS = {
    'main': [(0, 0, 275, 116, 0, 0)],
    'titlebar': [(27, y, 275, 14, 0, 0) for y in (0, 15, 29, 42, 57, 72)],
    'cbuttons': [(0, 0, 114, 18, 16, 88), (0, 18, 114, 18, 16, 88), (114, 0, 22, 16, 136, 89), (114, 16, 22, 16, 136, 89)],
    'shufrep': [part for y in (0, 15, 30, 45) for part in ((0, y, 28, 15, 210, 89), (28, y, 47, 15, 164, 89))]
    + [(x, y, 46, 12, 219, 58) for x in (0, 46) for y in (61, 73)],
    'monoster': [part for y in (0, 12) for part in ((0, y, 29, 12, 239, 41), (29, y, 27, 12, 212, 41))],
    'posbar': [(0, 0, 248, 10, 16, 72)],
    'volume': [(0, i * 15, 68, 15, 107, 57) for i in range(28)],
    'balance': [(9, i * 15, 38, 15, 177, 57) for i in range(28)],
    'eqmain': [(0, 0, 275, 116, 0, EQ), (0, 134, 275, 14, 0, EQ), (0, 149, 275, 14, 0, EQ)]
    + [part for x in (10, 69, 128, 187) for part in ((x, 119, 26, 12, 14, EQ + 18), (x + 26, 119, 32, 12, 40, EQ + 18))]
    + [(224, y, 44, 12, 217, EQ + 18) for y in (164, 176)],
    'eq_ex': [(0, y, 275, 14, 0, EQ) for y in (0, 15)],
    'pledit': [(0, 72, 125, 38, 0, PL), (126, 72, 150, 38, 125, PL), (179, 0, 25, 38, 100, PL), (205, 0, 75, 38, 60, PL)],
}
sheet = ''


def behind(x, y):
    for left, top, w, h, to_x, to_y in PARTS.get(sheet, ()):
        if left <= x < left + w and top <= y < top + h:
            return PICTURE.getpixel((min(to_x + x - left, WIDTH - 1), to_y + y - top))
    return None


def glass(c, x, y, w, h, color, part, whole=100):
    """The picture through a glass of this color."""
    for line in range(y, y + h):
        for column in range(x, x + w):
            seen = behind(column, line)
            c.set(column, line, mix(seen, color, part, whole) if seen else mix(base.FACE, color, part, whole))


flat_raised, flat_gradient, flat_screen = base.raised, base.gradient, base.screen


def raised(c, x, y, w, h, pressed=False, on=False):
    if w <= 9 or behind(x, y) is None:
        flat_raised(c, x, y, w, h, pressed, on)
        return
    glass(c, x, y, w, h, LIME if on else BLACK if pressed else WHITE, 45 if on else 40)
    if pressed:
        base.edges(c, x, y, w, h, BLACK, WHITE)
        return
    # The shine of the plastic, on the upper half.
    for line in range(y + 1, y + h // 2):
        for column in range(x + 1, x + w - 1):
            c.set(column, line, mix(c.rows[line][column], WHITE, 1, 4))
    base.edges(c, x, y, w, h, WHITE, BLACK)


def window(c, x, y, w, h):
    glass(c, x, y, w, h, BLACK, 0)
    base.edges(c, x, y, w, h, base.LIGHT, BLACK)


def window_part(c, x, y, w, h, top):
    glass(c, x, y, w, h, BLACK, 0)


def screen(c, x, y, w, h):
    """The slides let the picture through. The displays cannot: their characters come with their background."""
    if sheet in ('volume', 'balance', 'posbar'):
        glass(c, x, y, w, h, BLACK, 45)
        base.edges(c, x, y, w, h, BLACK, WHITE)
    else:
        flat_screen(c, x, y, w, h)


def bar(c, x, y, w, focused, h=14):
    glass(c, x, y, w, h, rgb(0x1020A0) if focused else BLACK, 55)
    base.edges(c, x, y, w, h, base.LIGHT, BLACK)


def weave(c, x, y, w, focused=True):
    """Three lines of chrome, in the place of the diamonds. None at the bottom, over the picture."""
    if (sheet, y) == ('main', 108) or (sheet == 'pledit' and y > 100):
        return
    for dy in (1, 3, 5):
        c.fill(x, y + dy, w, 1, WHITE if focused else base.CREAM_DIM)
        c.fill(x, y + dy + 1, w, 1, BLACK)


def pompom(c, x, y, w, h, size, color):
    """A ball of chrome."""
    middle = (size - 1) / 2
    left, top = x + (w - size) // 2, y + (h - size) // 2
    color = LIME if color[0] > 0xF8 else base.SILVER_LOW
    for dy in range(size):
        for dx in range(size):
            far = ((dx - middle) ** 2 + (dy - middle) ** 2) ** 0.5
            if far > middle + 0.3:
                continue
            shine = ((dx - middle * 0.6) ** 2 + (dy - middle * 0.5) ** 2) ** 0.5 / middle
            shade = mix(WHITE, color, int(shine * 100), 60) if shine < 0.6 else mix(color, BLACK, int(shine * 100) - 60, 110)
            c.set(left + dx, top + dy, BLACK if far > middle - 0.5 else shade)


flat_write = base.write


def write(c, text, x, y, color):
    """White labels have a shadow, or the picture would hide them."""
    if (color in (WHITE, base.CREAM_DIM) or sheet == 'monoster' and color == YELLOW) and behind(x, y):
        for dx, dy in ((1, 1), (1, 0), (0, 1), (-1, 0), (0, -1)):
            flat_write(c, text, x + dx, y + dy, BLACK)
    flat_write(c, text, x, y, color)


def gradient(c, x, y, w, h, top, bottom):
    if sheet == 'pledit' and h == 38:
        glass(c, x, y, w, h, BLACK, 0)
    else:
        flat_gradient(c, x, y, w, h, top, bottom)


base.raised, base.window, base.window_part, base.bar = raised, window, window_part, bar
base.weave, base.pompom, base.write, base.gradient = weave, pompom, write, gradient
base.screen = screen
base.portrait = lambda *_: None
base.flat_panel = lambda *_: None

base.pledit_colors = lambda: '[Text]\nNormal=#39FF14\nCurrent=#FFF200\nNormalBG=#000000\nSelectedBG=#1020A0\nFont=Arial\n'

# Each bitmap is drawn knowing which one it is.
SHEETS = {
    'main_window': 'main', 'titlebar': 'titlebar', 'cbuttons': 'cbuttons', 'shufrep': 'shufrep',
    'monoster': 'monoster', 'posbar': 'posbar', 'eqmain': 'eqmain', 'eq_ex': 'eq_ex', 'pledit': 'pledit',
}


def named(draw, name):
    def drawn(*arguments):
        global sheet
        sheet = ('balance' if arguments[0] else 'volume') if name == 'levels' else name
        colors = base.FACE, base.FACE_LOW
        if name == 'eqmain':
            # The red of the poncho, behind the sliders.
            base.FACE = base.FACE_LOW = rgb(0x4A0A1C)
        canvas = draw(*arguments)
        base.FACE, base.FACE_LOW = colors
        sheet = ''
        return canvas
    return drawn


for function, name in {**SHEETS, 'levels': 'levels'}.items():
    setattr(base, function, named(getattr(base, function), name))

if __name__ == '__main__':
    base.main(HERE if len(sys.argv) < 2 else sys.argv[1], 'llamelody-98')
