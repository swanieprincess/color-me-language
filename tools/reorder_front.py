"""Reorder the six front pages of marinelife.svg (Inkscape pages 2-7) and line
their layers up in the same order in the row above. Backs the file up first."""
import os, re, shutil, time, subprocess
DOC = os.path.expanduser('~/Documents/marinelife.svg')
K = 0.26458333
STEP, BASE, SIZE = 291.04167, 220.0, 285.75
ROW_Y = -(SIZE + 40)
ORDER = [('How to color', 'page-howtocolor'), ('Which way do I write', 'page64'),
         ('Alphabet - English', 'page60'), ('Alphabet - Korean', 'page61'),
         ('Alphabet - Japanese', 'page62'), ('Chinese characters', 'page63')]

out = subprocess.run(['osascript', '-e', 'tell application "System Events" to get name of every window of process "inkscape"'],
                     capture_output=True, text=True).stdout
assert 'marinelife' not in out, 'marinelife.svg is open in Inkscape: close it first'
s = open(DOC, encoding='utf-8').read()
n_before = len(re.findall(r'<inkscape:page\b', s))
bak = f'{DOC}.bak-{time.strftime("%Y%m%d-%H%M%S")}-before-reorder-front'
shutil.copy2(DOC, bak)

pages_xml = ''
for slot, (label, pid) in enumerate(ORDER):
    x = BASE + slot * STEP
    m = re.search(r'<g\b[^>]*inkscape:label="' + re.escape(label) + r'"[^>]*>', s)
    new = re.sub(r'transform="[^"]*"', f'transform="matrix({K},0,0,{K},{x + 20*K:.5f},{ROW_Y + 22*K:.5f})"', m.group(0))
    s = s[:m.start()] + new + s[m.end():]
    s, k = re.subn(r'<inkscape:page\b[^>]*\bid="' + pid + r'"[^>]*/>', '', s)
    assert k == 1, pid
    pages_xml += (f'<inkscape:page x="{x:.5f}" y="{ROW_Y:.5f}" width="{SIZE}" height="{SIZE}" '
                  f'id="{pid}" margin="0" bleed="0" inkscape:label="{label}" />')
first = re.search(r'<inkscape:page\b[^>]*/>', s)
s = s[:first.end()] + pages_xml + s[first.end():]
assert len(re.findall(r'<inkscape:page\b', s)) == n_before
open(DOC, 'w', encoding='utf-8').write(s)
print('backup', bak)
for n, p in enumerate(re.findall(r'<inkscape:page\b[^>]*/>', s)[:8], 1):
    print(n, re.search(r'id="([^"]+)"', p).group(1))
