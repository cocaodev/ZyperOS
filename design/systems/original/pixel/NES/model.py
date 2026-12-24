#!/usr/bin/env python3
"""NES: the chamber lid, the chamber and the Game Pak, as a small model drawn
on the case's cells. One unit is one cell across and up (3 mm of the real
case, 256 mm wide on 84 cells). The case is drawn front-on with its depth
going up and a little right, so the camera is: across (1, 0), up (0, -1) and
depth (0.10, -0.30) a unit, measured from the lid's strip on the top (four
rows for its 13 units).

Run it to draw every pose again (poses/*.txt and scene.json), then
design/tools/systemart-pixel.py to build the atlas. The model does not ship."""
import json, math, os, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..', '..', '..', 'tools'))
import pixelmodel as pm

CAM = pm.Cam(O=(29.0, 53.0), ex=(1.0, 0.0), ey=(0.10, -0.30), ez=(0.0, -1.0))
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
    if angle <= math.radians(60):
        for i, j in word_cells():
            x, z = 3 + i, -1.5 - j
            f += [pm.Face([P(x, 0, z - 1), P(x + 1, 0, z - 1), P(x + 1, 0, z), P(x, 0, z)], 'lid', 'R', bias=0.004)]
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
    g = pm.render(faces, CAM, LIGHT)
    return [[c is not None for c in row] for row in g]
WIN = window()

def pose(case, angle, out=0.0, down=3.0):
    grid = pm.render(chamber() + pak(out, down) + lid(angle), CAM, LIGHT)
    for y, row in enumerate(grid):
        for x, g in enumerate(row):
            if g and g[0] in ('in', 'pak-in') and not WIN[y][x]: row[x] = None
    res = [list(r) for r in case]
    for y, row in enumerate(grid):
        for x, g in enumerate(row):
            if g: res[y][x] = g[1]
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
                    if o is None and case[ny][nx] == '.': res[ny][nx] = 'k'
                    elif part == 'lid': res[ny][nx] = 'k' if dy == 1 else 'f'
                    else: res[ny][nx] = 'k' if (o is None or dy == 1) else 'n'
    return res

# The loop: its poses and its timing

case = pm.load_cells(os.path.join(here, 'case.txt'))
R = 10.0 / 3        # one row of depth
# name: lid angle (degrees), Game Pak out of the mouth (units), pressed down (units), power on
POSES = {
    'on':        (0, 0, 3, True),
    'off':       (0, 0, 3, False),
    'lid1':      (12, 0, 3, False),
    'lid2':      (38, 0, 3, False),
    'lid3':      (68, 0, 3, False),
    'lid-over':  (96, 0, 3, False),
    'lid-open':  (90, 0, 3, False),
    'pak-pop':   (90, 0, -1, False),
    'pak-up':    (90, 0, 0, False),
    'out1':      (90, 1 * R, 0, False),
    'out2':      (90, 3 * R, 0, False),
    'out3':      (90, 5 * R, 0, False),
    'out4':      (90, 7 * R, 0, False),
    'pak-half':  (90, 0, 2, False),
}
FRAMES = [('on', 700), ('off', 350), ('lid1', 70), ('lid2', 60), ('lid3', 60), ('lid-over', 80), ('lid-open', 260),
          ('pak-pop', 70), ('pak-up', 160), ('out1', 90), ('out2', 70), ('out3', 70), ('out4', 900),
          ('out3', 80), ('out2', 70), ('out1', 70), ('pak-up', 200), ('pak-half', 50), ('lid-open', 300),
          ('lid3', 80), ('lid2', 70), ('lid1', 60), ('off', 400), ('on', 1680)]

def power(g):
    """Power on: the light is red, POWER stays in (it is a latching key)."""
    def put(x, y, s):
        for i, c in enumerate(s): g[y][x + i] = c
    put(28, 73, 'L'); put(28, 74, 'L')
    put(32, 71, 'n' + 'm' * 11 + 'k'); put(32, 72, 'n' + 'w' * 11 + 'k'); put(32, 73, 'n' + 's' * 11 + 'k')
    put(32, 74, 'n' + 'sRRsRsRRsRs' + 'k'); put(32, 75, 'n' + 's' * 11 + 'k'); put(32, 76, 'n' + 's' * 11 + 'k')
    return g

def main():
    out = {}
    for name, (deg, o, d, on) in POSES.items():
        g = pose(case, math.radians(deg), o, d)
        out[name] = power(g) if on else g
    xs, ys = [], []
    for g in out.values():
        for y in range(128):
            for x in range(128):
                if g[y][x] != case[y][x]: xs.append(x); ys.append(y)
    region = [min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1]
    os.makedirs(os.path.join(here, 'poses'), exist_ok=True)
    for name, g in out.items():
        pm.save_cells(os.path.join(here, 'poses', name + '.txt'), [row[region[0]:region[0] + region[2]] for row in g[region[1]:region[1] + region[3]]])
    json.dump({'key': 'NES', 'name': 'Nintendo Entertainment System',
               'description': 'Power goes off, the chamber lid lifts, the Game Pak comes up and out, goes back in and is pressed down, the lid shuts, power on',
               'region': region, 'still': 'on', 'frames': FRAMES}, open(os.path.join(here, 'scene.json'), 'w'), indent=1)
    print('region', region, 'poses', len(out), 'ms', sum(ms for _, ms in FRAMES))

if __name__ == '__main__':
    main()
