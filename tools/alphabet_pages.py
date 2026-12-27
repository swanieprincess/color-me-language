"""Three alphabet pages (English, Korean, Japanese) for Marine Life, Vol 2.
Each page: the letters, then one big letter showing stroke order, then tracing.
Output: ~/claude-work/marine/alphabet/alpha-<lang>.svg (775 x 1006, same box as
the "Did you know?" pages) + PNG previews. Runs on the Mac (Inkscape + fonts:
Fredoka, Apple SD Gothic Neo, Zen Maru Gothic, Sandoll Samliphopangche)."""
import os, subprocess
OUT = os.path.expanduser('~/claude-work/marine/alphabet')
os.makedirs(OUT, exist_ok=True)
INK = '/Applications/Inkscape.app/Contents/MacOS/inkscape'
W, H = 775, 1006
LAT = "Fredoka"; KO = "Apple SD Gothic Neo"; JA = "Zen Maru Gothic"; TITLE = "Sandoll Samliphopangche Outline"

def esc(t): return t.replace('&', '&amp;').replace('<', '&lt;')

def frame():
    return f'<rect x="8" y="8" width="{W-16}" height="{H-16}" rx="46" fill="#fff" stroke="#000" stroke-width="7"/>'

def title(main, sub, font=TITLE):
    return (f'<text x="{W/2}" y="104" font-family="{font}" font-weight="700" font-size="64" text-anchor="middle">{esc(main)}</text>'
            f'<text x="{W/2}" y="146" font-family="{LAT}" font-weight="500" font-size="20" text-anchor="middle">{esc(sub)}</text>')

def tile(x, y, w, h, big, small, bigfont, bigsize, smallsize=15):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#fff" stroke="#000" stroke-width="2.4"/>'
            f'<text x="{x+w/2}" y="{y+h*0.58}" font-family="{bigfont}" font-weight="500" font-size="{bigsize}" text-anchor="middle">{esc(big)}</text>'
            f'<text x="{x+w/2}" y="{y+h-9}" font-family="{LAT}" font-weight="500" font-size="{smallsize}" text-anchor="middle">{esc(small)}</text>')

def section_label(y, t):
    return f'<text x="{W/2}" y="{y}" font-family="{LAT}" font-weight="600" font-size="22" text-anchor="middle">{esc(t)}</text>'

# ---- stroke drawing: outlined (colorable) strokes, numbers and arrows ----
def strokes_svg(strokes, ox, oy, s, outline=30, inner=20, dashed=False):
    """strokes: list of path d strings in a 100x100 box. Drawn at (ox,oy) scale s."""
    g = f'<g transform="translate({ox},{oy}) scale({s})" fill="none" stroke-linecap="round" stroke-linejoin="round">'
    if dashed:
        for d in strokes:
            g += f'<path d="{d}" stroke="#9a9a9a" stroke-width="{6/s}" stroke-dasharray="{6/s} {7/s}"/>'
        return g + '</g>'
    ow, iw = outline / s, inner / s
    for d in strokes: g += f'<path d="{d}" stroke="#000" stroke-width="{ow}"/>'
    for d in strokes: g += f'<path d="{d}" stroke="#fff" stroke-width="{iw}"/>'
    return g + '</g>'

def marks_svg(marks, ox, oy, s):
    """marks: list of (num, (nx,ny) number pos, arrow path d) in 100-box coords."""
    g = ''
    for n, (nx, ny), ad in marks:
        g += (f'<g transform="translate({ox},{oy}) scale({s})"><path d="{ad}" fill="none" stroke="#000" '
              f'stroke-width="{2.6/s}" stroke-linecap="round" marker-end="url(#ah)"/></g>')
        cx, cy = ox + nx * s, oy + ny * s
        g += (f'<circle cx="{cx}" cy="{cy}" r="17" fill="#000"/>'
              f'<text x="{cx}" y="{cy+7}" font-family="{LAT}" font-weight="600" font-size="21" fill="#fff" text-anchor="middle">{n}</text>')
    return g

DEFS = ('<defs><marker id="ah" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" '
        'orient="auto-start-reverse" markerUnits="strokeWidth"><path d="M0,0 L10,5 L0,10 z" fill="#000"/></marker></defs>')

