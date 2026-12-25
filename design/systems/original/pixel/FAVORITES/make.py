"""Favorites: a heart. It draws in, beats twice with the second beat smaller, and settles; a lime spark flashes on each beat.
Run from pixel/:  /usr/bin/python3 FAVORITES/make.py   then   ../../../tools/systemart-pixel.py FAVORITES"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import draw
C = {'line': ('#161b30', 'the outline'), 'red': ('#d0214a', 'the heart'), 'redhi': ('#f2587a', 'the heart, lit'), 'redlo': ('#96123c', 'the heart, in shade'),
     'shine': ('#ffd9df', 'the shine'), 'lime': ('#a6d23a', 'a spark'), 'limehi': ('#d6f277', "a spark's middle")}
CX, CY = 58.0, 60.0
def inside(x, y, s, dx=0.0, dy=0.0):
    u, v = (x - CX - dx) / s, -(y - CY - dy) / s + 0.25
    return (u * u + v * v - 1) ** 3 - u * u * v ** 3 <= 0
def spark(k, cx, cy, size):
    if size == 0: return
    a = (0, 1, 3, 5)[size]
    k.rect(cx, cy - a, cx + 1, cy + a + 1, 'lime'); k.rect(cx - a, cy, cx + a + 1, cy + 1, 'lime')
    if size >= 2: k.rect(cx - 1, cy - 1, cx + 2, cy + 2, 'limehi')
def scene(scale, s1, s2):
    s = draw.Sheet(C); R = 37.0 * scale
    k = draw.Sheet(C)
    k.where(lambda x, y: inside(x, y, R), 'red')
    k.where(lambda x, y: inside(x, y, R) and not inside(x, y, R, -5, -5), 'redlo', ('red',))
    k.where(lambda x, y: inside(x, y, R) and not inside(x, y, R, 3, 3), 'redhi', ('red',))
    sx, sy = int(CX - 0.55 * R), int(CY - 0.62 * R)                                    # the shine on the left lobe
    k.rect(sx, sy, sx + 7, sy + 2, 'shine'); k.rect(sx - 3, sy + 3, sx - 1, sy + 8, 'shine'); k.rect(sx - 1, sy + 1, sx + 1, sy + 4, 'shine')
    k.outline('line', 1); s.stamp(k)
    k = draw.Sheet(C); spark(k, 113, 20, s1); spark(k, 118, 38, s2); k.outline('line', 1); s.stamp(k)
    s.outline('line', 1); return s
loop = [('rest', (1.00, 1, 0), 1300), ('in', (0.95, 0, 0), 90), ('beat', (1.08, 3, 1), 90), ('ease', (1.03, 2, 2), 80), ('in2', (0.98, 1, 1), 80),
        ('beat2', (1.05, 2, 1), 90), ('under', (0.99, 1, 0), 100)]
poses = {n: scene(*st) for n, st, _ in loop}
box = (6, 12, 125, 114)
draw.write(os.path.dirname(os.path.abspath(__file__)), 'FAVORITES', 'Favorites', 'The heart draws in, beats twice, the second beat smaller, and settles; a lime spark flashes on each beat',
           C, poses['rest'], poses, box, 'rest', [(n, ms) for n, _, ms in loop])
print('FAVORITES', len(poses), 'poses', sum(ms for _, _, ms in loop), 'ms')
