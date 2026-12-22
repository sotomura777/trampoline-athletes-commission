"""Draws the two ends of the springs used as bars: the frame side and the bed side. site/assets/img/springs/*.svg.

    python3 generator/art/springs.py

The coil between them stretches with the number, so it is drawn in the page (generator/prototype/spring_art.py).
"""
from pathlib import Path

OUTPUT = Path(__file__).resolve().parents[2] / 'site/assets/img/springs'
STEEL = (('#39415a', 4.4), ('#aab3c8', 3), ('#ffffff', 1))
PAD = '''<defs><linearGradient id="p" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#4c80ff"/><stop offset=".3" stop-color="#1f4fd8"/>
<stop offset="1" stop-color="#12308f"/></linearGradient></defs><rect x="0" y="2" width="15" height="36" rx="4" fill="url(#p)"/>
<path d="M2.5 6.500H12.5" stroke="#a9c0ff" stroke-width="1.2" stroke-linecap="round"/>'''


def steel(path):
    return ''.join(f'<path d="{path}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'
                   for colour, width in STEEL)


def webbing(edge, cloth, thread):
    """The edge of the bed: a folded strap, stitched, held by the steel triangle."""
    stitches = ''.join(f'<path d="M{x} 5V35" stroke="{thread}" stroke-width="1.6" stroke-dasharray="3 2"/>' for x in (33, 42))
    return f'<rect x="28" y="2" width="19" height="36" rx="3" fill="{cloth}" stroke="{edge}" stroke-width="1.6"/>{stitches}'


def save(name, width, body):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    text = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 40" width="{width}" height="40">{body}</svg>\n'
    (OUTPUT / f'{name}.svg').write_text(text, encoding='utf-8')


def main():
    save('frame', 28, PAD + steel('M28 20H24C20 20 21 13 15.500 13C10 13 9 20 13 22'))
    ring = steel('M33 9L18 20L33 31') + steel('M0 20H9C14 20 13 14 18 14C24 14 24 23 18 24')
    save('bed', 48, ring + webbing('#aab4d2', '#ffffff', '#e60046'))
    save('bed-red', 48, ring + webbing('#a80033', '#e60046', '#ffffff'))


if __name__ == '__main__':
    main()
