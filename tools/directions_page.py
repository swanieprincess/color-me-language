"""'Which way do I write?' page: stroke directions for East Asian writing and why.
Same 775 x 1006 box as the alphabet pages. Output ~/claude-work/marine/alphabet/directions.svg/.png"""
import os, subprocess
OUT = os.path.expanduser('~/claude-work/marine/alphabet')
INK = '/Applications/Inkscape.app/Contents/MacOS/inkscape'
W, H = 775, 1006
LAT = "Fredoka"; TITLE = "Sandoll Samliphopangche Outline"; CJK = "Zen Maru Gothic"

def esc(t): return t.replace('&', '&amp;').replace('<', '&lt;')
def txt(x, y, t, size=18, weight=400, anchor='start', font=LAT, extra=''):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-weight="{weight}" font-size="{size}" text-anchor="{anchor}" {extra}>{esc(t)}</text>'

DEFS = ('<defs><marker id="ah" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="4" markerHeight="4" orient="auto" '
        'markerUnits="strokeWidth"><path d="M0,0 L10,5 L0,10 z" fill="#000"/></marker></defs>')

def char_box(x, y, size, strokes, nums):
    """Character drawn from strokes (100-box) with numbered starts."""
    s = size / 100
    g = (f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="12" fill="#fff" stroke="#000" stroke-width="2.4"/>'
         f'<line x1="{x+size/2}" y1="{y+4}" x2="{x+size/2}" y2="{y+size-4}" stroke="#ccc" stroke-width="1.2" stroke-dasharray="4 4"/>'
         f'<line x1="{x+4}" y1="{y+size/2}" x2="{x+size-4}" y2="{y+size/2}" stroke="#ccc" stroke-width="1.2" stroke-dasharray="4 4"/>')
    g += f'<g transform="translate({x},{y}) scale({s})" fill="none" stroke="#000" stroke-width="{8}" stroke-linecap="round" stroke-linejoin="round">'
    for d in strokes: g += f'<path d="{d}"/>'
    g += '</g>'
    for n, (nx, ny) in enumerate(nums, 1):
        cx, cy = x + nx * s, y + ny * s
        g += (f'<circle cx="{cx}" cy="{cy}" r="10" fill="#000"/>'
              f'<text x="{cx}" y="{cy+4.5}" font-family="{LAT}" font-weight="600" font-size="13" fill="#fff" text-anchor="middle">{n}</text>')
    return g

RULES = [
    ('Top to bottom', '三', 'three', ['M32 26 L76 26', 'M36 52 L70 52', 'M26 80 L86 80'],
     [(14, 26), (18, 52), (10, 80)]),
    ('Left to right', '川', 'river', ['M30 28 C30 54 26 74 14 88', 'M52 34 L52 76', 'M76 26 L76 92'],
     [(30, 12), (52, 18), (76, 11)]),
    ('Across, then down', '十', 'ten', ['M24 46 L86 46', 'M50 14 L50 92'], [(10, 46), (64, 12)]),
    ('Outside first, close the door last', '日', 'sun',
     ['M30 26 L30 86', 'M30 26 L70 26 L70 86', 'M30 56 L70 56', 'M30 86 L70 86'],
     [(16, 34), (50, 11), (50, 42), (86, 86)]),
    ('Middle first, then the sides', '小', 'small (in 小丑魚, clownfish!)',
     ['M50 10 L50 84 C50 92 44 93 38 88', 'M30 40 L18 68', 'M70 38 L84 64'],
     [(62, 10), (20, 32), (86, 34)]),
]

def compass(cx, cy, r):
    """Swan's own compass (~/Documents/compass.svg), placed centred on (cx, cy), 2r+68 tall."""
    import re
    src = open(os.path.expanduser('~/Documents/compass.svg'), encoding='utf-8').read()
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', src).group(1).split()]
    body = re.sub(r'^.*?<svg\b[^>]*>', '', src, flags=re.S).rsplit('</svg>', 1)[0]
    body = re.sub(r'<sodipodi:namedview\b.*?(/>|</sodipodi:namedview>)', '', body, flags=re.S)
    body = re.sub(r'\s(?:inkscape|sodipodi):[\w-]+="[^"]*"', '', body)
    body = re.sub(r'\bid="([^"]+)"', r'id="cmp-\1"', body)
    body = re.sub(r'url\(#([^)]+)\)', r'url(#cmp-\1)', body)
    body = re.sub(r'href="#([^"]+)"', r'href="#cmp-\1"', body)
    h = 2 * r + 68
    sc = h / vb[3]
    w = vb[2] * sc
    return (f'<g id="swan-compass" transform="translate({cx - w/2:.3f},{cy - h/2:.3f}) scale({sc:.6f}) '
            f'translate({-vb[0]},{-vb[1]})">{body}</g>')

