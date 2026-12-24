#!/usr/bin/python3
"""stilltry.py KEY [OUT.png x0 y0 x1 y1 [scale]]: try the clean-up and KEY's touch.txt on a copy of the built design (work/still/KEY).
The design itself is not changed. With a box: the old drawing beside the result, with a ruler. Without: only the counts."""
import os, sys, shutil
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); import px, polish, beside
S = os.path.join(here, '..')
if __name__ == '__main__':
    key = sys.argv[1]; src = px.D(key); dst = os.path.join(px.WORK, 'still', key)
    if os.path.isdir(dst): shutil.rmtree(dst)
    os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copytree(src, dst)
    s, vb = polish.source(key); stats, n, old, new, pal = polish.run(dst, s, vb); print(key, 'changed cells', n)
    if len(sys.argv) > 6:
        im = beside.beside(dst, tuple(int(v) for v in sys.argv[3:7]), int(sys.argv[7]) if len(sys.argv) > 7 else 5); im.save(sys.argv[2]); print(sys.argv[2], im.size)
