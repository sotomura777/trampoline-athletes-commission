"""Draws the three apparatus under the athlete on the athlete page and on the cards: site/assets/img/apparatus/*.svg.

    python3 generator/art/apparatus.py

Measures in metres: x along the apparatus, y away from the viewer, z above the floor. The athlete stands at x = 0, y = 0.
"""
from pathlib import Path

OUTPUT = Path(__file__).resolve().parents[2] / 'site/assets/img/apparatus'
WIDTH = 800
FEET = 46  # where the feet touch the bed, in pixels below the top of the drawing (the page overlaps the figure by as much)
DISTANCE = 9

DEFS = '''<defs>
<linearGradient id="tube" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#7b86a4"/><stop offset=".35" stop-color="#f4f6fb"/>
<stop offset="1" stop-color="#6b7592"/></linearGradient>
<linearGradient id="rail" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#f4f6fb"/><stop offset="1" stop-color="#7b86a4"/></linearGradient>
<linearGradient id="pad" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#2d62ee"/><stop offset="1" stop-color="#4c80ff"/></linearGradient>
<linearGradient id="face" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#1f4fd8"/><stop offset="1" stop-color="#12308f"/></linearGradient>
<linearGradient id="cloth" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#dfe6f7"/><stop offset="1" stop-color="#fff"/></linearGradient>
<linearGradient id="carpet" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#c4162f"/><stop offset="1" stop-color="#ec2c49"/></linearGradient>
<radialGradient id="shade">
<stop offset="0" stop-color="#000624" stop-opacity=".6"/><stop offset=".7" stop-color="#000624" stop-opacity=".35"/>
<stop offset="1" stop-color="#000624" stop-opacity="0"/></radialGradient>
</defs>'''


class Drawing:
    def __init__(self, scale, level, camera, height):
        self.scale = scale  # pixels per metre at the middle of the apparatus
        self.level = level  # height of the bed under the feet
        self.camera = camera  # how far above the bed the viewer is
        self.height = height
        self.parts = [DEFS]

    def point(self, x, y, z):
        near = DISTANCE / (DISTANCE + y)
        drop = (self.camera + self.level - z) * near - self.camera
        return WIDTH / 2 + x * self.scale * near, FEET + drop * self.scale

    def path(self, points, closed=True):
        text = 'L'.join('{:.1f} {:.1f}'.format(*self.point(*point)) for point in points)
        return f'M{text}{"Z" if closed else ""}'

    def shape(self, points, fill, more=''):
        self.parts.append(f'<path d="{self.path(points)}" fill="{fill}" {more}/>')

    def line(self, lines, colour, width, more=''):
        text = ''.join(self.path(points, False) for points in lines)
        self.parts.append(f'<path d="{text}" fill="none" stroke="{colour}" stroke-width="{width}" {more}/>')

    def flat(self, x0, x1, y0, y1, z, fill, more=''):
        self.shape([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], fill, more)

    def front(self, x0, x1, y, low, high, fill, more=''):
        self.shape([(x0, y, low), (x1, y, low), (x1, y, high), (x0, y, high)], fill, more)

    def tube(self, start, end, width, dark=False):
        self.line([[start, end]], '#3f4966', width + 1.6, 'stroke-linecap="round"')
        self.line([[start, end]], '#8d97b5' if dark else '#c3cadb', width, 'stroke-linecap="round"')
        if not dark:
            self.line([[start, end]], '#fff', width * 0.3, 'stroke-linecap="round" opacity=".85"')

    def shadow(self, x0, x1, depth):
        left, right = self.point(x0, 0, 0)[0], self.point(x1, 0, 0)[0]
        middle = self.point(0, 0, 0)[1]
        spread = (self.point(0, -depth, 0)[1] - self.point(0, depth, 0)[1]) / 2
        centre, width = (left + right) / 2, (right - left) / 2
        self.parts.append(
            f'<ellipse cx="{centre:.1f}" cy="{middle:.1f}" rx="{width:.1f}" ry="{spread:.1f}" fill="url(#shade)"/>'
        )

    def save(self, name):
        head = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {self.height}" width="{WIDTH}" height="{self.height}">'
        OUTPUT.mkdir(parents=True, exist_ok=True)
        (OUTPUT / f'{name}.svg').write_text(head + '\n'.join(self.parts) + '</svg>\n', encoding='utf-8')


def steps(start, end, count):
    return [start + (end - start) * index / count for index in range(count + 1)]


def springs(drawing, lines):
    """Tension springs: a steel body wound tight, with the coils drawn across it."""
    drawing.line(lines, '#38415c', 3.4)
    drawing.line(lines, '#e8ecf5', 2.2)
    drawing.line(lines, '#77819d', 2.2, 'stroke-dasharray=".8 1.1"')


