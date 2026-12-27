"""Number every interior page of marinelife.svg 1-64, straight through (Swan, 2026-12-24).

Interior = Inkscape pages 3-66: the six front pages, the six Did you know? pages,
then the 52 animals (Shark is page 13). The animals' old numbers (1-52) are part of
the traced frame paths, so they cannot be retyped: each is found on the rendered
page, covered with a white patch, and the new number written on top. Everything
goes in one new layer, 'Page numbers'. Usage: page_numbers.py [--apply]"""
import os, re, sys, shutil, time, subprocess
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
INK = '/Applications/Inkscape.app/Contents/MacOS/inkscape'
DOC = os.path.expanduser('~/Documents/marinelife.svg')
D = os.path.expanduser('~/claude-work/marine/check/pnum2'); os.makedirs(D, exist_ok=True)
PX = 96 / 25.4
X0, X1, Y0, Y1 = 80.0, 140.0, 262.0, 285.75        # search box, mm from the page's top left
RES = 40                                              # px per mm
APPLY = '--apply' in sys.argv

out = subprocess.run(['osascript', '-e', 'tell application "System Events" to get name of every window of process "inkscape"'],
                     capture_output=True, text=True).stdout
assert 'marinelife' not in out, 'marinelife.svg is open in Inkscape: close it first'
s = open(DOC, encoding='utf-8').read()
assert 'inkscape:label="Page numbers"' not in s, 'already numbered'
pages = []
for p in re.findall(r'<inkscape:page\b[^>]*/>', s):
    g = lambda a: float(re.search(r'\b' + a + r'="([^"]+)"', p).group(1))
    pages.append((g('x'), g('y'), g('width'), g('height')))
assert len(pages) == 66
interior = pages[2:]                                  # 64 pages; index i -> page number i+1
animals = list(range(12, 64))

acts = ''
for i in animals:
    x, y = interior[i][:2]
    acts += (f'export-area:{(x+X0)*PX:.3f}:{(y+Y0)*PX:.3f}:{(x+X1)*PX:.3f}:{(y+Y1)*PX:.3f};'
             f'export-width:{int((X1-X0)*RES)};export-background:white;export-background-opacity:1;'
             f'export-filename:{D}/a{i+1}.png;export-do;')
subprocess.run([INK, DOC, f'--actions={acts}'], capture_output=True)

found = {}
for i in animals:
    g = np.asarray(Image.open(f'{D}/a{i+1}.png').convert('L'))
    lab, n = ndi.label(g < 128)
    comps = []
    for k, sl in enumerate(ndi.find_objects(lab), 1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if w < 9 * RES and h < 6 * RES and h > 0.8 * RES and sl[1].start > 0 and sl[1].stop < g.shape[1]:
            comps.append((sl[1].start, sl[0].start, sl[1].stop, sl[0].stop))
    found[i] = comps

# the number is the cluster of small blobs nearest the usual spot
cands = [c for i in animals for c in found[i]]
cx_med = np.median([(c[0] + c[2]) / 2 for c in cands]); cy_med = np.median([(c[1] + c[3]) / 2 for c in cands])
boxes, problems = {}, []
for i in animals:
    near = [c for c in found[i] if abs((c[0]+c[2])/2 - cx_med) < 6*RES and abs((c[1]+c[3])/2 - cy_med) < 2.5*RES]
    if not near: problems.append(i + 1); continue
    bx = (min(c[0] for c in near) / RES + X0, min(c[1] for c in near) / RES + Y0,
          max(c[2] for c in near) / RES + X0, max(c[3] for c in near) / RES + Y0)
    boxes[i] = bx
print('animal pages with a number found:', len(boxes), '| not found:', problems)
hs = [b[3] - b[1] for b in boxes.values()]
cxs = [(b[0] + b[2]) / 2 for b in boxes.values()]; bys = [b[3] for b in boxes.values()]
print(f'old numbers: height {min(hs):.2f}-{max(hs):.2f} mm, centre x {np.median(cxs):.2f}, baseline {np.median(bys):.2f}')
if problems or not APPLY: sys.exit(0)

H = float(np.median(hs)); CX = float(np.median(cxs)); BASE = float(np.median(bys))
FS = H / 0.70                                         # Fredoka digits are ~0.70 em tall
els = []
for i, (x, y, w, h) in enumerate(interior):
    n = i + 1
    if i in boxes:
        b = boxes[i]; m = 0.7
        els.append(f'<rect x="{x+b[0]-m:.3f}" y="{y+b[1]-m:.3f}" width="{b[2]-b[0]+2*m:.3f}" height="{b[3]-b[1]+2*m:.3f}" '
                   f'rx="0.6" fill="#ffffff" stroke="none"/>')
    els.append(f'<text x="{x+CX:.3f}" y="{y+BASE:.3f}" style="font-family:Fredoka;font-weight:600;'
               f'font-size:{FS:.3f}px;text-anchor:middle;fill:#000000">{n}</text>')
bak = f'{DOC}.bak-{time.strftime("%Y%m%d-%H%M%S")}-before-page-numbers'
shutil.copy2(DOC, bak)
layer = '<g inkscape:groupmode="layer" id="layer-page-numbers" inkscape:label="Page numbers">' + ''.join(els) + '</g>\n'
i = s.rindex('</svg>')
open(DOC, 'w', encoding='utf-8').write(s[:i] + layer + s[i:])
print('backup', bak, '| numbered', len(interior), 'pages')
