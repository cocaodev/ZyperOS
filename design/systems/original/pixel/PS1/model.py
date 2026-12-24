#!/usr/bin/env python3
"""PlayStation: the lid, the bay under it and the disc, as a small model drawn
on the case's cells. Lengths are in lid radii. The camera is the case's own:
the lid's ring on the case gives the top's across and depth axes (a least
squares ellipse through its cells: center 71.39, 50.08; half width 23.73, half
height 15.39), the front edge gives the across slope (1 in 28), and up is the
length that makes the three axes one consistent parallel camera.

Run it to draw every pose again (poses/*.txt and scene.json), then
design/tools/systemart-pixel.py to build the atlas. The model does not ship."""
import json, math, os, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..', '..', '..', 'tools'))
import pixelmodel as pm

CAM = pm.Cam(O=(71.39, 50.08), ex=(23.40, 0.82), ey=(4.10, -15.36), ez=(0.0, -18.1))
LIGHT = pm.norm((-0.50, 0.15, 0.85))
RL = 0.985          # the lid; its outline cell lies on the case's ring
YC = 0.82           # the lid is cut flat here: its hinge line, at the case's back edge
T = 0.10            # the lid's rim height
D = 0.20            # the well under it
PIVOT = (0.0, YC, 0.0)

TOP = pm.ramp([(0.93, 'c'), (0.72, 'x'), (0.66, 't'), (0.2, 'p'), (-2, 'o')])
SIDE = pm.ramp([(0.80, 'x'), (0.30, 't'), (-0.30, 'p'), (-0.62, 'o'), (-2, 'm')])
WELL = pm.ramp([(0.30, 'g'), (-0.10, 'f'), (-0.45, 'e'), (-2, 'd')])
SHADE = {'x': 't', 't': 'p', 's': 'p', 'p': 'o', 'o': 'm', 'm': 'g', 'g': 'f', 'f': 'e', 'e': 'd', 'd': 'n', 'n': 'n',
         '1': '2', '2': '3', '3': '4', '4': '4', 'c': 't', 'h': 't', 'z': 't', 'v': 'p', 'y': '3'}
MARK = ["....RRR....",
        "....RR.RR..",
        "....RR.RR..",
        "....RR.....",
        ".YGGRRBBBBB",
        "YYYYRRGBBB.",
        "....RRG....",
        "....RR....."]
MARK_AT = (65, 49)

