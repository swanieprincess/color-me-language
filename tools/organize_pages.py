"""Lay marinelife.svg out in one row, in book order, and add the cover wrap.

  [Cover wrap]  [1 Cover art]  [2-7 front pages]  [8-13 Did you know?]  [14-65 animals]

Swan's layers span many pages, so nothing is moved by layer: every object on the
book pages (right of page 1) gets its own translate. The cover-art page (page 1)
stays where it is; the cover wrap goes to its left. Usage: organize_pages.py [--apply]"""
import os, re, sys, shutil, time, subprocess
import xml.etree.ElementTree as ET
DOC = os.path.expanduser('~/Documents/marinelife.svg')
COVER = os.path.expanduser('~/claude-work/color-me-language/art/raw/cover/marine-life-cover.svg')
QA = os.path.expanduser('~/claude-work/marine/check/qa2.txt')       # inkscape --query-all output
INK_NS = '{http://www.inkscape.org/namespaces/inkscape}'
K = 0.26458333
STEP, BASE, SIZE = 291.04167, 220.0, 285.75
FRONT = ['How to color', 'Which way do I write', 'Alphabet - English', 'Alphabet - Korean',
         'Alphabet - Japanese', 'Chinese characters']
SHIFT = len(FRONT) * STEP                     # old pages 2..59 move right by six pages
APPLY = '--apply' in sys.argv

out = subprocess.run(['osascript', '-e', 'tell application "System Events" to get name of every window of process "inkscape"'],
                     capture_output=True, text=True).stdout
assert 'marinelife' not in out, 'marinelife.svg is open in Inkscape: close it first'

s = open(DOC, encoding='utf-8').read()
assert 'Cover (full wrap)' not in s, 'already organized'
root = ET.fromstring(s)
mm = 25.4 / 96
bbox = {}
for line in open(QA):
    f = line.strip().split(',')
    if len(f) == 5:
        x, y, w, h = map(float, f[1:]); bbox[f[0]] = (x * mm, y * mm, (x + w) * mm, (y + h) * mm)

def scale_of(layer):
    t = layer.get('transform') or ''
    m = re.match(r'matrix\(([^,]+),', t)
    return float(m.group(1)) if m else 1.0

moves, kept, spanning, noid, nobox = [], 0, [], 0, 0
def visit(el, sc):
    global kept, noid, nobox
    for c in el:
        tag = c.tag.split('}')[-1]
        if tag in ('title', 'desc', 'defs'):
            continue
        cid = c.get('id')
        if cid is None: noid += 1; continue
        if cid not in bbox: nobox += 1; continue
        x0, y0, x1, y1 = bbox[cid]
        if x0 >= 212: moves.append((cid, SHIFT / sc))
        elif x1 <= 214: kept += 1
        elif tag == 'g' and len(c):            # a group across page 1 and the book: go inside it
            t = (c.get('transform') or '').strip()
            k = 1.0
            m = re.fullmatch(r'matrix\(([^)]*)\)', t)
            if m:
                v = [float(z) for z in re.split(r'[ ,]+', m.group(1).strip())]
                if abs(v[1]) > 1e-9 or abs(v[2]) > 1e-9: spanning.append(cid); continue
                k = v[0]
            elif re.fullmatch(r'scale\(([^),]*)(?:,[^)]*)?\)', t):
                k = float(re.fullmatch(r'scale\(([^),]*)(?:,[^)]*)?\)', t).group(1))
            elif t and not t.startswith('translate'):
                spanning.append(cid); continue
            visit(c, sc * k)
        else: spanning.append(cid)

for layer in root:
    if layer.get(INK_NS + 'groupmode') != 'layer': continue
    if layer.get(INK_NS + 'label') in FRONT: continue
    visit(layer, scale_of(layer))

print(f'objects to move {len(moves)}, kept on page 1 {kept}, without id {noid}, without bbox {nobox}')
print('spanning page 1 and the book (not moved):', spanning)
if not APPLY or spanning: sys.exit(0)