def build():
    b = f'<rect x="8" y="8" width="{W-16}" height="{H-16}" rx="46" fill="#fff" stroke="#000" stroke-width="7"/>'
    b += txt(W / 2, 100, 'Which way do I write?', 54, 700, 'middle', TITLE)
    b += txt(W / 2, 140, 'Chinese characters, Korean 한글 and Japanese かな follow the same directions.', 18, 500, 'middle')
    # compass + main idea
    b += compass(152, 266, 78)
    b += (f'<path d="M290 200 L290 316" stroke="#000" stroke-width="5" stroke-linecap="round" marker-end="url(#ah)"/>'
          f'<path d="M322 214 L430 214" stroke="#000" stroke-width="5" stroke-linecap="round" marker-end="url(#ah)"/>')
    b += txt(322, 256, 'Strokes travel north to south', 21, 600)
    b += txt(322, 280, '(top to bottom) and west to east', 21, 600)
    b += txt(322, 304, '(left to right). Start at the top', 21, 600)
    b += txt(322, 328, 'left and finish at the bottom right.', 21, 600)
    # rules: two rows (3 + 2)
    b += txt(W / 2, 392, 'Five stroke rules', 26, 600, 'middle')
    size = 96
    pos = [(52, 410), (298, 410), (544, 410), (175, 540), (421, 540)]
    for (rule, ch, mean, strokes, nums), (x, y) in zip(RULES, pos):
        b += char_box(x, y, size, strokes, nums)
        tx = x + size + 12
        words = rule.split(' ')
        # wrap rule text into lines of ~14 chars
        lines, cur = [], ''
        for w in words:
            if len(cur) + len(w) + 1 > 13 and cur: lines.append(cur); cur = w
            else: cur = (cur + ' ' + w).strip()
        lines.append(cur)
        for i, l in enumerate(lines):
            b += txt(tx, y + 24 + i * 22, l, 18, 600)
        b += txt(tx, y + 32 + len(lines) * 22, f'{ch} = {mean.split(" (")[0]}', 16, 400)
        if '(' in mean:
            b += txt(tx, y + 52 + len(lines) * 22, '(in 小丑魚, clownfish!)', 14, 400)
    # why
    by = 680
    b += f'<rect x="40" y="{by}" width="{W-80}" height="290" rx="24" fill="#fff" stroke="#000" stroke-width="3"/>'
    b += txt(W / 2, by + 36, 'Why this order?', 26, 600, 'middle')
    why = [
        ('Like water.', 'A brush moves best downhill and forward, like a river.'),
        ('No smudges.', 'Your hand stays behind the wet ink, not on top of it.'),
        ('Nice and even.', 'Every character comes out the right size and shape.'),
        ('Faster.', 'Each stroke ends close to where the next one starts.'),
        ('Easy to read.', 'Everyone writes the same way, so quick writing still makes sense.'),
    ]
    yy = by + 72
    for head, body in why:
        b += f'<circle cx="68" cy="{yy-6}" r="5" fill="#000"/>'
        b += f'<text x="84" y="{yy}" font-family="{LAT}" font-size="17"><tspan font-weight="600">{esc(head)}</tspan> {esc(body)}</text>'
        yy += 30
    b += txt(W / 2, by + 240, 'Long ago, books were written in columns, top to bottom, starting on the right.', 15, 400, 'middle',
             extra='font-style="italic"')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{DEFS}{b}</svg>')

svg = os.path.join(OUT, 'directions.svg')
open(svg, 'w', encoding='utf-8').write(build())
subprocess.run([INK, svg, '--export-type=png', '--export-width=900', '--export-background=white',
                f'--export-filename={OUT}/directions.png'], capture_output=True)
print(svg)
