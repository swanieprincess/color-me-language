"""Move the language pages to the front of marinelife.svg and add 'How to color'.
Page ORDER in Inkscape is the order of the <inkscape:page> elements, so the six
front pages become pages 2-7 (right after page 1) without moving any of Swan's
artwork: they sit in their own row above the book pages. Backs the file up first."""
import os, re, shutil, time, subprocess
DOC = os.path.expanduser('~/Documents/marinelife.svg')
SRC = os.path.expanduser('~/claude-work/marine/alphabet')
K = 0.26458333
STEP, BASE, SIZE = 291.04167, 220.0, 285.75
ROW_Y = -(SIZE + 40)
ORDER = [('How to color', 'page-howtocolor'), ('Alphabet - English', 'page60'),
         ('Alphabet - Korean', 'page61'), ('Alphabet - Japanese', 'page62'),
         ('Chinese characters', 'page63'), ('Which way do I write', 'page64')]

out = subprocess.run(['osascript', '-e', 'tell application "System Events" to get name of every window of process "inkscape"'],
                     capture_output=True, text=True).stdout
assert 'marinelife' not in out, 'marinelife.svg is open in Inkscape: close it first'

s = open(DOC, encoding='utf-8').read()
assert 'How to color' not in s, 'already done'
assert len(re.findall(r'<inkscape:page\b', s)) == 64
bak = f'{DOC}.bak-{time.strftime("%Y%m%d-%H%M%S")}-before-front-pages'
shutil.copy2(DOC, bak)

# 1. the How to color layer
body = open(os.path.join(SRC, 'how-to-color.svg'), encoding='utf-8').read()
body = re.sub(r'^.*?<svg[^>]*>', '', body, flags=re.S).rsplit('</svg>', 1)[0]
body = body.replace('id="ahc"', 'id="ahc-howtocolor"').replace('url(#ahc)', 'url(#ahc-howtocolor)')
body = body.replace('xlink:href=', 'href=')
i = s.rindex('</svg>')
s = s[:i] + (f'<g inkscape:groupmode="layer" id="layer-howtocolor" inkscape:label="How to color" '
             f'transform="matrix({K},0,0,{K},0,0)">{body}</g>\n') + s[i:]

# 2. place each front layer in the row above, slot 0..5
for slot, (label, pid) in enumerate(ORDER):
    x = BASE + slot * STEP
    m = re.search(r'<g\b[^>]*inkscape:label="' + re.escape(label) + r'"[^>]*>', s)
    tag = m.group(0)
    new = re.sub(r'transform="[^"]*"', f'transform="matrix({K},0,0,{K},{x + 20*K:.5f},{ROW_Y + 22*K:.5f})"', tag)
    s = s[:m.start()] + new + s[m.end():]

# 3. page elements: drop the old 60-64, insert all six right after page 1
pages_xml = ''
for slot, (label, pid) in enumerate(ORDER):
    s = re.sub(r'<inkscape:page\b[^>]*\bid="' + pid + r'"[^>]*/>', '', s)
    x = BASE + slot * STEP
    pages_xml += (f'<inkscape:page x="{x:.5f}" y="{ROW_Y:.5f}" width="{SIZE}" height="{SIZE}" '
                  f'id="{pid}" margin="0" bleed="0" inkscape:label="{label}" />')
first = re.search(r'<inkscape:page\b[^>]*/>', s)
s = s[:first.end()] + pages_xml + s[first.end():]
open(DOC, 'w', encoding='utf-8').write(s)
pages = re.findall(r'<inkscape:page\b[^>]*/>', s)
print('backup', bak); print('pages', len(pages))
for n, p in enumerate(pages[:9], 1):
    print(n, re.search(r'id="([^"]+)"', p).group(1), re.search(r' x="([^"]+)"', p).group(1), re.search(r' y="([^"]+)"', p).group(1))
