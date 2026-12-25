"""MP4, the shelf of music and video: a cassette. Its label has a film strip, a play mark and a note.
It is pressed down a cell, its two hubs go round, fast and then slower, and stop.
Run from pixel/:  /usr/bin/python3 MP4/make.py   then   ../../../tools/systemart-pixel.py MP4"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import draw
C = {'line': ('#161b30', 'the outline, and the holes'), 'shell': ('#4a5276', 'the shell'), 'shellhi': ('#7684b3', 'the shell, lit'), 'shello': ('#333a57', 'the shell, in shade'),
     'screw': ('#aab2cf', 'a screw'), 'paper': ('#fbf2d0', 'the label'), 'paperlo': ('#d8cdaa', "the label's rule and last row"),
     'lime': ('#a6d23a', 'the film strip'), 'limelo': ('#6c9a2b', 'the film strip, in shade'), 'play': ('#6a55b8', 'the play mark'), 'note': ('#e5484d', 'the note'),
     'inside': ('#232a47', 'the window'), 'tape': ('#6b4a3a', 'tape on a reel'), 'tapelo': ('#4a3228', 'tape, in shade'), 'hub': ('#eef1f7', 'a hub'),
     'head': ('#5b648c', 'the raised head end')}
X0, X1, W0, W1 = 14, 113, 38, 89
def hub(k, cx, cy, turn):
    k.disc(cx, cy, 4.6, 'hub'); k.disc(cx, cy, 1.6, 'inside')
    for i in range(3):                                                                  # three teeth
        a = math.radians(turn + 120 * i); k.put(int(cx + 3.3 * math.cos(a)), int(cy + 3.3 * math.sin(a)), 'inside')
def scene(down, turn):
    s = draw.Sheet(C); k = draw.Sheet(C); y = 32 + down
    k.rrect(X0, y, X1, y + 63, 5, 'shello'); k.rrect(X0, y, X1 - 2, y + 61, 5, 'shellhi'); k.rrect(X0 + 2, y + 2, X1 - 2, y + 61, 4, 'shell')
    for sx, sy in ((X0 + 5, y + 5), (X1 - 6, y + 5), (X0 + 5, y + 57), (X1 - 6, y + 57)): k.rect(sx, sy, sx + 1, sy + 1, 'screw')
    k.rect(X0 + 7, y + 6, X1 - 7, y + 41, 'paper'); k.rect(X0 + 7, y + 41, X1 - 7, y + 41, 'paperlo')            # the label
    k.rect(X0 + 7, y + 6, X1 - 7, y + 12, 'lime'); k.rect(X0 + 7, y + 12, X1 - 7, y + 12, 'limelo')               # the film strip
    for hx in range(X0 + 10, X1 - 10, 7): k.rect(hx, y + 8, hx + 3, y + 10, 'line')
    k.rect(W0, y + 17, W1, y + 36, 'line'); k.rect(W0 + 1, y + 18, W1 - 1, y + 35, 'inside')                         # the window
    cy = y + 26.5
    for cx, r in ((W0 + 14.5, 10.0), (W1 - 13.5, 6.5)):
        k.disc(cx, cy, r, 'tape', ('inside',)); k.where(lambda px, py: (px - cx) ** 2 + (py - cy) ** 2 <= r * r and (px - cx) + (py - cy) > r * 0.8, 'tapelo', ('tape',))
        hub(k, cx, cy, turn)
    px, py = X0 + 13, y + 21                                                                                          # the play mark
    for i in range(9): k.rect(px + i, py + (i + 1) // 2, px + i, py + 11 - (i + 1) // 2, 'play')
    nx, ny = X1 - 21, y + 19                                                                                          # the note
    k.rect(nx + 5, ny, nx + 6, ny + 11, 'note'); k.rect(nx + 7, ny, nx + 10, ny + 2, 'note'); k.rect(nx + 9, ny + 3, nx + 10, ny + 5, 'note'); k.disc(nx + 3.5, ny + 12.5, 3.2, 'note')
    k.rect(X0 + 12, y + 38, X1 - 30, y + 38, 'paperlo')                                                               # a rule for the title
    k.trap(y + 47, y + 60, W0 - 2, W1 + 2, W0 - 6, W1 + 6, 'head')                                                   # the head end
    k.trap(y + 47, y + 47, W0 - 2, W1 + 2, W0 - 2, W1 + 2, 'shellhi')
    for hx in (W0 + 4, 63, W1 - 5): k.rect(hx, y + 53, hx + 1, y + 55, 'line')
    k.rect(54, y + 57, 57, y + 60, 'shello'); k.rect(70, y + 57, 73, y + 60, 'shello')
    k.outline('line', 1); s.stamp(k); s.outline('line', 1); return s
loop = [('rest', (0, 0), 1300), ('press', (1, 0), 90), ('a', (0, 30), 50), ('b', (0, 60), 50), ('c', (0, 90), 50), ('rest', (0, 0), 50), ('a', (0, 30), 60), ('b', (0, 60), 70),
        ('c', (0, 90), 90), ('rest', (0, 0), 110), ('a', (0, 30), 140), ('back', (0, 20), 120)]
poses = {}
for n, st, _ in loop: poses.setdefault(n, scene(*st))
box = (12, 30, 115, 98)
draw.write(os.path.dirname(os.path.abspath(__file__)), 'MP4', 'MP4', 'A cassette with a film strip, a play mark and a note on its label: it is pressed, its hubs go round, slower and slower, and stop',
           C, poses['rest'], poses, box, 'rest', [(n, ms) for n, _, ms in loop])
print('MP4', len(poses), 'poses', sum(ms for _, _, ms in loop), 'ms')
