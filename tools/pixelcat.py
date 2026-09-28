"""Genera el gato pixelado (y el ovillo) y lo inserta en index.html.

Uso (desde la raíz del repo):
    python3 tools/pixelcat.py            # actualiza index.html
    python3 tools/pixelcat.py otra.html  # u otro archivo

Cómo editar:
- Cada pose tiene dos fotogramas dibujados como mapas de caracteres:
  '#' = cuerpo (color --primary), 'e' = ojos/ovillo (color accent), '.' = vacío.
- El lienzo es de 22 × 13 píxeles; la fila 12 es el suelo.
- Si cambias el ancho (W) o el alto, ajusta también styles/styles.css
  (.cat width, --cat-h y los cálculos con var(--px)).
- Al terminar imprime los fotogramas en ASCII para revisarlos.
"""

import re, sys

W = 22

def grid(rows):
    g = [list(r.ljust(W, '.')) for r in rows]
    while len(g) < 13:
        g.insert(0, ['.'] * W)
    return g

def put(g, pts, ch='#'):
    for x, y in pts:
        g[y][x] = ch

def rects(g, ch, cls, indent):
    out = []
    for y, row in enumerate(g):
        x = 0
        while x < len(row):
            if row[x] == ch:
                s = x
                while x < len(row) and row[x] == ch:
                    x += 1
                out.append(f'<rect x="{s}" y="{y}" width="{x - s}" height="1" />')
            else:
                x += 1
    if not out:
        return ''
    inner = ''.join(out)
    return f'{indent}<g class="{cls}">{inner}</g>\n'

def svg_group(g, cls, indent):
    return (f'{indent}<g class="{cls}">\n'
            + rects(g, '#', 'px-b', indent + '  ')
            + rects(g, 'e', 'px-e', indent + '  ')
            + f'{indent}</g>\n')

# ---------- Andando ----------
walk_base = [
    "......................",
    ".............#....#...",
    "..#..........##..##...",
    ".#...........######...",
    ".#...........#e##e#...",
    ".#...........######...",
    ".#.################...",
    "..################....",
    "...###############....",
    "...##############.....",
    "", "", "",
]

def walk(offsets):
    g = grid(walk_base)
    for x, off in zip([3, 6, 12, 15], offsets):
        put(g, [(x, 10), (x + 1, 10), (x, 11), (x + 1, 11), (x + off, 12), (x + off + 1, 12)])
    return g

# ---------- Sentado (base para lamerse y jugar) ----------
sit_base = [
    "......................",
    "......................",
    "..........#....#......",
    "..........##..##......",
    "..........######......",
    "..........#e##e#......",
    ".....###..######......",
    "....############......",
    "...############.......",
    "...############.......",
    "...###########........",
    "...###########........",
    "...####....##.........",
]

def lick(paw):
    g = grid(sit_base)
    put(g, [(0, 11), (0, 12), (1, 12), (2, 12)])  # cola en el suelo
    put(g, paw)
    return g

def play(paw):
    g = grid(sit_base)
    put(g, [(4, 6), (3, 5), (2, 4), (2, 3), (3, 2)])  # cola levantada
    put(g, paw)
    return g

frames = {
    'walk': [walk([-1, 1, -1, 1]), walk([1, -1, 1, -1])],
    'lick': [lick([(15, 8), (16, 8), (16, 7), (16, 6)]),
             lick([(15, 8), (16, 8), (16, 7)])],
    'play': [play([(15, 10), (16, 10), (17, 10), (17, 11), (18, 11), (19, 11)]),
             play([(15, 8), (16, 8), (16, 7), (17, 7)])],
}

ind = '        '
cat = ''
for pose, (f1, f2) in frames.items():
    cat += f'{ind}<g class="pose pose-{pose}">\n'
    cat += svg_group(f1, 'frame f1', ind + '  ')
    cat += svg_group(f2, 'frame f2', ind + '  ')
    cat += f'{ind}</g>\n'

ball = [
    ".eeee.",
    "ee#eee",
    "e#ee#e",
    "eee#ee",
    "e#eeee",
    ".eeee.",
]
bg = [list(r) for r in ball]
yarn = rects(bg, 'e', 'px-e', '      ') + rects(bg, '#', 'px-b', '      ')

block = f'''<div class="cat-floor" aria-hidden="true">
    <svg class="yarn" viewBox="0 0 6 6" shape-rendering="crispEdges" focusable="false">
{yarn}    </svg>
    <div class="cat">
      <svg class="cat-svg" viewBox="0 0 {W} 13" shape-rendering="crispEdges" focusable="false">
{cat}      </svg>
    </div>
  </div>'''

path = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
html = open(path).read()
html, n = re.subn(r'<div class="cat-floor" aria-hidden="true">.*?\n  </div>(?=\n</body>)', block, html, flags=re.S)
assert n == 1, n
open(path, 'w').write(html)

# preview ASCII
for pose, fs in frames.items():
    for i, f in enumerate(fs):
        print(pose, i + 1)
        print('\n'.join(''.join(r) for r in f))