def lid(angle):
    f = []
    f += pm.disc(0.90, 0.0, 'lid', TOP)
    # the chamfer round the top
    o, i = pm.circle(RL, 48, -0.03), pm.circle(0.90, 48, 0.0)
    f += [pm.Face([o[k], o[(k + 1) % 48], i[(k + 1) % 48], i[k]], 'lid', TOP) for k in range(48)]
    f += pm.wall(RL, -T, -0.03, 'lid', SIDE)
    f += pm.disc(RL, -T, 'lid', SIDE, up=False, r0=RL - 0.10)
    f += pm.wall(RL - 0.10, -T, -0.04, 'lid', SIDE, outward=False)
    f += pm.disc(RL - 0.10, -0.04, 'lid', SIDE, up=False)
    f += pm.disc(0.60, -0.041, 'lid', 'p', up=False, r0=0.50, bias=0.004)    # a rib ring
    f += pm.disc(0.16, -0.041, 'lid', 'p', up=False, bias=0.004)             # the boss at the middle
    f = pm.clip(f, 1, YC)
    w = math.sqrt(RL * RL - YC * YC)
    f += [pm.Face([(-w, YC, -T), (-w, YC, -0.02), (w, YC, -0.02), (w, YC, -T)], 'lid', SIDE)]   # the flat back
    for j, row in enumerate(MARK):
        for i_, c in enumerate(row):
            if c == '.': continue
            x, y = MARK_AT[0] + i_, MARK_AT[1] + j
            q = [pm.unproject(CAM, x + a, y + b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
            f += pm.poly([(p[0], p[1]) for p in q], 0.0, 'lid', c, bias=0.004)
    return pm.xform(f, lambda p: pm.rot_x(p, angle, PIVOT)) if angle else f

def bay(spin=0.0, disc=True):
    f = []
    f += pm.disc(1.0, -T, 'bay', 's', r0=0.86)                       # the ledge the rim rests on
    f += pm.wall(1.0, -T, 0.0, 'bay', SIDE, outward=False)
    f = pm.clip(f, 1, YC)
    w = math.sqrt(1.0 - YC * YC)
    f += [pm.Face([(-w, YC, -T), (w, YC, -T), (w, YC, 0.0), (-w, YC, 0.0)], 'bay', 'g')]        # behind the hinge
    well = pm.wall(0.86, -T - D, -T, 'bay', WELL, outward=False) + pm.disc(0.86, -T - D, 'bay', 'n')
    f += pm.clip(well, 1, YC)
    zd = -T - D + 0.07
    f += pm.wall(0.10, -T - D, zd + 0.035, 'hub', 'f', n=16)
    f += pm.disc(0.10, zd + 0.035, 'hub', 'g', n=16)
    if disc:
        f += pm.disc(0.78, zd, 'disc', '2', r0=0.10)
        f += pm.disc(0.27, zd, 'disc', '3', r0=0.10, bias=0.003)
        # the light on the disc: two bright wedges; they turn with it
        for a0, wdt, letter in ((spin, 0.34, '1'), (spin + math.pi, 0.34, '1')):
            n = 6
            for k in range(n):
                a, b = a0 - wdt / 2 + wdt * k / n, a0 - wdt / 2 + wdt * (k + 1) / n
                f += pm.poly([(0.29 * math.cos(a), 0.29 * math.sin(a)), (0.77 * math.cos(a), 0.77 * math.sin(a)),
                              (0.77 * math.cos(b), 0.77 * math.sin(b)), (0.29 * math.cos(b), 0.29 * math.sin(b))], zd, 'disc', letter, bias=0.003)
    return f

def shadowed(p, angle):
    """Is p in the lid's shadow? Follow the light back to the lid's plane."""
    q = pm.rot_x(p, -angle, PIVOT); l = pm.rot_x(LIGHT, -angle)
    if abs(l[2]) < 1e-6: return False
    s = (-T / 2 - q[2]) / l[2]
    if s <= 1e-6: return False
    x, y = q[0] + s * l[0], q[1] + s * l[1]
    return x * x + y * y <= RL * RL and y <= YC

def pose(case, angle, spin=0.0, disc=True):
    grid = pm.render(bay(spin, disc) + lid(angle), CAM, LIGHT)
    for y, row in enumerate(grid):
        for x, g in enumerate(row):
            if g and g[0] != 'lid' and angle > 0.02:
                p = pm.point(CAM, g[3], x + 0.5, y + 0.5)
                if p and shadowed(p, angle): row[x] = (g[0], SHADE.get(g[1], g[1]), g[2], g[3])
    marks = pm.outline(grid, {'lid'}, case, 'f', 'k')
    out = pm.letters(grid, case, marks, 'f', 'k')
    for (x, y), part in pm.outline(grid, {'disc'}, case, 'n', 'n').items():
        if grid[y][x] is None or grid[y][x][0] in ('bay',): out[y][x] = 'n'
    return out

# The loop: its poses and its timing

case = pm.load_cells(os.path.join(here, 'case.txt'))
# name: lid angle (degrees), disc turn (radians), open key pressed
S = 0.5
POSES = {
    'closed':  (0, S, False),
    'press':   (0, S, True),
    'pop':     (7, S, True),
    'up1':     (24, S + 0.9, False),
    'up2':     (46, S + 1.7, False),
    'up3':     (63, S + 2.35, False),
    'over':    (73, S + 2.85, False),
    'back':    (66, S + 3.2 - math.pi, False),
    'open-a':  (69, S + 3.42 - math.pi, False),
    'open-b':  (69, S + 3.56 - math.pi, False),
    'open':    (69, S + 3.64 - math.pi, False),
    'down1':   (65, S + 3.64 - math.pi, False),
    'down2':   (54, S + 3.64 - math.pi, False),
    'down3':   (37, S + 3.64 - math.pi, False),
    'down4':   (19, S + 3.64 - math.pi, False),
    'down5':   (5, S + 3.64 - math.pi, False),
}
FRAMES = [('closed', 900), ('press', 130), ('pop', 60), ('up1', 60), ('up2', 60), ('up3', 70), ('over', 90), ('back', 100),
          ('open-a', 120), ('open-b', 170), ('open', 1900), ('down1', 120), ('down2', 90), ('down3', 80), ('down4', 70),
          ('down5', 60), ('closed', 1920)]
KEY_BOX = (91, 57, 103, 65)     # the open key on the case

def press(g):
    """The open key goes down a cell: its face moves, its far rim shows."""
    x0, y0, x1, y1 = KEY_BOX
    face = [[g[y][x] for x in range(x0, x1)] for y in range(y0, y1)]
    for y in range(y1 - 1, y0 + 1, -1):
        for x in range(x0, x1):
            if face[y - 1 - y0][x - x0] in 'tU' and g[y][x] in 'tU': g[y][x] = face[y - 1 - y0][x - x0]
    for x in range(x0, x1):
        if g[y0 + 1][x] in 'tU': g[y0 + 1][x] = 'o'
    return g

def main():
    out = {}
    for name, (deg, spin, key) in POSES.items():
        g = pose(case, math.radians(deg), spin)
        if key: g = press(g)
        out[name] = g
    xs, ys = [], []
    for g in out.values():
        for y in range(128):
            for x in range(128):
                if g[y][x] != case[y][x]: xs.append(x); ys.append(y)
    region = [min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1]
    os.makedirs(os.path.join(here, 'poses'), exist_ok=True)
    for name, g in out.items():
        pm.save_cells(os.path.join(here, 'poses', name + '.txt'), [row[region[0]:region[0] + region[2]] for row in g[region[1]:region[1] + region[3]]])
    json.dump({'key': 'PS1', 'name': 'PlayStation', 'description': 'The open key goes down, the lid springs up on its back hinge, the disc runs down; the lid is pushed shut',
               'region': region, 'still': 'closed', 'frames': FRAMES}, open(os.path.join(here, 'scene.json'), 'w'), indent=1)
    print('region', region, 'poses', len(out), 'ms', sum(ms for _, ms in FRAMES))

if __name__ == '__main__':
    main()
