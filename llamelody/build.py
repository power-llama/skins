"""Draws the Llamelody skin, and packs it as llamelody.wsz.

    python3 build.py [FOLDER]

An original work: every pixel is drawn by this file. Only the places of the elements follow the format of
classic skins. It needs nothing but Python.
"""

import math
import struct
import sys
import zipfile
from pathlib import Path

# The font: 5 lines of 4 pixels, a hexadecimal digit each.
GLYPHS = {
    'a': 0x69F99,
    'b': 0xE9E9E,
    'c': 0x78887,
    'd': 0xE999E,
    'e': 0xF8E8F,
    'f': 0xF8E88,
    'g': 0x78B97,
    'h': 0x99F99,
    'i': 0xE444E,
    'j': 0x11196,
    'k': 0x9ACA9,
    'l': 0x8888F,
    'm': 0x9FF99,
    'n': 0x9DBB9,
    'o': 0x69996,
    'p': 0xE9E88,
    'q': 0x699B7,
    'r': 0xE9EA9,
    's': 0x7861E,
    't': 0xE4444,
    'u': 0x99996,
    'v': 0x999AC,
    'w': 0x99FF9,
    'x': 0x99699,
    'y': 0x9971E,
    'z': 0xF124F,
    '0': 0x6BD96,
    '1': 0x4C44E,
    '2': 0xE168F,
    '3': 0xE161E,
    '4': 0x99F11,
    '5': 0xF8E1E,
    '6': 0x68E96,
    '7': 0xF1244,
    '8': 0x69696,
    '9': 0x69716,
    '"': 0xAA000,
    '@': 0x6BB86,
    '.': 0x00004,
    ':': 0x04040,
    '(': 0x24442,
    ')': 0x42224,
    '-': 0x00E00,
    '!': 0x44404,
    '_': 0x0000F,
    '+': 0x04E40,
    '/': 0x22488,
    '[': 0x64446,
    ']': 0x62226,
    '^': 0x4A000,
    '&': 0x4A4A5,
    '%': 0x91249,
    ',': 0x00048,
    '=': 0x0E0E0,
    '$': 0x7C63E,
    '#': 0x5F5F5,
    'å': 0x60699,
    'ö': 0x90696,
    'ä': 0x9069F,
    '?': 0xE1404,
    '*': 0xA4A00,
    '\u2026': 0x0000A,
    "'": 0x44000,
    '\\': 0x88422,
}
# Characters of text.bmp, in the places of classic skins. "\0" is an empty cell.
TEXT_LINES = [
    'abcdefghijklmnopqrstuvwxyz"@\0\0 ',
    "0123456789\u2026\0:()-'!_+\\/[]^&%.=$#",
    'åöä?*',
]


def rgb(value):
    return (value >> 16, value >> 8 & 255, value & 255)


# The poncho, for the windows.
LIGHT, FACE, FACE_LOW, DARK = rgb(0xF0707C), rgb(0xC4233F), rgb(0x8E1633), rgb(0x3A0A1E)
# The headphones, for the buttons and the displays.
SHINE, SILVER, SILVER_LOW, STEEL = rgb(0xFFFFFF), rgb(0xE6E8F0), rgb(0xA3A7BA), rgb(0x565A72)
NAVY, NAVY_LIGHT = rgb(0x1E1C3C), rgb(0x3A3966)
LCD, LCD_DOTS = rgb(0x0A1426), rgb(0x18304A)
TEAL, TEAL_LOW = rgb(0x2CB5C0), rgb(0x12606E)
# The notes around her, for what is lit.
CYAN, GOLD, PINK = rgb(0x5CF0F4), rgb(0xFFC84A), rgb(0xFF5CC8)
CREAM, CREAM_DIM = rgb(0xFFF0DC), rgb(0xE09A98)
WHITE = rgb(0xFFFFFF)

NAME = 'llamelody'