def cloth(drawing, x0, x1, half, z, columns, rows):
    drawing.flat(x0, x1, -half, half, z, 'url(#cloth)', 'opacity=".96"')
    drawing.line([[(x, -half, z), (x, half, z)] for x in steps(x0, x1, columns)], '#9aa8cf', 0.55)
    drawing.line([[(x0, y, z), (x1, y, z)] for y in steps(-half, half, rows)], '#9aa8cf', 0.55)


def trampoline():
    drawing = Drawing(scale=114, level=1.0, camera=2.2, height=240)
    frame, side, bed, half, top = 2.6, 1.5, 2.12, 1.05, 1.0
    drawing.shadow(-3.1, 3.1, 1.75)
    for y, dark in ((side - 0.1, True), (-side + 0.1, False)):
        for x in (-1.75, 1.75):
            drawing.tube((x - 0.42, y, 0.06), (x + 0.42, y, 0.06), 6, dark)
            drawing.tube((x, y, 0.06), (x, y, top - 0.06), 8, dark)
            drawing.tube((x, y, 0.3), (x * 1.42, y, top - 0.08), 5, dark)
        drawing.tube((-1.75, y, 0.42), (1.75, y, 0.42), 4.5, dark)
    drawing.flat(-frame, frame, -side, side, top - 0.02, '#0a1550')
    ends = [(-1, y) for y in steps(-half + 0.05, half - 0.05, 17)]
    springs(drawing, [[(sign * bed, y, top), (sign * (frame - 0.1), y * 1.22, top)] for sign in (-1, 1) for _, y in ends])
    springs(drawing, [[(x, sign * half, top), (x * 1.13, sign * (side - 0.1), top)]
                          for sign in (-1, 1) for x in steps(-bed + 0.06, bed - 0.06, 36)])
    cloth(drawing, -bed, bed, half, top, 90, 30)
    mark = '#e60046'
    drawing.line([[(-bed, y, top), (bed, y, top)] for y in (-half, half)]
                     + [[(x, -half, top), (x, half, top)] for x in (-bed, bed)], '#fff', 3)
    drawing.line([[(-bed, y, top), (bed, y, top)] for y in (-0.54, 0.54)], mark, 2)
    drawing.line([[(x, -half, top), (x, half, top)] for x in (-1.08, 1.08)], mark, 2.4)
    drawing.line([[(-0.35, 0, top), (0.35, 0, top)], [(0, -0.35, top), (0, 0.35, top)]], mark, 2.8)
    inner_x, inner_y, thick = frame - 0.2, side - 0.2, top + 0.05
    drawing.flat(-frame - 0.12, frame + 0.12, inner_y, side + 0.12, thick, 'url(#pad)')
    for sign in (-1, 1):
        outer = sign * (frame + 0.12)
        drawing.shape([(sign * inner_x, -inner_y, thick), (outer, -side - 0.12, thick),
                        (outer, side + 0.12, thick), (sign * inner_x, inner_y, thick)], '#2a5ce6')
    drawing.shape([(-frame - 0.12, -side - 0.12, thick), (frame + 0.12, -side - 0.12, thick),
                    (inner_x, -inner_y, thick), (-inner_x, -inner_y, thick)], 'url(#pad)')
    drawing.front(-frame - 0.12, frame + 0.12, -side - 0.12, top - 0.07, thick, 'url(#face)')
    seams = (-1.6, -0.53, 0.53, 1.6)
    drawing.line([[(x, -side - 0.12, top - 0.07), (x, -side - 0.12, thick), (x * 0.96, -inner_y, thick)] for x in seams], '#12308f', 1.2)
    drawing.line([[(x, inner_y, thick), (x, side + 0.12, thick)] for x in seams], '#12308f', 1)
    drawing.line([[(-frame - 0.12, -side - 0.12, thick), (frame + 0.12, -side - 0.12, thick)]], '#a9c0ff', 1.4)
    drawing.save('trampoline')


def landing_mat(drawing, x0, x1, half, high):
    drawing.flat(x0, x1, -half, half, high, 'url(#pad)')
    drawing.shape([(x0, -half, 0), (x0, -half, high), (x0, half, high), (x0, half, 0)], '#173fb4')
    drawing.front(x0, x1, -half, 0, high, 'url(#face)')
    left, right, deep = x0 + 0.24, x1 - 0.24, half * 0.62
    zone = [(left, -deep, high), (left, deep, high), (right, deep, high), (right, -deep, high), (left, -deep, high)]
    drawing.line([zone], '#fff', 3, 'stroke-linejoin="round"')
    drawing.line([[(x0, -half, high), (x1, -half, high)]], '#a9c0ff', 1.4)
    drawing.line([[(x0, -half, high * 0.5), (x1, -half, high * 0.5)]], '#0c2273', 1.2)


