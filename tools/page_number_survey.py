"""Render the bottom-centre strip of every page of marinelife.svg into one contact
sheet, to see which pages already carry a page number."""
import os, re, subprocess
from PIL import Image, ImageDraw
INK = '/Applications/Inkscape.app/Contents/MacOS/inkscape'
DOC = os.path.expanduser('~/Documents/marinelife.svg')
D = os.path.expanduser('~/claude-work/marine/check/pnum'); os.makedirs(D, exist_ok=True)
PX = 96 / 25.4
s = open(DOC, encoding='utf-8').read()
pages = []
for p in re.findall(r'<inkscape:page\b[^>]*/>', s):
    g = lambda a: float(re.search(r'\b' + a + r'="([^"]+)"', p).group(1))
    pages.append((re.search(r'\bid="([^"]+)"', p).group(1), g('x'), g('y'), g('width'), g('height')))
acts = ''
for n, (pid, x, y, w, h) in enumerate(pages, 1):
    cx = x + w / 2
    x0, x1, y0, y1 = cx - 40, cx + 40, y + h - 22, y + h
    acts += (f'export-area:{x0*PX:.2f}:{y0*PX:.2f}:{x1*PX:.2f}:{y1*PX:.2f};export-width:320;'
             f'export-background:white;export-background-opacity:1;export-filename:{D}/{n:02d}.png;export-do;')
subprocess.run([INK, DOC, f'--actions={acts}'], capture_output=True)
ims = [Image.open(f'{D}/{n:02d}.png').convert('RGB') for n in range(1, len(pages) + 1)]
cols = 6; w, h = ims[0].size
sheet = Image.new('RGB', (cols * (w + 8), ((len(ims) + cols - 1) // cols) * (h + 26)), 'white')
d = ImageDraw.Draw(sheet)
for i, im in enumerate(ims):
    X, Y = (i % cols) * (w + 8), (i // cols) * (h + 26)
    d.text((X + 4, Y + 2), f'Inkscape page {i+1}', fill='red')
    sheet.paste(im, (X, Y + 18)); d.rectangle([X, Y + 18, X + w - 1, Y + 18 + h - 1], outline='#bbb')
sheet.save(f'{D}/sheet.png'); print(len(pages), sheet.size)
