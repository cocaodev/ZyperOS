#!/usr/bin/python3
"""NES: the chamber lid, the chamber and the Game Pak, as a small model drawn
on the case's cells. One unit is one cell across and up (3 mm of the real
case, 256 mm wide on 84 cells). The case is drawn front-on with its depth
going up and a little right, so the camera is: across (1, 0), up (0, -1) and
depth (0.10, -0.30) a unit, measured from the lid's strip on the top (four
rows for its 13 units)."""
import math, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import pm, px

N = 256
CAM = pm.Cam(O=(58.0, 106.0), ex=(2.0, 0.0), ey=(0.20, -0.60), ez=(0.0, -2.0))       # two fine cells a unit
T = {}              # the model's letters -> the fine palette's (set by make.py)
WORD = []           # the word's cells on the lid's front: (across, up, letter of the fine palette), set by make.py
LIGHT = pm.norm((-0.30, -0.50, 0.81))
W = 51.0            # the lid and the mouth, across
H = 9.0             # the lid's front, down
SD = 13.3           # the lid's strip on the top, deep; its far edge is the hinge
TH = 1.2            # the lid's wall
PIVOT = (0.0, SD, 0.0)
CX0, CX1 = 4.0, 47.0        # the Game Pak across (129 mm; the real one is 120)
CL, CH = 44.0, 6.0          # its length and height (133 mm, 17 mm)

OUT = pm.ramp([(0.66, 'A'), (0.25, 'w'), (-0.05, 'v'), (-0.5, 's'), (-2, 'm')])
INNER = pm.ramp([(0.66, 's'), (0.25, 'r'), (-2, 'g')])
PAK = pm.ramp([(0.66, 'v'), (0.25, 's'), (-2, 'm')])
GLYPHS = {'N': ["X..X", "XX.X", "X.XX", "X..X", "X..X"], 'i': ["X", ".", "X", "X", "X"], 'n': ["...", "...", "XX.", "X.X", "X.X"],
          't': [".X.", "XXX", ".X.", ".X.", ".XX"], 'e': ["...", "...", "XXX", "XX.", "XXX"],
          'd': ["..X", "..X", "XXX", "X.X", "XXX"], 'o': ["...", "...", "XXX", "X.X", "XXX"]}
def word_cells():
    """The word on the lid as cells (x, row)."""
    x = 0; cells = []
    for ch in 'Nintendo':
        g = GLYPHS[ch]
        cells += [(x + i, j) for i in range(len(g[0])) for j in range(5) if g[j][i] == 'X']
        x += len(g[0]) + 1
    return cells

def lid(angle):
    f = []
    # the strip on the top and the front plate: outside faces, then inside
    f += pm.poly([(0, 0), (W, 0), (W, SD), (0, SD)], 0.0, 'lid', OUT)
    f += pm.poly([(0, 0), (W, 0), (W, 3.4), (0, 3.4)], 0.0, 'lid', 'c', bias=0.004)        # the lit front edge
    f += pm.poly([(0, TH), (W, TH), (W, SD), (0, SD)], -TH, 'lid', INNER, up=False)
    P = lambda x, y, z: (x, y, z)
    f += [pm.Face([P(0, 0, -H), P(W, 0, -H), P(W, 0, 0), P(0, 0, 0)], 'lid', OUT),               # front, outside
          pm.Face([P(W, TH, -H), P(0, TH, -H), P(0, TH, -TH), P(W, TH, -TH)], 'lid', INNER),     # front, inside
          pm.Face([P(0, TH, -H), P(W, TH, -H), P(W, 0, -H), P(0, 0, -H)], 'lid', INNER),         # its lower edge
          pm.Face([P(W, SD, -TH), P(0, SD, -TH), P(0, SD, 0), P(W, SD, 0)], 'lid', INNER)]       # the hinge edge
    for x, n in ((0, -1), (W, 1)):                                                                # the two ends
        a = [P(x, 0, -H), P(x, TH, -H), P(x, TH, -TH), P(x, SD, -TH), P(x, SD, 0), P(x, 0, 0)]
        f += [pm.Face([a[0], a[1], a[2], a[5]][::n], 'lid', OUT, n=(n, 0, 0)), pm.Face([a[2], a[3], a[4], a[5]][::n], 'lid', OUT, n=(n, 0, 0))]
    f += pm.box(21.0, -1.0, -H - 1.0, 30.0, 0.0, -H + 1.0, 'lid', OUT)                            # the finger tab
    # the word, where the lid shows its face: seen flat it would be a row of specks, so it is left out
    # the word on the lid's front: the drawing's own red cells, each a small face, so the lid carries its word as it turns
    for x, z, L in (WORD if angle <= math.radians(50) else []):
        f += [pm.Face([P(x, 0, z - 0.5), P(x + 0.5, 0, z - 0.5), P(x + 0.5, 0, z), P(x, 0, z)], 'lid', '=' + L, bias=0.004)]
    return pm.xform(f, lambda p: pm.rot_x(p, angle, PIVOT)) if angle else f

def chamber():
    f = []
    P = lambda x, y, z: (x, y, z)
    f += pm.poly([(0, 0), (W, 0), (W, 60), (0, 60)], -H - 3.5, 'in', 'k')                         # the floor
    f += [pm.Face([P(0, 0, -H - 3.5), P(0, 60, -H - 3.5), P(0, 60, 0), P(0, 0, 0)], 'in', 'n'),   # the left wall
          pm.Face([P(0, 46, -H - 3.5), P(W, 46, -H - 3.5), P(W, 46, 0), P(0, 46, 0)], 'in', 'j')] # the dark far end
    # the tray's two rails
    for x in (1.5, W - 3.5):
        f += pm.box(x, 0.5, -H - 3.5, x + 2.0, 46, -H - 1.0, 'in', pm.ramp([(0.66, 'e'), (0.25, 'd'), (-2, 'n')]))
    return f