bak = f'{DOC}.bak-{time.strftime("%Y%m%d-%H%M%S")}-before-organize'
shutil.copy2(DOC, bak)

# 1. move each object (one pass, edits applied from the end of the file backwards)
edits = []
for cid, dx in moves:
    key = f' id="{cid}"'
    pos = s.find(key); assert pos > 0 and s.find(key, pos + 1) < 0, cid
    st = s.rfind('<', 0, pos); en = s.find('>', pos) + 1
    tag = s[st:en]
    if re.search(r'\stransform="', tag):
        new = re.sub(r'\stransform="([^"]*)"', lambda t: f' transform="translate({dx:.5f},0) {t.group(1)}"', tag, count=1)
    else:
        new = tag.replace(key, f'{key} transform="translate({dx:.5f},0)"', 1)
    edits.append((st, en, new))
parts, last = [], len(s)
for st, en, new in sorted(edits, reverse=True):
    parts.append(s[en:last]); parts.append(new); last = st
parts.append(s[:last])
s = ''.join(reversed(parts))

# 2. front layers into the row
for slot, label in enumerate(FRONT):
    x = BASE + slot * STEP
    m = re.search(r'<g\b[^>]*inkscape:label="' + re.escape(label) + r'"[^>]*>', s)
    new = re.sub(r'transform="[^"]*"', f'transform="matrix({K},0,0,{K},{x + 20*K:.5f},{22*K:.5f})"', m.group(0))
    s = s[:m.start()] + new + s[m.end():]

# 3. cover wrap layer, ids prefixed so nothing clashes
c = open(COVER, encoding='utf-8').read()
cvb = [float(v) for v in re.search(r'viewBox="([^"]+)"', c).group(1).split()]
cw = cvb[2] * K
cbody = re.sub(r'^.*?<svg\b[^>]*>', '', c, flags=re.S).rsplit('</svg>', 1)[0]
cbody = re.sub(r'<!--.*?-->', '', cbody, flags=re.S)
cbody = re.sub(r'\bid="([^"]+)"', r'id="cov-\1"', cbody)
cbody = re.sub(r'url\(#([^)]+)\)', r'url(#cov-\1)', cbody)
cbody = re.sub(r'(?:xlink:)?href="#([^"]+)"', r'href="#cov-\1"', cbody)
cbody = cbody.replace('xlink:href=', 'href=')
cx = -(cw + 10)
s = s[:s.rindex('</svg>')] + (f'<g inkscape:groupmode="layer" id="layer-cover-wrap" inkscape:label="Cover (full wrap)" '
                              f'transform="matrix({K},0,0,{K},{cx:.5f},0)">{cbody}</g>\n') + '</svg>\n'

# 4. pages, in order, all in one row
old = re.findall(r'<inkscape:page\b[^>]*/>', s)
ids = [re.search(r'\bid="([^"]+)"', p).group(1) for p in old]
assert ids[0] == 'page1' and len(ids) == 65
attrs = {i: p for i, p in zip(ids, old)}
first = s.index(old[0])
for p in old: s = s.replace(p, '', 1)
def page(pid, x, w, label=None):
    lab = f' inkscape:label="{label}"' if label else ''
    return f'<inkscape:page x="{x:.5f}" y="0" width="{w:.5f}" height="{SIZE}" id="{pid}" margin="0" bleed="0"{lab} />'
xml = page('page-cover-wrap', cx, cw, 'Cover (full wrap)') + attrs['page1']
for n, pid in enumerate(ids[1:]):
    lab = re.search(r'inkscape:label="([^"]+)"', attrs[pid])
    xml += page(pid, BASE + n * STEP, SIZE, lab.group(1) if lab else None)
s = s[:first] + xml + s[first:]
open(DOC, 'w', encoding='utf-8').write(s)
print('backup', bak, '| pages', len(re.findall(r'<inkscape:page\b', s)))
