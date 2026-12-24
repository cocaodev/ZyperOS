#!/usr/bin/python3
"""Sega CD (the first model, under the Genesis) on the fine grid: the drawing's own cells, and the tray's loop."""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', 'tools'))
import px, traykit, fit, acts
LED, SAT = None, 40        # the access light's place on the case
if __name__ == '__main__':
    pal = fit.start(here, '1 #e4e7ee  disc, lit\n2 #bfc6d4  disc\n3 #949cb0  disc, shade\n')
    import polish
    px.save(os.path.join(here, 'case.txt'), polish.case(px.load(os.path.join(here, 'draft-case.txt')), here, 'SEGACD'))
    low = [L for L in pal if L.islower()]; N = lambda h: fit.near(pal, h, low)
    # the door is the part inside the outlined frame on the case; the tray is narrower than its door
    CFG = dict(door=(44, 151, 137, 167), slant=-0.4, rows=0.55, length=88.0, thick=6.0, tray_z=12.0, inset=14.0, door_thick=2.0, in_frame=True,
               door_ramp=[(0.7, N('#5d5e77')), (0.4, N('#484a61')), (0.1, N('#42424f')), (-2, N('#373742'))],
               disc_r=30.0, disc_at=34.0, top_letter=N('#5d5e77'), front_letter=N('#484a61'), side_letter=N('#373742'), well_letter=N('#42424f'), slot=N('#14171f'), k=N('#14171f'), line=N('#2b2e3c'))
    t = traykit.DoorTray(here, CFG)
    led = acts.Pal(here).lamp(t.case, LED, '#ff5a4a', 'access light, on', sat=SAT) if LED else None
    P = {'closed': (0, 0), 'door1': (40, 0), 'door2': (75, 2), 'flat': (90, 4), 'out1': (90, 10), 'out2': (90, 18), 'out3': (90, 26), 'out4': (90, 32), 'open': (90, 34)}
    out = {n: t.pose(a, r) for n, (a, r) in P.items()}
    go = [('door1', 80), ('door2', 70), ('flat', 80), ('out1', 80), ('out2', 80), ('out3', 80), ('out4', 110)]
    frames = [('closed', 800)] + go + [('open', 1800)] + [(n, ms) for n, ms in reversed(go)]
    if led:
        out['read'] = t.pose(0, 0, touch=led)
        frames += [('closed', 220), ('read', 140), ('closed', 120), ('read', 140), ('closed', 120), ('read', 260)]
    rest = 6000 - sum(ms for _, ms in frames)
    frames += [('closed', rest // 2), ('closed', rest - rest // 2)] if rest > 2000 else [('closed', rest)]
    traykit.finish(here, t.case, out, frames, 'SEGACD', 'Sega CD', 'The door folds down, the tray comes out over it with its disc and goes back in, the door shuts; the access light reads the disc')
