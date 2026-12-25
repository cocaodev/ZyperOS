"""Arcade: a control panel with its stick, six buttons and a coin. The stick goes left and a button goes down,
it comes back past the middle, goes right with another button, and settles; then the coin hops and turns once.
Run from pixel/:  /usr/bin/python3 ARCADE/make.py   then   ../../../tools/systemart-pixel.py ARCADE"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import draw
C = {'line': ('#161b30', 'the outline'), 'top': ('#4f5b82', "the panel's top"), 'tophi': ('#7684b3', "the top's lit edge"), 'trim': ('#fbf2d0', "the top's trim"),
     'front': ('#333a57', "the panel's front"), 'side': ('#272c45', "the panel's side"), 'well': ('#232a47', 'a ring round a button, and the stick\'s base'),
     'shaft': ('#bcc2d3', "the stick's shaft"), 'ball': ('#e5484d', "the stick's ball"), 'ballhi': ('#ff8f8a', 'the ball, lit'), 'ballo': ('#a8263a', 'the ball, in shade'),
     'red': ('#e5484d', 'a button'), 'yel': ('#fbcf33', 'a button, and the coin'), 'lime': ('#a6d23a', 'a button'), 'blue': ('#4f86d6', 'a button'), 'pink': ('#f29ac0', 'a button'), 'vio': ('#8a6ae0', 'a button'),
     'lit': ('#fffdf0', "a button's shine, and the coin's"), 'coinlo': ('#c8922a', 'the coin, in shade')}
BUTTONS = [(71, 60, 'red'), (85, 60, 'yel'), (99, 60, 'lime'), (66, 73, 'blue'), (80, 73, 'pink'), (94, 73, 'vio')]
def panel(k):
    k.trap(50, 84, 32, 116, 14, 98, 'top'); k.trap(50, 51, 32, 116, 31, 115, 'tophi')
    k.trap(53, 53, 33, 113, 33, 113, 'trim'); k.trap(81, 81, 18, 98, 18, 98, 'trim'); k.trap(53, 81, 31, 32, 17, 18, 'trim'); k.trap(53, 81, 113, 114, 99, 100, 'trim')
    k.rect(14, 85, 98, 98, 'front'); k.rect(14, 85, 98, 85, 'tophi')
    k.trap(50, 84, 117, 119, 99, 101, 'side'); k.trap(85, 98, 99, 101, 99, 101, 'side'); k.where(lambda x, y: 99 <= x <= 120 and 62 <= y <= 99 and (x - 99) <= (y - 62) * 0.55 + 21 and (x - 99) * 1.94 + 62 >= y - 36 and x - 99 <= 20 - max(0, (y - 84)) * 1.5, 'side', (None,))
def stick(k, lean):
    bx, by = 40, 67
    k.where(lambda x, y: ((x - bx) / 8.0) ** 2 + ((y - by) / 4.5) ** 2 <= 1, 'well')
    tx, ty = bx + lean * 5, 40 + abs(lean)
    k.seg(bx, by - 1, tx, ty + 4, 3.2, 'shaft')
    k.disc(tx, ty, 8.2, 'ball'); k.where(lambda x, y: (x - tx) ** 2 + (y - ty) ** 2 <= 67 and (x - tx) + (y - ty) > 5.5, 'ballo', ('ball',))
    k.disc(tx - 3, ty - 3, 2.4, 'ballhi', ('ball',)); k.put(int(tx - 4), int(ty - 4), 'lit')
def button(k, x, y, c, down):
    k.where(lambda px, py: ((px - x) / 6.2) ** 2 + ((py - y - 1) / 4.6) ** 2 <= 1, 'well')
    yy = y - 2 + (2 if down else 0)
    k.where(lambda px, py: ((px - x) / 5.0) ** 2 + ((py - yy) / 3.6) ** 2 <= 1, c)
    if not down: k.rect(x - 3, yy - 2, x - 1, yy - 2, 'lit')
def coin(k, hop, turn):
    cx, cy = 84.0, 96.0 - hop; w = (9.5, 6.0, 2.0, 6.0)[turn]
    k.where(lambda x, y: ((x - cx) / w) ** 2 + ((y - cy) / 9.5) ** 2 <= 1, 'yel')
    k.where(lambda x, y: ((x - cx) / w) ** 2 + ((y - cy) / 9.5) ** 2 <= 1 and (x - cx) / w + (y - cy) / 9.5 > 0.75, 'coinlo', ('yel',))
    if w > 4:
        k.where(lambda x, y: 0.42 <= ((x - cx) / w) ** 2 + ((y - cy) / 9.5) ** 2 <= 0.62, 'coinlo', ('yel',)); k.rect(int(cx - w * 0.5), int(cy - 6), int(cx - w * 0.5) + 1, int(cy - 5), 'lit')
def scene(lean, down, hop, turn):
    s = draw.Sheet(C)
    k = draw.Sheet(C); panel(k)
    for i, (x, y, c) in enumerate(BUTTONS): button(k, x, y, c, i in down)
    k.outline('line', 1); s.stamp(k)
    k = draw.Sheet(C); stick(k, lean); k.outline('line', 1); s.stamp(k)
    k = draw.Sheet(C); coin(k, hop, turn); k.outline('line', 1); s.stamp(k)
    s.outline('line', 1); return s
loop = [('rest', (0, (), 0, 0), 1200), ('l1', (-1, (), 0, 0), 60), ('left', (-2, (0,), 0, 0), 220), ('l1', (-1, (), 0, 0), 50), ('over', (1, (), 0, 0), 60),
        ('right', (2, (2,), 0, 0), 220), ('r1', (1, (4,), 0, 0), 80), ('back', (-1, (4,), 0, 0), 70), ('rest', (0, (), 0, 0), 300),
        ('c1', (0, (), 6, 1), 70), ('c2', (0, (), 10, 2), 70), ('c3', (0, (), 11, 3), 80), ('c4', (0, (), 6, 0), 70), ('land', (0, (), -1, 0), 80)]
poses = {}
for n, st, _ in loop: poses.setdefault(n, scene(*st))
box = (10, 28, 122, 108)
draw.write(os.path.dirname(os.path.abspath(__file__)), 'ARCADE', 'Arcade', 'The stick goes left and right with a button each time and settles; then the coin hops and turns once',
           C, poses['rest'], poses, box, 'rest', [(n, ms) for n, _, ms in loop])
print('ARCADE', len(poses), 'poses', sum(ms for _, _, ms in loop), 'ms')
