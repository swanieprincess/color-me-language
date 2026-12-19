"""Chinese characters page: no alphabet, characters began as pictures.
Same 775 x 1006 box as the alphabet pages. Output ~/claude-work/marine/alphabet/chinese.svg/.png"""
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

PICS = {  # simple drawings in a 100 box
    '日': ['<circle cx="50" cy="50" r="32"/>', '<circle cx="50" cy="50" r="5" fill="#000"/>'],
    '山': ['<path d="M10 82 L30 44 L40 62 L50 18 L60 62 L70 44 L90 82 Z"/>'],
    '魚': ['<path d="M12 50 C28 24 62 24 74 50 C62 76 28 76 12 50 Z"/>', '<path d="M74 50 L92 32 L92 68 Z"/>',
          '<circle cx="28" cy="46" r="4" fill="#000"/>', '<path d="M44 38 L52 50 L44 62 M56 38 L64 50 L56 62"/>'],
    '木': ['<path d="M50 92 L50 10 M50 40 L26 20 M50 40 L74 20 M50 74 L30 92 M50 74 L70 92"/>'],
    '人': ['<circle cx="56" cy="18" r="9"/>', '<path d="M54 28 L44 60 L30 90 M44 60 L62 90 M50 40 L70 52"/>'],
    '川': ['<path d="M28 10 C20 30 36 50 28 70 C24 80 26 88 24 94 M50 10 C42 30 58 50 50 70 C46 80 48 88 46 94 '
          'M72 10 C64 30 80 50 72 70 C68 80 70 88 68 94"/>'],
}
WORDS = [('日', 'sun', 'rì'), ('山', 'mountain', 'shān'), ('魚', 'fish', 'yú'),
         ('木', 'tree', 'mù'), ('人', 'person', 'rén'), ('川', 'river', 'chuān')]

def box(x, y, s):
    return f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="14" fill="#fff" stroke="#000" stroke-width="2.4"/>'

def pic(ch, x, y, s):
    k = s / 100
    return (f'<g transform="translate({x},{y}) scale({k})" fill="none" stroke="#000" stroke-width="{5}" '
            f'stroke-linecap="round" stroke-linejoin="round">' + ''.join(PICS[ch]) + '</g>')

def build():
    b = f'<rect x="8" y="8" width="{W-16}" height="{H-16}" rx="46" fill="#fff" stroke="#000" stroke-width="7"/>'
    b += txt(W / 2, 100, 'Chinese characters', 54, 700, 'middle', TITLE)
    b += txt(W / 2, 140, 'Pictures that became words', 22, 600, 'middle')
    # no alphabet
    b += txt(W / 2, 184, 'English, Korean and Japanese kana use letters for sounds. Chinese does not!', 17, 500, 'middle')
    b += txt(W / 2, 208, 'Each character stands for a whole word or idea, and many began as little pictures.', 17, 500, 'middle')
    # picture -> character grid, 2 columns x 3 rows
    s = 84
    for i, (ch, mean, py) in enumerate(WORDS):
        col, row = i % 2, i // 2
        x = 58 + col * 352; y = 238 + row * 112
        b += box(x, y, s) + pic(ch, x + 6, y + 6, s - 12)
        b += f'<path d="M{x+s+12} {y+s/2} L{x+s+48} {y+s/2}" stroke="#000" stroke-width="4" stroke-linecap="round" marker-end="url(#ah)"/>'
        cx = x + s + 64
        b += box(cx, y, s) + txt(cx + s / 2, y + s * 0.74, ch, 60, 700, 'middle', CJK)
        b += txt(cx + s + 14, y + 36, mean, 21, 600)
        b += txt(cx + s + 14, y + 62, f'say {py}', 17, 400)
    # put pictures together
    y0 = 600
    b += txt(W / 2, y0, 'Put pictures together to make new words', 24, 600, 'middle')
    combos = [('木 + 木', '林', 'woods'), ('木 + 木 + 木', '森', 'forest'), ('日 + 月', '明', 'bright')]
    for i, (parts, res, mean) in enumerate(combos):
        x = 50 + i * 228; y = y0 + 18
        b += f'<rect x="{x}" y="{y}" width="216" height="118" rx="18" fill="#fff" stroke="#000" stroke-width="2.4"/>'
        b += txt(x + 108, y + 40, parts, 28, 700, 'middle', CJK)
        b += txt(x + 108, y + 86, f'= {res}', 40, 700, 'middle', CJK)
        b += txt(x + 108, y + 110, mean, 16, 500, 'middle')
    b += txt(W / 2, y0 + 160, 'Two trees make woods, three make a forest, and the sun with the moon (月) is bright!', 15, 400, 'middle')
    # sound hints
    y1 = 790
    b += f'<rect x="40" y="{y1}" width="{W-80}" height="176" rx="24" fill="#fff" stroke="#000" stroke-width="3"/>'
    b += txt(W / 2, y1 + 36, 'Can you sound it out?', 24, 600, 'middle')
    b += txt(W / 2, y1 + 68, 'Not like ABC! You learn what a character means and how to say it.', 17, 400, 'middle')
    b += txt(W / 2, y1 + 94, 'Many characters mix a picture part with a sound hint:', 17, 400, 'middle')
    b += txt(W / 2, y1 + 136, '鯖 = 魚 (fish) + 青 (qīng, blue)', 28, 700, 'middle', CJK)
    b += txt(W / 2, y1 + 162, 'Look for 魚 in the fish names in this book!', 16, 500, 'middle', extra='font-style="italic"')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{DEFS}{b}</svg>'

svg = os.path.join(OUT, 'chinese.svg')
open(svg, 'w', encoding='utf-8').write(build())
subprocess.run([INK, svg, '--export-type=png', '--export-width=900', '--export-background=white',
                f'--export-filename={OUT}/chinese.png'], capture_output=True)
print(svg)
