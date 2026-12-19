"""Render every page of the backup and of the organized marinelife.svg (by page box),
and compare them pixel by pixel. Usage: check_organize.py <backup.svg>"""
import os, re, sys, subprocess
import numpy as np
from PIL import Image
INK = '/Applications/Inkscape.app/Contents/MacOS/inkscape'
NEW = os.path.expanduser('~/Documents/marinelife.svg')
OLD = sys.argv[1]
D = os.path.expanduser('~/claude-work/marine/check/cmp'); os.makedirs(D, exist_ok=True)
PX = 96 / 25.4

def boxes(path):
    s = open(path, encoding='utf-8').read()
    out = []
    for p in re.findall(r'<inkscape:page\b[^>]*/>', s):
        g = lambda a: float(re.search(r'\b' + a + r'="([^"]+)"', p).group(1))
        out.append((re.search(r'\bid="([^"]+)"', p).group(1), g('x'), g('y'), g('width'), g('height')))
    return out

def render(path, tag, bx):
    acts = ''
    for pid, x, y, w, h in bx:
        acts += (f'export-area:{x*PX:.3f}:{y*PX:.3f}:{(x+w)*PX:.3f}:{(y+h)*PX:.3f};export-width:240;'
                 f'export-background:white;export-background-opacity:1;export-filename:{D}/{tag}-{pid}.png;export-do;')
    subprocess.run([INK, path, f'--actions={acts}'], capture_output=True)

old, new = boxes(OLD), boxes(NEW)
render(OLD, 'old', old); render(NEW, 'new', new)
print('new order:', [p[0] for p in new][:10], '...', [p[0] for p in new][-2:])
worst = []
for pid, *_ in old:
    a = np.asarray(Image.open(f'{D}/old-{pid}.png').convert('L'), np.int16)
    b = np.asarray(Image.open(f'{D}/new-{pid}.png').convert('L'), np.int16)
    if a.shape != b.shape: worst.append((999, pid)); continue
    worst.append((int((abs(a - b) > 40).sum()), pid))
worst.sort(reverse=True)
print('pages compared', len(worst), '| most changed pixels:', worst[:6])