class Canvas:
    def __init__(self, width, height):
        self.width, self.height = width, height
        self.rows = [[(0, 0, 0)] * width for _ in range(height)]

    def set(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.rows[y][x] = color

    def fill(self, x, y, w, h, color):
        for line in range(y, y + h):
            for column in range(x, x + w):
                self.set(column, line, color)

    def bmp(self):
        padding = bytes(-self.width * 3 % 4)
        lines = [b''.join(bytes(c[::-1]) for c in row) + padding for row in reversed(self.rows)]
        data = b''.join(lines)
        header = struct.pack('<IiiHHIIiiII', 40, self.width, self.height, 1, 24, 0, len(data), 2835, 2835, 0, 0)
        return b'BM' + struct.pack('<IHHI', 54 + len(data), 0, 0, 54) + header + data


def write(c, text, x, y, color):
    for i, char in enumerate(text):
        bits = GLYPHS.get(char, 0)
        for n in range(20):
            if bits >> (19 - n) & 1:
                c.set(x + i * 5 + n % 4, y + n // 4, color)


def text_width(text):
    return len(text) * 5 - 1


def write_centered(c, text, x, y, w, h, color):
    write(c, text, x + (w - text_width(text)) // 2, y + (h - 5) // 2, color)


def mix(a, b, part, whole):
    whole = max(whole, 1)
    part = min(max(part, 0), whole)
    return tuple(p + (q - p) * part // whole for p, q in zip(a, b))


def ramp(colors, part, whole):
    """A color of a gradient through several ones."""
    steps = len(colors) - 1
    i = min(part * steps // max(whole, 1), steps - 1)
    return mix(colors[i], colors[i + 1], part * steps - i * whole, whole)


def gradient(c, x, y, w, h, top, bottom):
    for dy in range(h):
        c.fill(x, y + dy, w, 1, mix(top, bottom, dy, h - 1))


def edges(c, x, y, w, h, top_left, bottom_right):
    c.fill(x, y, w, 1, top_left)
    c.fill(x, y, 1, h, top_left)
    c.fill(x, y + h - 1, w, 1, bottom_right)
    c.fill(x + w - 1, y, 1, h, bottom_right)


def raised(c, x, y, w, h, pressed=False, on=False):
    """A button of brushed metal, or of the glass of the headphones when it is lit."""
    if on or pressed:
        top, bottom = (TEAL_LOW, TEAL) if pressed else (TEAL, TEAL_LOW)
        gradient(c, x, y, w, h, top, bottom)
        edges(c, x, y, w, h, *((NAVY, TEAL) if pressed else (CYAN, NAVY)))
    else:
        gradient(c, x, y, w, h, SILVER, SILVER_LOW)
        edges(c, x, y, w, h, SHINE, STEEL)


def screen(c, x, y, w, h):
    c.fill(x, y, w, h, LCD)
    edges(c, x, y, w, h, DARK, LIGHT)


def window(c, x, y, w, h):
    gradient(c, x, y, w, h, FACE, FACE_LOW)
    edges(c, x, y, w, h, LIGHT, DARK)


def window_part(c, x, y, w, h, top):
    """The background of the main window from its line `top`, for what is drawn over it."""
    for dy in range(h):
        c.fill(x, y + dy, w, 1, mix(FACE, FACE_LOW, top + dy, 115))


def stamp(c, picture, x, y, color):
    for dy, line in enumerate(picture):
        for dx, char in enumerate(line):
            if char == '#':
                c.set(x + dx, y + dy, color)


# A diamond of the poncho. Five pixels wide, to go on from a tile of 25 pixels to the next.
WEAVE = ['ggggg', '..t..', '.tct.', 'tcgct', '.tct.', '..t..', 'ggggg']


def weave(c, x, y, w, focused=True):
    colors = {'g': GOLD, 't': TEAL, 'c': CREAM, '.': NAVY}
    for dy, line in enumerate(WEAVE):
        for dx in range(w):
            color = colors[line[dx % 5]]
            c.set(x + dx, y + dy, color if focused else mix(color, FACE_LOW, 3, 5))


def pompom(c, x, y, w, h, size, color):
    """A ball of wool, in the middle of a place whose corners are already drawn."""
    middle = (size - 1) / 2
    left, top = x + (w - size) // 2, y + (h - size) // 2
    for dy in range(size):
        for dx in range(size):
            across, down = dx - middle, dy - middle
            far = math.hypot(across, down)
            # Threads of wool, which all start from the middle.
            thread = int((math.atan2(down, across) / math.tau + 1) * 16 + 0.5) % 2
            if far > middle + (0.45 if thread else -0.35):
                continue
            light = (across + down) / size
            shade = mix(color, WHITE, 1, 2) if light < -0.3 else mix(color, DARK, 1, 3) if light > 0.3 else color
            if thread and far > 1.5:
                shade = mix(shade, DARK, 1, 4)
            c.set(left + dx, top + dy, shade)


CLOSE = ['#...#', '.#.#.', '..#..', '.#.#.', '#...#']
MINIMIZE = ['.....', '.....', '.....', '.....', '#####']
SHADE = ['#####', '#####', '.....', '.....', '.....']
UNSHADE = ['#####', '#...#', '#...#', '#...#', '#####']
OPTIONS = ['.....', '#####', '.###.', '..#..', '.....']
PREVIOUS = ['#...#', '#..##', '#.###', '####.', '#.###', '#..##', '#...#']
PLAY = ['#....', '###..', '####.', '#####', '####.', '###..', '#....']
PAUSE = ['##.##'] * 7
STOP = ['.....', '#####', '#####', '#####', '#####', '#####', '.....']
NEXT = ['#...#', '##..#', '###.#', '.####', '###.#', '##..#', '#...#']
EJECT = ['..#..', '.###.', '#####', '#####', '.....', '#####', '#####']
TRANSPORT = [PREVIOUS, PLAY, PAUSE, STOP, NEXT, EJECT]

# Llamelody, who laughs with her headphones on.
FACE_COLORS = {
    'K': rgb(0x1D1020), 'C': rgb(0xF7DFCB), 'D': rgb(0xDDB59C), 'W': rgb(0xFFFAF0), 'P': rgb(0xE07C84),
    'N': NAVY_LIGHT, 'S': rgb(0xC9CCD8), 'T': TEAL, 'R': rgb(0x84142F), 'G': rgb(0xFF7F93), 'B': rgb(0xFFAFA8),
    'Y': GOLD, 'E': CYAN,
}
LLAMELODY = [
    '......KK...........KK......',
    '.....KCCK.........KCCK.....',
    '.....KCPCK.......KCPCK.....',
    '.....KCPPK.......KPPCK.....',
    '.....KCPPK.KKKKK.KPPCK.....',
    '......KCPKKWWWWWKKPCK......',
    '......KNNKWWWWWWWKNNK......',
    '.....KNNKWWWWWWWWWKNNK.....',
    '....KNNKWWWDWWWWDWWKNNK....',
    '....KNKWWWDWWWWDWWWWKNK....',
    '...KNKCWWWWWWWDWWWWWCKNK...',
    '..KKNKCCWWKWWWKWWKWCCKNKK..',
    '.KSSNKCCKKCKKKCKKCKCCKNSSK.',
    'KSSNNKCCCCCCCCCCCCCCCKNNSSK',
    'KSTNNKCCKKKCCCCCKKKCCKNNTSK',
    'KSENNKCKCCCKCCCKCCCKCKNNESK',
    'KSTNNKCCCCCWWWWWCCCCCKNNTSK',
    'KSENNKCBBCWWPPPWWCBBCKNNESK',
    'KSSNNKCBBCWWWPWWWCBBCKNNSSK',
    '.KSSNKCCCKKKKKKKKKCCCKNSSK.',
    '..KKNKCCCCKRRRRRKCCCCKNKK..',
    '....KKDCCCKRGGGRKCCCDKK....',
    '......KDCCCKGGGKCCCDK......',
    '.......KKDCCKKKCCDKK.......',
    '.......KCKKDDDDDKKCK.......',
    '......KTYTKKKKKKKTYTK......',
    '......KKKKTYTYTYTKKKK......',
]


def portrait(c, x, y):
    for dy, line in enumerate(LLAMELODY):
        for dx, char in enumerate(line):
            if char != '.':
                c.set(x + dx, y + dy, FACE_COLORS[char])


def icon_button(c, x, y, icon, pressed=False):
    raised(c, x, y, 9, 9, pressed)
    stamp(c, icon, x + 2, y + 2, WHITE if pressed else NAVY)


def bar(c, x, y, w, focused, h=14):
    gradient(c, x, y, w, h, FACE if focused else mix(FACE, FACE_LOW, 2, 3), FACE_LOW)
    edges(c, x, y, w, h, LIGHT if focused else FACE, DARK)


def title_bar(c, x, y, w, title, focused, left, right):
    bar(c, x, y, w, focused)
    half = (text_width(title) + 12) // 2
    middle = w // 2
    weave(c, x + left, y + 3, middle - half - left, focused)
    weave(c, x + middle + half, y + 3, right - middle - half, focused)
    write_centered(c, title, x + 1, y + 1, w, 14, DARK)
    write_centered(c, title, x, y, w, 14, CREAM if focused else CREAM_DIM)


def main_window():
    c = Canvas(275, 116)
    window(c, 0, 0, 275, 116)
    screen(c, 9, 21, 94, 45)
    screen(c, 108, 23, 158, 13)
    screen(c, 108, 40, 20, 12)
    screen(c, 153, 40, 15, 12)
    write(c, 'kbps', 130, 44, CREAM)
    write(c, 'khz', 170, 44, CREAM)
    for y in (29, 34):
        c.fill(73, y, 2, 2, CYAN)
    weave(c, 1, 108, 273)
    portrait(c, 243, 86)
    return c


def titlebar():
    c = Canvas(344, 87)
    for y, focused in ((0, True), (15, False), (57, True), (72, False)):
        title_bar(c, 27, y, 275, NAME, focused, 18, 240)
        for x, icon in ((6, OPTIONS), (244, MINIMIZE), (254, SHADE), (264, CLOSE)):
            icon_button(c, 27 + x, y + 3, icon)
    for y, focused in ((29, True), (42, False)):
        bar(c, 27, y, 275, focused)
        write(c, NAME, 27 + 22, y + 5, CREAM if focused else CREAM_DIM)
        screen(c, 27 + 77, y + 3, 42, 9)
        screen(c, 27 + 125, y + 3, 33, 9)
        c.set(27 + 145, y + 6, GOLD)
        c.set(27 + 145, y + 8, GOLD)
        for icon, x in zip(TRANSPORT, (169, 177, 187, 196, 205, 216)):
            stamp(c, icon, 27 + x, y + 3, CREAM)
        for x, icon in ((6, OPTIONS), (244, MINIMIZE), (254, UNSHADE), (264, CLOSE)):
            icon_button(c, 27 + x, y + 3, icon)
    for icon, normal, pressed in (
        (OPTIONS, (0, 0), (0, 9)),
        (MINIMIZE, (9, 0), (9, 9)),
        (CLOSE, (18, 0), (18, 9)),
        (SHADE, (0, 18), (9, 18)),
        (UNSHADE, (0, 27), (9, 27)),
    ):
        icon_button(c, *normal, icon)
        icon_button(c, *pressed, icon, True)
    screen(c, 0, 36, 17, 7)
    for x in (17, 20, 23):
        c.fill(x, 36, 3, 7, GOLD)
    # Letters on the left of the time: the strip, then each one lit.
    letters = (('o', 3, 304, 47), ('a', 11, 312, 55), ('i', 18, 320, 62), ('d', 25, 328, 69), ('v', 33, 336, 77))
    for x in (304, 312):
        c.fill(x, 0, 8, 43, LCD)
        for letter, y, _, _ in letters:
            write(c, letter, x + 2, y + 1, TEAL if x == 304 else LCD_DOTS)
    for letter, y, x, sheet_y in letters:
        c.fill(x, sheet_y, 8, 8, LCD)
        write(c, letter, x + 2, y + 1 + 44, GOLD)
    return c


def cbuttons():
    c = Canvas(136, 36)
    for icon, x, w in ((PREVIOUS, 0, 23), (PLAY, 23, 23), (PAUSE, 46, 23), (STOP, 69, 23), (NEXT, 92, 22)):
        for y, pressed in ((0, False), (18, True)):
            raised(c, x, y, w, 18, pressed)
            stamp(c, icon, x + 9 + pressed, y + 5 + pressed, WHITE if pressed else NAVY)
    for y, pressed in ((0, False), (16, True)):
        raised(c, 114, y, 22, 16, pressed)
        stamp(c, EJECT, 122 + pressed, y + 4 + pressed, WHITE if pressed else NAVY)
    return c


def label_button(c, x, y, w, h, label, on, pressed):
    raised(c, x, y, w, h, pressed, on)
    write_centered(c, label, x, y, w, h, WHITE if on else NAVY)


def shufrep():
    c = Canvas(92, 85)
    for y, on, pressed in ((0, False, False), (15, False, True), (30, True, False), (45, True, True)):
        label_button(c, 0, y, 28, 15, 'rep', on, pressed)
        label_button(c, 28, y, 47, 15, 'shuffle', on, pressed)
    for y, on in ((61, False), (73, True)):
        for x, pressed in ((0, False), (46, True)):
            label_button(c, x, y, 23, 12, 'eq', on, pressed)
            label_button(c, x + 23, y, 23, 12, 'pl', on, pressed)
    return c


def monoster():
    c = Canvas(56, 24)
    for y, color in ((0, GOLD), (12, DARK)):
        window_part(c, 0, y, 56, 12, 41)
        write(c, 'stereo', 0, y + 3, color)
        write(c, 'mono', 33, y + 3, color)
    return c


def numbers():
    """Digits of a seven-segment display, as nums_ex.bmp: 0 to 9, blank, minus."""
    segments = (0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F, 0, 0x40)
    places = (
        (2, 0, 5, 2), (7, 1, 2, 5), (7, 7, 2, 5), (2, 11, 5, 2), (0, 7, 2, 5), (0, 1, 2, 5), (2, 5, 5, 2),
    )
    c = Canvas(108, 13)
    c.fill(0, 0, 108, 13, LCD)
    for n, lit in enumerate(segments):
        for i, (x, y, w, h) in enumerate(places):
            if lit >> i & 1:
                c.fill(n * 9 + x, y, w, h, CYAN)
        # A space between two digits.
        c.fill(n * 9 + 8, 0, 1, 13, LCD)
    return c


def playpaus():
    c = Canvas(42, 9)
    c.fill(0, 0, 42, 9, LCD)
    for i, icon in enumerate((PLAY, PAUSE, STOP)):
        stamp(c, icon, i * 9 + 2, 1, PINK)
    c.fill(36, 3, 2, 3, GOLD)
    c.fill(39, 3, 2, 3, TEAL_LOW)
    return c


def posbar():
    c = Canvas(307, 10)
    screen(c, 0, 0, 248, 10)
    c.fill(3, 4, 242, 2, LCD_DOTS)
    for x, pressed in ((248, False), (278, True)):
        raised(c, x, 0, 29, 10, pressed)
        for dx in (11, 14, 17):
            c.fill(x + dx, 3, 1, 4, WHITE if pressed else NAVY)
    return c


def levels(from_center):
    """Slides with 28 levels. `from_center`: a balance, 38 pixels wide at the 9th."""
    left, width = (9, 38) if from_center else (0, 68)
    c = Canvas(68, 433)
    for level in range(28):
        y = level * 15
        window_part(c, 0, y, 68, 15, 57)
        screen(c, left, y + 3, width, 7)
        inside = width - 2
        lit = inside * level // 27
        start = left + 1 + ((inside - lit) // 2 if from_center else 0)
        c.fill(start, y + 4, lit, 5, ramp((TEAL, GOLD, PINK), level, 27))
    for x, pressed in ((15, False), (0, True)):
        # What is behind the pompom: the slide between two pieces of the window.
        window_part(c, x, 422, 14, 11, 58)
        c.fill(x, 424, 14, 7, LCD)
        c.fill(x, 424, 14, 1, DARK)
        c.fill(x, 430, 14, 1, LIGHT)
        pompom(c, x, 422, 14, 11, 11, rgb(0xFFE08A) if pressed else rgb(0xF4A62A))
    return c


def text_sheet():
    c = Canvas(155, 18)
    c.fill(0, 0, 155, 18, LCD)
    for row, line in enumerate(TEXT_LINES):
        write(c, line, 0, row * 6, GOLD)
    return c


def flat_panel(c, x, y, w, h, color):
    c.fill(x, y, w, h, color)


def eqmain():
    c = Canvas(275, 315)
    face = mix(FACE, FACE_LOW, 1, 2)
    window(c, 0, 0, 275, 116)
    # Flat, as the sliders are drawn at several places.
    flat_panel(c, 1, 14, 273, 101, face)
    write(c, '+12db', 41, 40, CREAM)
    write(c, '0db', 51, 67, CREAM)
    write(c, '-12db', 41, 95, CREAM)
    write(c, 'preamp', 13, 105, CREAM)
    for i, band in enumerate(('60', '170', '310', '600', '1k', '3k', '6k', '12k', '14k', '16k')):
        write_centered(c, band, 76 + i * 18, 104, 18, 7, CREAM)
    screen(c, 85, 16, 115, 21)
    for y, focused in ((134, True), (149, False)):
        title_bar(c, 0, y, 275, NAME + ' equalizer', focused, 8, 250)
        icon_button(c, 254, y + 3, SHADE)
        icon_button(c, 264, y + 3, CLOSE)
    icon_button(c, 0, 116, CLOSE)
    icon_button(c, 0, 125, CLOSE, True)
    for x, on, pressed in ((10, False, False), (69, True, False), (128, False, True), (187, True, True)):
        label_button(c, x, 119, 26, 12, 'on', on, pressed)
        label_button(c, x + 26, 119, 32, 12, 'auto', on, pressed)
    for y, pressed in ((164, False), (176, True)):
        raised(c, 224, y, 44, 12, pressed)
        write_centered(c, 'presets', 224, y, 44, 12, WHITE if pressed else NAVY)
        c.fill(0, y, 11, 11, face)
        c.fill(3, y, 6, 11, LCD)
        pompom(c, 0, y, 11, 11, 11, GOLD if pressed else TEAL)
    for level in range(28):
        x, y = 13 + level % 14 * 15, 164 + level // 14 * 65
        c.fill(x, y, 15, 65, face)
        screen(c, x + 4, y, 6, 63)
        lit = 61 * level // 27
        c.fill(x + 5, y + 62 - lit, 4, lit, ramp((TEAL, GOLD, PINK), level, 27))
    c.fill(0, 294, 113, 19, LCD)
    for x in range(0, 113, 12):
        c.fill(x, 294, 1, 19, LCD_DOTS)
    for y in range(19):
        c.set(115, 294 + y, ramp((PINK, GOLD, CYAN), y, 18))
    c.fill(0, 314, 113, 1, TEAL_LOW)
    return c


def eq_ex():
    c = Canvas(275, 56)
    for y, focused in ((0, True), (15, False)):
        bar(c, 0, y, 275, focused)
        write(c, 'equalizer', 8, y + 5, CREAM if focused else CREAM_DIM)
        screen(c, 60, y + 3, 99, 9)
        screen(c, 163, y + 3, 45, 9)
        icon_button(c, 254, y + 3, UNSHADE)
        icon_button(c, 264, y + 3, CLOSE)
    for x in (1, 4, 7, 11, 14, 17):
        c.fill(x, 30, 3, 7, GOLD)
    icon_button(c, 1, 38, SHADE, True)
    icon_button(c, 1, 47, UNSHADE, True)
    icon_button(c, 11, 38, CLOSE)
    icon_button(c, 11, 47, CLOSE, True)
    return c


def menu_button(c, x, y, label, lit):
    raised(c, x, y, 22, 18, on=lit)
    write_centered(c, label, x, y, 22, 18, WHITE if lit else NAVY)


def pledit():
    c = Canvas(280, 186)
    for y, focused in ((0, True), (21, False)):
        for x, w in ((0, 25), (26, 100), (127, 25), (153, 25)):
            gradient(c, x, y, w, 20, FACE if focused else mix(FACE, FACE_LOW, 2, 3), FACE_LOW)
            c.fill(x, y, w, 1, LIGHT if focused else FACE)
            c.fill(x, y + 19, w, 1, DARK)
        c.fill(0, y, 1, 20, LIGHT)
        c.fill(177, y, 1, 20, DARK)
        weave(c, 5, y + 3, 20, focused)
        weave(c, 127, y + 3, 25, focused)
        title = NAME + ' playlist'
        write_centered(c, title, 27, y + 1, 100, 14, DARK)
        write_centered(c, title, 26, y, 100, 14, CREAM if focused else CREAM_DIM)
        icon_button(c, 157, y + 3, SHADE)
        icon_button(c, 167, y + 3, CLOSE)
    # Sides.
    c.fill(0, 42, 12, 29, FACE_LOW)
    c.fill(0, 42, 1, 29, LIGHT)
    c.fill(11, 42, 1, 29, DARK)
    c.fill(31, 42, 20, 29, FACE_LOW)
    c.fill(31, 42, 1, 29, LIGHT)
    c.fill(35, 42, 10, 29, LCD)
    c.fill(50, 42, 1, 29, DARK)
    icon_button(c, 52, 42, CLOSE, True)
    icon_button(c, 62, 42, SHADE, True)
    icon_button(c, 150, 42, UNSHADE, True)
    for x, pressed in ((52, False), (61, True)):
        raised(c, x, 53, 8, 18, pressed)
        for y in (59, 61, 63):
            c.fill(x + 2, y, 4, 1, WHITE if pressed else NAVY)
    # Windowshade mode.
    for x, y, w in ((72, 42, 25), (72, 57, 25), (99, 42, 50), (99, 57, 50)):
        gradient(c, x, y, w, 14, FACE, FACE_LOW)
        c.fill(x, y, w, 1, LIGHT)
        c.fill(x, y + 13, w, 1, DARK)
        c.fill(x, y + 3, w, 9, LCD)
    c.fill(72, 42, 1, 14, LIGHT)
    c.fill(73, 45, 3, 9, FACE)
    for y in (42, 57):
        c.fill(119, y + 1, 29, 12, FACE_LOW)
        # Changes the width.
        for i in range(4):
            c.fill(122 + i, y + 4 + i, 1, 7 - 2 * i, CREAM)
        c.fill(148, y, 1, 14, DARK)
        icon_button(c, 128, y + 3, UNSHADE)
        icon_button(c, 138, y + 3, CLOSE)
    # Bottom.
    for x, y, w in ((0, 72, 125), (126, 72, 150), (179, 0, 25), (205, 0, 75)):
        gradient(c, x, y, w, 38, FACE, FACE_LOW)
        c.fill(x, y, w, 1, DARK)
        weave(c, x, y + 31, w)
    c.fill(0, 72, 1, 38, LIGHT)
    c.fill(275, 72, 1, 38, DARK)
    # Around the 72 x 16 pixels of the visualizer.
    screen(c, 206, 11, 74, 18)
    for i, label in enumerate(('add', 'rem', 'sel', 'misc')):
        menu_button(c, 14 + i * 29, 80, label, False)
    menu_button(c, 232, 80, 'list', False)
    screen(c, 130, 80, 96, 10)
    screen(c, 188, 92, 38, 10)
    c.set(210, 96, GOLD)
    c.set(210, 98, GOLD)
    for i, icon in enumerate(TRANSPORT):
        stamp(c, icon, 133 + i * 9, 94, CREAM)
    for i in range(4):
        for j in range(i + 1):
            c.set(272 - j * 2, 95 + i * 2, CREAM)
    # Arrows of the scroll bar.
    stamp(c, ['..#..', '.###.', '#####'], 263, 75, CREAM)
    stamp(c, ['#####', '.###.', '..#..'], 263, 80, CREAM)
    menus = (
        ('url', 'dir', 'file'), ('all', 'crop', 'sel', 'misc'), ('inv', 'zero', 'all'),
        ('sort', 'info', 'opts'), ('new', 'save', 'load'),
    )
    columns = ((0, 23, 48), (54, 77, 100), (104, 127, 150), (154, 177, 200), (204, 227, 250))
    for labels, (normal, lit, side) in zip(menus, columns):
        for i, label in enumerate(labels):
            menu_button(c, normal, 111 + i * 19, label, False)
            menu_button(c, lit, 111 + i * 19, label, True)
        c.fill(side, 111, 3, len(labels) * 18, GOLD)
    return c


def gen():
    """The frame of generic windows, and the letters of their titles."""
    c = Canvas(194, 109)
    c.fill(0, 0, 194, 109, LCD)
    for y, focused, letters_y in ((0, True, 88), (21, False, 96)):
        color = CREAM if focused else CREAM_DIM
        face = FACE if focused else mix(FACE, FACE_LOW, 2, 3)
        for x in (0, 26, 52, 78, 104, 130):
            c.fill(x, y, 25, 20, face)
            c.fill(x, y, 25, 1, LIGHT)
            c.fill(x, y + 19, 25, 1, DARK)
        for x, w in ((5, 20), (26, 25), (78, 25), (104, 25), (130, 10)):
            weave(c, x, y + 3, w, focused)
        c.fill(0, y, 1, 20, LIGHT)
        c.fill(154, y, 1, 20, DARK)
        icon_button(c, 144, y + 3, CLOSE)
        for i in range(26):
            c.fill(1 + i * 6, letters_y, 5, 7, face)
            write(c, chr(ord('a') + i), 1 + i * 6, letters_y, color)
    icon_button(c, 148, 42, CLOSE, True)
    for x, y, w in ((0, 42, 125), (0, 57, 125), (127, 72, 25)):
        c.fill(x, y, w, 14, FACE_LOW)
        c.fill(x, y, w, 1, DARK)
        c.fill(x, y + 13, w, 1, DARK)
    # The sides go on along the bottom.
    for x, h in ((127, 29), (158, 24)):
        c.fill(x, 42, 11, h, FACE_LOW)
        c.fill(x, 42, 1, h, LIGHT)
        c.fill(x + 10, 42, 1, h, DARK)
    for x, h in ((139, 29), (170, 24)):
        c.fill(x, 42, 8, h, FACE_LOW)
        c.fill(x + 7, 42, 1, h, DARK)
    c.fill(0, 42, 1, 14, LIGHT)
    c.fill(124, 57, 1, 14, DARK)
    return c


def genex():
    """Buttons, scroll bars and colors of generic windows."""
    c = Canvas(112, 59)
    c.fill(0, 0, 112, 59, FACE_LOW)
    for y, pressed in ((0, False), (15, True)):
        raised(c, 0, y, 47, 15, pressed)
    for x, pressed in ((0, False), (14, False), (28, True), (42, True)):
        for y in (31, 45):
            raised(c, x, y, 14, 14, pressed)
    raised(c, 56, 31, 14, 28)
    raised(c, 70, 31, 14, 28, True)
    raised(c, 84, 31, 28, 14)
    raised(c, 84, 45, 28, 14, True)
    items, window_color, selected = rgb(0x1A1D38), rgb(0x3E1024), rgb(0x12606E)
    colors = (
        # Items, window, button, text and dividers.
        items, CREAM, window_color, NAVY, CREAM, FACE, selected,
        # Headers of lists.
        FACE_LOW, CREAM, LIGHT, DARK, GOLD, window_color,
        # Scroll bars, at rest then pressed.
        SILVER, SILVER_LOW, GOLD, window_color, DARK,
        # The chosen item, in a window that has the focus or not.
        items, GOLD, CREAM, selected,
    )
    for i, color in enumerate(colors):
        c.set(48 + i * 2, 0, color)
    return c


def viscolor():
    bars = [ramp((PINK, GOLD, CYAN, TEAL), i, 15) for i in range(16)]
    wave = [mix(WHITE, CYAN, i, 4) for i in range(5)]
    colors = [LCD, LCD_DOTS, *bars, *wave, WHITE]
    return ''.join('%d,%d,%d,\n' % color for color in colors)


def pledit_colors():
    colors = {'Normal': rgb(0x8FE3E6), 'Current': GOLD, 'NormalBG': LCD, 'SelectedBG': rgb(0x7A1838)}
    lines = [f'{name}=#%02X%02X%02X\n' % color for name, color in colors.items()]
    return '[Text]\n' + ''.join(lines) + 'Font=Arial\n'


def main(folder, name):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    assert all(len(line) == 27 for line in LLAMELODY)
    files = {
        'main': main_window(), 'titlebar': titlebar(), 'cbuttons': cbuttons(), 'shufrep': shufrep(),
        'monoster': monoster(), 'nums_ex': numbers(), 'playpaus': playpaus(), 'posbar': posbar(),
        'volume': levels(False), 'balance': levels(True), 'text': text_sheet(), 'eqmain': eqmain(),
        'eq_ex': eq_ex(), 'pledit': pledit(), 'gen': gen(), 'genex': genex(),
    }
    files = {f'{sheet}.bmp': canvas.bmp() for sheet, canvas in files.items()}
    files['viscolor.txt'] = viscolor().encode()
    files['pledit.txt'] = pledit_colors().encode()
    with zipfile.ZipFile(folder / f'{name}.wsz', 'w', zipfile.ZIP_DEFLATED) as skin:
        for file, data in files.items():
            # A fixed date: the same source gives the same file.
            entry = zipfile.ZipInfo(file, (1980, 1, 1, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            skin.writestr(entry, data)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent, 'llamelody')
