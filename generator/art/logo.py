"""Draws the logo of the group: assets/logo/svg/*.svg, and the images made from it.

    pip install uharfbuzz cairosvg && python3 generator/art/logo.py

The round table (six athletes, two for each apparatus, around the cross of the bed) and the name with the three apparatus
that lift off under it. The letters become outlines, so no font is needed to show the logo. To change the name, change site_name in
tools/site_config.json and the words below, run it again, then generator/art/share_picture.cjs and generator/build_site.py.
"""
import json
import math
from pathlib import Path

import cairosvg
import uharfbuzz
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / 'assets/logo'
FONTS = ROOT / 'tools/fonts-src'
NAME = json.loads((ROOT / 'tools/site_config.json').read_text(encoding='utf-8'))['site_name']
SMALL_WORDS, BIG_WORDS = 'EUROPEAN TRAMPOLINE', ("ATHLETES'", 'GROUP')

NAVY, RED = '#000f3c', '#e60046'
RED_FADE, BLUE_FADE = 'url(#m)', 'url(#b)'
COLOUR = {'blue': BLUE_FADE, 'navy': NAVY, 'red': RED_FADE, 'cross': RED, 'text': NAVY}
WHITE = {'blue': '#fff', 'navy': '#9fb2ff', 'red': RED_FADE, 'cross': RED, 'text': '#fff'}
GRADIENTS = (
    '<defs><linearGradient id="m" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#e60046"/>'
    '<stop offset="1" stop-color="#e6236e"/></linearGradient><linearGradient id="b" x1="0" y1="1" x2="1" y2="0">'
    '<stop offset="0" stop-color="#0f23a0"/><stop offset="1" stop-color="#2f66ff"/></linearGradient></defs>')


# ---- brush strokes: a line that changes width along a curve

def curve_point(points, t):
    u = 1 - t
    weights = (u ** 3, 3 * u * u * t, 3 * u * t * t, t ** 3)
    return tuple(sum(weight * point[axis] for weight, point in zip(weights, points)) for axis in (0, 1))


def leaf(t):
    """Fine at both ends."""
    return math.sin(math.pi * t) ** .8


def taper(t):
    """Thick at the start, fine at the end."""
    start = (t / .12) ** .6 if t < .12 else 1
    return start * (1 - t) ** .75


def brush(points, width, colour, profile=taper, steps=26):
    left, right = [], []
    for i in range(steps + 1):
        t = i / steps
        x, y = curve_point(points, t)
        after, before = curve_point(points, min(1, t + .01)), curve_point(points, max(0, t - .01))
        dx, dy = after[0] - before[0], after[1] - before[1]
        length = math.hypot(dx, dy) or 1
        half = width * profile(t) / 2
        left.append((x - dy / length * half, y + dx / length * half))
        right.append((x + dy / length * half, y - dx / length * half))
    outline = ' L'.join(f'{x:.1f} {y:.1f}' for x, y in left + right[::-1])
    return f'<path d="M{outline}Z" fill="{colour}"/>'


def arc(centre, radius, start, end, width, colour):
    start, end = math.radians(start), math.radians(end)
    pull = 4 / 3 * math.tan((end - start) / 4) * radius
    first = (centre + radius * math.cos(start), centre + radius * math.sin(start))
    last = (centre + radius * math.cos(end), centre + radius * math.sin(end))
    return brush([first, (first[0] - pull * math.sin(start), first[1] + pull * math.cos(start)),
                  (last[0] + pull * math.sin(end), last[1] - pull * math.cos(end)), last], width, colour)


def symbol(tone):
    """The round table, in a box of 120."""
    seats = [tone[name] for name in ('blue', 'blue', 'navy', 'navy', 'red', 'red')]
    table = ''.join(arc(60, 44, i * 60 + 4, i * 60 + 54, 13, colour) for i, colour in enumerate(seats))
    return table + f'<path d="M51 60H69M60 51V69" stroke="{tone["cross"]}" stroke-width="5" stroke-linecap="round"/>'


def lanes(tone, start, end, y, rise=1.0, width=9):
    """The three apparatus under the name, lifting off at the end."""
    return (brush([(start, y), (end - 64, y), (end - 8, y - 3), (end + 18, y - 99 * rise)], width, tone['blue'])
            + brush([(start, y + 10), (end - 50, y + 10), (end + 12, y + 9), (end + 40, y - 65 * rise)], width, tone['navy'])
            + brush([(start, y + 20), (end - 38, y + 20), (end + 30, y + 21), (end + 62, y - 29 * rise)], width + 1, tone['red']))


def place(body, x, y, scale):
    return f'<g transform="translate({x} {y}) scale({scale})">{body}</g>'


# ---- words as outlines

