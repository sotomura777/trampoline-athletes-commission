"""The coil of the springs used as bars: a steel tension spring that opens its turns when it stretches.

Drawn once in the page (SYMBOL) and repeated by every bar (BAR). The two ends are images: generator/art/springs.py.
"""
TURNS = 34
WIDTH = 1000
TOP, BOTTOM = 8.5, 31.5
TURN = WIDTH / TURNS
STILL = 'vector-effect="non-scaling-stroke" stroke-linecap="round" fill="none"'


def strands(lean, start, rising):
    """One diagonal strand per turn. The near strands rise to the right, the far ones come back down behind them."""
    first, last = (BOTTOM, TOP) if rising else (TOP, BOTTOM)
    middle = (first + last) / 2
    parts = []
    for index in range(TURNS):
        x = (index + start) * TURN
        end = x + lean * TURN
        half = (x + end) / 2
        parts.append(f'M{x:.1f} {first}C{x:.1f} {(first * 2 + middle) / 3:.1f} {half:.1f} {middle} {half:.1f} {middle}'
                     f'S{end:.1f} {(last * 2 + middle) / 3:.1f} {end:.1f} {last}')
    return ''.join(parts)


NEAR = strands(0.6, 0.2, True)
FAR = strands(0.4, 0.8, False)
SYMBOL = (
    '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>'
    f'<symbol id="coil-bar" viewBox="0 0 {WIDTH} 40" preserveAspectRatio="none">'
    f'<path d="{FAR}" stroke="#4a5370" stroke-width="3.4" {STILL}/><path d="{FAR}" stroke="#7d87a3" stroke-width="1.6" {STILL}/>'
    f'<path d="{NEAR}" stroke="#39415a" stroke-width="5" {STILL}/><path d="{NEAR}" stroke="#aab3c8" stroke-width="3.4" {STILL}/>'
    f'<path d="{NEAR}" stroke="#f4f6fb" stroke-width="0.9" {STILL}/></symbol></defs></svg>'
)
BAR = '<svg aria-hidden="true"><use href="#coil-bar" width="100%" height="100%"/></svg>'
