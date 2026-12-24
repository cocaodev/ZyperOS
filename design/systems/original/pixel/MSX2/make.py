#!/usr/bin/python3
"""MSX2 on the fine grid. The case is the old drawing's own cells, with the slot cover shut as it is drawn.
The cover is new as a moving part: a thin lid from a small model, hinged on its rear edge (as the old picture opened it).
It falls shut when the cartridge is out and is lifted before the cartridge goes in."""
import os, sys, math
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', 'tools')); sys.path.insert(0, os.path.join(here, '..'))
import px, pm, traykit, carts2
HINGE, W, D = (159.0, 91.0), 57.0, 11.0           # the cover's rear edge (left end), its width and its depth in cells
OPEN = 78
def lid(deg):
    a = math.radians(deg)
    f = pm.box(0.0, -D, -1.0, W, 0.0, 0.0, 'lid', None)
    f[0].mat, f[1].mat = 'd', 'c'                 # the top as the case has it; the underside
    for k in f[2:]: k.mat = 'f'
    return pm.xform(f, lambda p: pm.rot_x(p, a))
def picture(shut, cart, deg, a, extra=0, lamp=None):
    """The case with the cover at deg degrees and the cartridge at a (1 = home, 0 = up, None = no cartridge)."""
    res = [row[:] for row in shut]
    if deg > 0:
        for y in range(91, 102):
            for x in range(159, 215): res[y][x] = 'a'                               # the open slot
        for x in range(166, 208): res[95][x] = res[96][x] = 'b'                     # its connector
        cam = pm.Cam(O=HINGE, ex=(1.0, 0.0), ey=(0.1, -1.0), ez=(0.0, -1.25))
        grid = pm.render(lid(deg), cam, pm.norm((-0.3, -0.5, 0.81)), 256, 256)
        cells = {(x, y) for y in range(256) for x in range(256) if grid[y][x]}
        for (x, y) in cells: res[y][x] = grid[y][x][1]
        for (x, y) in cells:
            for dx, dy in ((1, 0), (-1, 0), (0, -1)):
                if (x + dx, y + dy) not in cells and y + dy < 91: res[y + dy][x + dx] = 'k'   # its line where it stands free
    if a is not None:
        m = carts2.M['MSX2']; k = 256 / 1254; oy = int(round(m['travel'][1] * k * a)) - extra
        bx, by, bw, bh = carts2.BOUNDS['MSX2']; lip = m['lip'][0][1] * k
        for x, y, L in cart:
            Y = y + oy
            if bx * k <= x + 0.5 < (bx + bw) * k and by * k <= Y + 0.5 < lip and 0 <= Y: res[Y][x] = L
    return res
if __name__ == '__main__':
    m = dict(carts2.M['MSX2']); m.pop('mode'); shut, cart, letters = carts2.layers('MSX2', m)
    with open(os.path.join(here, 'palette.txt'), 'w') as f:
        for c, L in sorted(letters.items(), key=lambda kv: kv[1].swapcase()): f.write(f'{L} #{c[0]:02x}{c[1]:02x}{c[2]:02x}\n')
    cart = [(x, y, cart[y][x]) for y in range(256) for x in range(256) if cart[y][x] != '.']
    Pc = lambda deg, a, e=0: picture(shut, cart, deg, a, e)
    out = {'seated': Pc(OPEN, 1), 'up1': Pc(OPEN, 0.86), 'up2': Pc(OPEN, 0.55), 'up3': Pc(OPEN, 0.18), 'over': Pc(OPEN, 0, 2), 'up': Pc(OPEN, 0),
           'shut1': Pc(46, 0), 'shut2': Pc(14, 0), 'shut': Pc(0, 0), 'open1': Pc(24, 0), 'open2': Pc(58, 0), 'open-over': Pc(86, 0),
           'down1': Pc(OPEN, 0.42), 'down2': Pc(OPEN, 0.80), 'rest': Pc(OPEN, 1, 3)}
    frames = [('seated', 1000), ('up1', 70), ('up2', 60), ('up3', 60), ('over', 80), ('up', 300), ('shut1', 70), ('shut2', 60), ('shut', 900),
              ('open1', 70), ('open2', 60), ('open-over', 80), ('up', 260), ('down1', 90), ('down2', 80), ('rest', 220), ('seated', 1270), ('seated', 1270)]
    px.save(os.path.join(here, 'case.txt'), out['seated'])
    traykit.finish(here, out['seated'], out, frames, 'MSX2', 'MSX2', 'The cartridge is pulled out and the slot cover falls shut; the cover is lifted, the cartridge goes in and is seated', still='seated')