def example_block(y0, heading, strokes, marks, sayline, steps):
    """Big lettered example at left, steps text at right, tracing row below."""
    out = section_label(y0, heading)
    box_y = y0 + 18
    out += f'<rect x="40" y="{box_y}" width="{W-80}" height="270" rx="24" fill="#fff" stroke="#000" stroke-width="3"/>'
    s = 2.3
    out += strokes_svg(strokes, 70, box_y + 22, s, outline=34, inner=23)
    out += marks_svg(marks, 70, box_y + 22, s)
    tx = 360
    out += f'<text x="{tx}" y="{box_y+62}" font-family="{LAT}" font-weight="600" font-size="26">{esc(sayline)}</text>'
    yy = box_y + 104
    for i, st in enumerate(steps, 1):
        out += (f'<circle cx="{tx+14}" cy="{yy-7}" r="14" fill="#000"/><text x="{tx+14}" y="{yy-1}" font-family="{LAT}" '
                f'font-weight="600" font-size="17" fill="#fff" text-anchor="middle">{i}</text>'
                f'<text x="{tx+38}" y="{yy}" font-family="{LAT}" font-size="20">{esc(st)}</text>')
        yy += 40
    out += (f'<text x="{tx}" y="{box_y+250}" font-family="{LAT}" font-size="17" font-style="italic">'
            f'Color the big letter, then trace below!</text>')
    # tracing row
    ty = box_y + 300
    out += section_label(ty + 2, 'Your turn: trace it!')
    n = 6; cw = (W - 80) / n
    for i in range(n):
        x = 40 + i * cw
        out += f'<rect x="{x+8}" y="{ty+18}" width="{cw-16}" height="{cw-16}" rx="10" fill="#fff" stroke="#000" stroke-width="2"/>'
        out += (f'<line x1="{x+8+(cw-16)/2}" y1="{ty+22}" x2="{x+8+(cw-16)/2}" y2="{ty+14+cw-16}" stroke="#ccc" stroke-width="1.5" stroke-dasharray="5 5"/>'
                f'<line x1="{x+12}" y1="{ty+18+(cw-16)/2}" x2="{x+4+cw-16}" y2="{ty+18+(cw-16)/2}" stroke="#ccc" stroke-width="1.5" stroke-dasharray="5 5"/>')
        if i < 4:
            sc = (cw - 40) / 100
            out += strokes_svg(strokes, x + 20, ty + 30, sc, dashed=True)
    return out

def page(body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'{DEFS}{frame()}{body}</svg>')

# ================= ENGLISH =================
def english():
    b = title('The Alphabet', 'English has 26 letters. Each one has a big and a little shape.', TITLE)
    letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    cols, tw, th, gap = 9, 70, 70, 7
    x0 = (W - (cols * tw + (cols - 1) * gap)) / 2; y = 172
    for i, L in enumerate(letters):
        r, c = divmod(i, cols)
        x0r = (W - (8 * tw + 7 * gap)) / 2 if r == 2 else x0  # center the last row of 8
        x = x0r + c * (tw + gap); yy = y + r * (th + gap)
        b += (f'<rect x="{x}" y="{yy}" width="{tw}" height="{th}" rx="12" fill="#fff" stroke="#000" stroke-width="2.4"/>'
              f'<text x="{x+tw/2}" y="{yy+46}" font-family="{LAT}" font-weight="600" font-size="34" text-anchor="middle">'
              f'{L}<tspan font-weight="400" font-size="26">{L.lower()}</tspan></text>')
    A = ['M50 10 L16 92', 'M50 10 L84 92', 'M29 62 L71 62']
    marks = [(1, (30, 8), 'M30 21 L17 53'), (2, (70, 8), 'M70 21 L83 53'), (3, (50, 86), 'M39 73 L61 73')]
    b += example_block(470, 'How to write  A', A, marks, 'A  (ay)',
                       ['Top, slide down left.', 'Top, slide down right.', 'Across the middle.'])
    return page(b)