def pak(out, down):
    """The Game Pak: out = units it stands out of the mouth, down = units pressed."""
    y0 = 2.0 - out; z0 = -H + 0.5 - down
    f = pm.box(CX0, y0, z0, CX1, y0 + CL, z0 + CH, 'pak', PAK)
    P = lambda x, y, z: (x, y, z); top = z0 + CH
    # the grip ridges on the left: light and dark rows along its length
    for k in range(0, 7):
        ya = y0 + 1.5 + k * 6.667
        f += pm.poly([(CX0 + 2, ya), (CX0 + 12, ya), (CX0 + 12, ya + 3.333), (CX0 + 2, ya + 3.333)], top, 'pak', 'm', bias=0.004)
    # the label: on the top toward the grip end, and over the end
    lx0, lx1 = CX0 + 15, CX1 - 2
    f += pm.poly([(lx0, y0), (lx1, y0), (lx1, y0 + 30), (lx0, y0 + 30)], top, 'pak', 'c', bias=0.004)
    f += pm.poly([(lx0 + 2, y0 + 7), (lx1 - 2, y0 + 7), (lx1 - 2, y0 + 13.6), (lx0 + 2, y0 + 13.6)], top, 'pak', 'R', bias=0.006)
    f += pm.poly([(lx0 + 2, y0 + 17), (lx1 - 2, y0 + 17), (lx1 - 2, y0 + 23.6), (lx0 + 2, y0 + 23.6)], top, 'pak', 'n', bias=0.006)
    f += [pm.Face([P(lx0, y0, top - 3), P(lx1, y0, top - 3), P(lx1, y0, top), P(lx0, y0, top)], 'pak', 'h', bias=0.004),
          pm.Face([P(lx0 + 2, y0, top - 2), P(lx1 - 9, y0, top - 2), P(lx1 - 9, y0, top - 1), P(lx0 + 2, y0, top - 1)], 'pak', 'R', bias=0.006)]
    inside = pm.clip(f, 1, 0.0, keep_below=False); outside = pm.clip(f, 1, 0.0, keep_below=True)
    for g in inside: g.part = 'pak-in'
    return inside + outside

def window():
    P = lambda x, y, z: (x, y, z)
    faces = [pm.Face([P(0, 0, -H), P(W, 0, -H), P(W, 0, 0), P(0, 0, 0)], 'win', 'k'),
             pm.Face([P(0, 0, 0), P(W, 0, 0), P(W, SD, 0), P(0, SD, 0)], 'win', 'k')]
    g = pm.render(faces, CAM, LIGHT, N, N)
    return [[c is not None for c in row] for row in g]
WIN = window()

def pose(case, angle, out=0.0, down=3.0):
    if angle == 0 and out == 0 and down == 3.0: return [list(r) for r in case]      # at rest it is the drawing itself
    grid = pm.render(chamber() + pak(out, down) + lid(angle), CAM, LIGHT, N, N)
    for y, row in enumerate(grid):
        for x, g in enumerate(row):
            if g and g[0] in ('in', 'pak-in') and not WIN[y][x]: row[x] = None
    res = [list(r) for r in case]
    for y in range(120, 130):                                 # the finger tab under the door goes up with the lid: the front it hid shows
        for x in range(99, 120):
            if not WIN[y][x]: res[y][x] = case[y][97]
    for y, row in enumerate(grid):
        for x, g in enumerate(row):
            if g: res[y][x] = g[1][1] if g[1][0] == '=' else T[g[1]]
    # the word on a lid seen flat: each cell of the picture is red when enough of the word's cells land on it.
    # Taking one sample a cell would leave specks; this keeps each letter's strokes as bold marks
    if angle > math.radians(50) and WORD:
        hits, ys = {}, []
        for x, z, L in WORD:
            sx, sy, _ = CAM.proj(pm.rot_x((x + 0.25, 0.0, z - 0.25), angle, PIVOT)); k = (int(math.floor(sx)), int(math.floor(sy)))
            hits[k] = hits.get(k, 0) + 1; ys.append(sy)
        zs = [z for _, z, _ in WORD]; scale = (max(ys) - min(ys)) / max(1.0, (max(zs) - min(zs)) * 2)
        red = max(set(L for _, _, L in WORD), key=[L for _, _, L in WORD].count)
        for (x, y), n in hits.items():
            if n >= (2 if scale < 0.33 else 1) and grid[y][x] and grid[y][x][0] == 'lid': res[y][x] = red
    # the cell round each part: dark under it, a softer line elsewhere
    for part, same in (('pak', ('pak', 'pak-in')), ('pak-in', ('pak', 'pak-in')), ('lid', ('lid',))):
        for y, row in enumerate(grid):
            for x, g in enumerate(row):
                if not g or g[0] != part: continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    o = grid[ny][nx]
                    if o is not None and (o[0] in same or o[2] > g[2]): continue
                    if part == 'pak-in' and not WIN[ny][nx]: continue
                    if o is None and case[ny][nx] == '.': res[ny][nx] = T['k']
                    elif part == 'lid': res[ny][nx] = T['k'] if dy == 1 else T['f']
                    else: res[ny][nx] = T['k'] if (o is None or dy == 1) else T['n']
    return res