def letters(text, x, y, size, colour, font='BlackItalic', spread=None, squeeze=None, centred=False):
    """spread: width reached by opening the space between letters. squeeze: width reached by narrowing the letters."""
    path = FONTS / f'BarlowCondensed-{font}.ttf'
    face, shaper = TTFont(path), uharfbuzz.Font(uharfbuzz.Face(path.read_bytes()))
    scale = size / face['head'].unitsPerEm
    buffer = uharfbuzz.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    uharfbuzz.shape(shaper, buffer, {'kern': True})
    natural = sum(position.x_advance for position in buffer.glyph_positions) * scale
    narrow = squeeze / natural if squeeze else 1
    gap = (spread - natural) / (len(buffer.glyph_positions) - 1) if spread else 0
    x -= (spread or squeeze or natural) / 2 if centred else 0
    glyphs, order, drawn = face.getGlyphSet(), face.getGlyphOrder(), ''
    for info, position in zip(buffer.glyph_infos, buffer.glyph_positions):
        pen = SVGPathPen(glyphs, ntos=lambda value: f'{value:.2f}'.rstrip('0').rstrip('.'))
        glyphs[order[info.codepoint]].draw(TransformPen(pen, (scale * narrow, 0, 0, -scale, x, y)))
        drawn += pen.getCommands()
        x += position.x_advance * scale * narrow + gap
    return f'<path d="{drawn}" fill="{colour}"/>'


# ---- the three ways to set the name

def main_logo(tone):
    return (place(symbol(tone), 0, 14, 1.1) + letters(SMALL_WORDS, 142, 26, 27, tone['text'], 'ExtraBoldItalic', spread=221)
            + letters(BIG_WORDS[0], 140, 80, 58, tone['text']) + letters(BIG_WORDS[1], 140, 132, 58, tone['text'])
            + lanes(tone, 140, 400, 146))


def one_line(tone):
    words = ' '.join((SMALL_WORDS, *BIG_WORDS))
    return (place(symbol(tone), 0, 0, .92) + letters(words, 124, 66, 46, tone['text'], squeeze=564)
            + lanes(tone, 124, 760, 79, .62, 6))


def stacked(tone):
    return (place(symbol(tone), 95, 0, 1.25) + letters(SMALL_WORDS, 170, 182, 27, tone['text'], 'ExtraBoldItalic', 226, centred=True)
            + letters(BIG_WORDS[0], 170, 234, 58, tone['text'], centred=True)
            + letters(BIG_WORDS[1], 170, 286, 58, tone['text'], centred=True)
            + brush([(30, 302), (120, 308), (220, 308), (310, 302)], 7, tone['blue'], leaf)
            + brush([(60, 314), (130, 319), (210, 319), (280, 314)], 6, tone['red'], leaf))


LOGOS = {'logo-A-main': (main_logo, (482, 172)), 'logo-C-one-line': (one_line, (826, 111)),
         'logo-D-stacked': (stacked, (340, 324)), 'symbol': (symbol, (120, 120))}


def save(name, box, body, picture_width=None):
    text = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {box[0]:g} {box[1]:g}" role="img" aria-label="{NAME}">'
            f'<title>{NAME}</title>{GRADIENTS}{body}</svg>')
    (OUTPUT / f'svg/{name}.svg').write_text(text, encoding='utf-8')
    if picture_width:
        cairosvg.svg2png(bytestring=text.encode(), write_to=str(OUTPUT / f'png/{name}.png'), output_width=picture_width)


def square(name, logo, tone, background, margin, picture_width=None):
    draw, (width, height) = LOGOS[logo]
    side = max(width, height) * (1 + 2 * margin)
    middle = place(draw(tone), f'{(side - width) / 2:.1f}', f'{(side - height) / 2:.1f}', 1)
    save(name, (round(side, 1), round(side, 1)), f'<rect width="100%" height="100%" fill="{background}"/>{middle}', picture_width)


def main():
    for name, (draw, box) in LOGOS.items():
        save(f'{name}-colour', box, draw(COLOUR), {'logo-A-main': 2400, 'logo-D-stacked': 1600}.get(name))
        save(f'{name}-white', box, draw(WHITE))
    square('profile-picture-white', 'logo-D-stacked', COLOUR, '#ffffff', .14, 1080)
    square('profile-picture-blue', 'logo-D-stacked', WHITE, '#0f23a0', .14, 1080)
    square('profile-picture-navy', 'logo-D-stacked', WHITE, '#000f3c', .14)
    square('icon-512-white', 'symbol', COLOUR, '#ffffff', .12)
    square('icon-512-blue', 'symbol', WHITE, '#0f23a0', .12)


if __name__ == '__main__':
    main()