# ================= KOREAN =================
def korean():
    b = title('한글', 'Korean letters are put together in blocks:  ㄱ + ㅏ = 가', TITLE)
    cons = [('ㄱ', 'g'), ('ㄴ', 'n'), ('ㄷ', 'd'), ('ㄹ', 'r / l'), ('ㅁ', 'm'), ('ㅂ', 'b'), ('ㅅ', 's'),
            ('ㅇ', 'ng'), ('ㅈ', 'j'), ('ㅊ', 'ch'), ('ㅋ', 'k'), ('ㅌ', 't'), ('ㅍ', 'p'), ('ㅎ', 'h')]
    vows = [('ㅏ', 'ah'), ('ㅑ', 'yah'), ('ㅓ', 'uh'), ('ㅕ', 'yuh'), ('ㅗ', 'oh'),
            ('ㅛ', 'yoh'), ('ㅜ', 'oo'), ('ㅠ', 'yoo'), ('ㅡ', 'eu'), ('ㅣ', 'ee')]
    tw, th, gap = 80, 64, 7
    y = 176
    b += section_label(y, '14 consonants')
    for i, (k, r) in enumerate(cons):
        rr, c = divmod(i, 7); x0 = (W - (7 * tw + 6 * gap)) / 2
        b += tile(x0 + c * (tw + gap), y + 12 + rr * (th + gap), tw, th, k, r, KO, 36)
    y = 342
    b += section_label(y, '10 vowels')
    for i, (k, r) in enumerate(vows):
        rr, c = divmod(i, 5); x0 = (W - (5 * tw + 4 * gap)) / 2
        b += tile(x0 + c * (tw + gap), y + 12 + rr * (th + gap), tw, th, k, r, KO, 36)
    GA = ['M12 30 L48 30 C48 52 44 70 30 86', 'M72 10 L72 94', 'M72 50 L90 50']
    marks = [(1, (4, 18), 'M18 20 L40 20'), (2, (84, 4), 'M84 20 L84 40'), (3, (100, 64), 'M80 64 L90 64')]
    b += example_block(512, 'How to write  가', GA, marks, '가  (gah)',
                       ['ㄱ: across, then down.', 'ㅏ: top to bottom.', 'ㅏ: short line out.'])
    return page(b)

# ================= JAPANESE =================
def japanese():
    b = title('ひらがな', 'Hiragana has 46 letters. Read each column top to bottom.', JA)
    cols = [('あいうえお', ['a', 'i', 'u', 'e', 'o']), ('かきくけこ', ['ka', 'ki', 'ku', 'ke', 'ko']),
            ('さしすせそ', ['sa', 'shi', 'su', 'se', 'so']), ('たちつてと', ['ta', 'chi', 'tsu', 'te', 'to']),
            ('なにぬねの', ['na', 'ni', 'nu', 'ne', 'no']), ('はひふへほ', ['ha', 'hi', 'fu', 'he', 'ho']),
            ('まみむめも', ['ma', 'mi', 'mu', 'me', 'mo']), ('や ゆ よ', ['ya', '', 'yu', '', 'yo']),
            ('らりるれろ', ['ra', 'ri', 'ru', 're', 'ro']), ('わ   を', ['wa', '', '', '', 'o']), ('ん', ['n'])]
    tw, th, gap = 60, 52, 5
    n = len(cols); x0 = (W - (n * tw + (n - 1) * gap)) / 2; y0 = 172
    # Japanese is read right to left: the あ column is on the right
    for ci, (kana, roms) in enumerate(cols):
        x = x0 + (n - 1 - ci) * (tw + gap)
        for ri, ch in enumerate(kana):
            if ch == ' ': continue
            b += tile(x, y0 + ri * (th + gap), tw, th, ch, roms[ri], JA, 28, 13)
    JA_A = ['M24 30 L72 24', 'M48 12 C45 40 44 66 50 88',
            'M68 42 C60 62 48 78 32 86 C22 90 18 78 26 70 C40 56 64 52 78 58 C94 66 90 88 62 94']
    marks = [(1, (12, 30), 'M28 17 L40 15.5'), (2, (60, 8), 'M33 38 L33 54'), (3, (82, 38), 'M90 56 C96 66 96 76 92 84')]
    b += example_block(500, 'How to write  あ', JA_A, marks, 'あ  (a, like "ah")',
                       ['Across, left to right.', 'Top, curving down.', 'Slant left, loop round.'])
    return page(b)

for name, fn in [('english', english), ('korean', korean), ('japanese', japanese)]:
    svg = os.path.join(OUT, f'alpha-{name}.svg')
    open(svg, 'w', encoding='utf-8').write(fn())
    subprocess.run([INK, svg, '--export-type=png', '--export-width=900', '--export-background=white',
                    f'--export-filename={OUT}/alpha-{name}.png'], capture_output=True)
    print(svg)