def double_mini():
    drawing = Drawing(scale=124, level=0.7, camera=3, height=190)
    top, low, half, side = 0.7, 0.36, 0.5, 0.95
    ramp, knee, end = -2.15, -0.95, 1.12
    drawing.shadow(-2.7, 1.7, 1.3)
    drawing.flat(-2.95, -2.3, -0.5, 0.5, 0.03, 'url(#pad)')
    drawing.front(-2.95, -2.3, -0.5, 0, 0.03, '#12308f')
    landing_mat(drawing, 1.42, 2.72, 1.2, 0.3)

    def rails(offset, z):
        return [(ramp, offset, low + z), (knee, offset, top + z), (end, offset, top + z)]

    for y, dark in ((side - 0.12, True), (-side + 0.12, False)):
        drawing.tube((ramp + 0.12, y, 0.05), (end - 0.05, y, 0.05), 5, dark)
        for x, high in ((ramp + 0.2, low), (knee, top), (end - 0.12, top)):
            drawing.tube((x, y, 0.05), (x, y, high - 0.04), 7, dark)
        drawing.tube((knee, y, 0.05), (end - 0.12, y, top - 0.1), 3.6, dark)
    drawing.shape(rails(-side + 0.1, -0.02) + rails(side - 0.1, -0.02)[::-1], '#0a1550')

    def height(x):
        return top if x > knee else low + (top - low) * (x - ramp) / (knee - ramp)

    across = [x for x in steps(ramp + 0.06, end - 0.04, 40)]
    springs(drawing, [[(x, sign * half, height(x)), (x, sign * (side - 0.2), height(x))] for sign in (1, -1) for x in across])
    drawing.shape([(ramp, -half, low), (knee, -half, top), (knee, half, top), (ramp, half, low)], '#e9eefb')
    drawing.line([[(x, -half, height(x)), (x, half, height(x))] for x in steps(ramp, knee, 26)], '#9aa8cf', 0.55)
    drawing.line([[(ramp, y, low), (knee, y, top)] for y in steps(-half, half, 14)], '#9aa8cf', 0.55)
    cloth(drawing, knee, end, half, top, 46, 14)
    drawing.line([[(x, -half, top), (x, half, top)] for x in (knee, -0.42, 0.42, end)], '#e60046', 2.6)
    drawing.line([[(ramp, y, low), (knee, y, top), (end, y, top)] for y in (-half, half)], '#e60046', 1.8)
    for y, inner in ((side, side - 0.24), (-side, -side + 0.24)):
        drawing.shape(rails(y, 0.05) + rails(inner, 0.05)[::-1], '#2f66f2', 'stroke="#2f66f2" stroke-width=".6"')
    drawing.shape(rails(-side, -0.1) + rails(-side, 0.05)[::-1], 'url(#face)')
    drawing.line([[(x, -side, height(x) - 0.1), (x, -side, height(x) + 0.05), (x, -side + 0.24, height(x) + 0.05)]
                      for x in (knee, 0.08)], '#12308f', 1.2)
    drawing.line([rails(-side, 0.05)], '#a9c0ff', 1.4)
    drawing.save('double-mini')


def tumbling():
    drawing = Drawing(scale=124, level=0.34, camera=2.7, height=134)
    top, half, start, end = 0.34, 1.0, -2.8, 1.42
    drawing.shadow(-3.2, 3.2, 1.5)
    landing_mat(drawing, end + 0.03, 2.74, 1.2, 0.36)
    drawing.front(start, end, -half, 0.0, top, '#101a4a')
    joints = steps(start, end, 21)
    drawing.line([[(x, -half, 0.03), (x, -half, top - 0.08)] for x in joints], '#d9dfec', 3)
    drawing.line([[(a, -half, 0.05), (b, -half, top - 0.1)] for a, b in zip(joints, joints[1:])], '#7f8aa8', 1.4)
    drawing.front(start, end, -half, 0, 0.05, '#c3cadb')
    drawing.flat(start, end, -half, half, top, 'url(#carpet)')
    drawing.front(start, end, -half, top - 0.1, top, '#a1122a')
    drawing.line([[(x, -half, top), (x, half, top)] for x in steps(start, end, 4)[1:-1]], '#a1122a', 1.2)
    drawing.flat(start, end, -0.035, 0.035, top, '#fff')
    drawing.line([[(start, y, top), (end, y, top)] for y in (-half + 0.12, half - 0.12)], '#fff', 1.6)
    drawing.line([[(start, -half, top), (end, -half, top)]], '#ff8a9b', 1.2)
    drawing.save('tumbling')


if __name__ == '__main__':
    trampoline()
    double_mini()
    tumbling()
