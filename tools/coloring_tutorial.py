"""'How to color' page for Marine Life, Vol 2 (775 x 1006, same box as the other
front pages). The examples are Swan's own starfish, scallop and little fish,
cut from the book's pages and shaded in gray (the inside is printed black and
white). Output: ~/claude-work/marine/alphabet/how-to-color.svg/png.
Run with ~/claude-work/marine/.venv/bin/python (Pillow, numpy, scipy)."""
import os, io, base64, subprocess, random, math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

HERE = os.path.expanduser('~/claude-work/marine')
OUT = os.path.join(HERE, 'alphabet'); os.makedirs(OUT, exist_ok=True)
CHK = os.path.join(HERE, 'check')
INK = '/Applications/Inkscape.app/Contents/MacOS/inkscape'
SRC = os.path.expanduser('~/Documents/marinelife.svg')
W, H = 775, 1006
LAT = "Fredoka"; TITLE = "Sandoll Samliphopangche Outline"
SCALE = 5            # renders are 4500 px across a page (900 px previews x 5)
random.seed(7); np.random.seed(7)

def render_page(n):
    out = os.path.join(CHK, f'tut_hi_p{n}.png')
    if not os.path.exists(out):
        x = 220 + (n - 2) * 291.04167; k = 96 / 25.4
        subprocess.run([INK, SRC, f'--export-area={x*k}:0:{(x+285.75)*k}:{285.75*k}',
                        '--export-width=4500', '--export-background=white',
                        f'--export-filename={out}'], check=True, capture_output=True)
    return np.array(Image.open(out).convert('L'))

def cut(page, box, seed):
    """Isolate the drawing that contains `seed` inside `box` (900-px preview coords)."""
    x0, y0, x1, y1 = [v * SCALE for v in box]
    g = page[y0:y1, x0:x1]
    ink = g < 140
    lab, _ = ndi.label(~ink)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    outside = np.isin(lab, list(border))
    shape = ~outside
    sl, _ = ndi.label(shape)
    sx, sy = seed[0] * SCALE - x0, seed[1] * SCALE - y0
    obj = sl == sl[sy, sx]
    ys, xs = np.where(obj); pad = 12
    ya, yb, xa, xb = ys.min() - pad, ys.max() + pad, xs.min() - pad, xs.max() + pad
    obj = obj[ya:yb, xa:xb]; g = g[ya:yb, xa:xb]
    line = np.where(obj, g, 255).astype(np.float32) / 255.0      # 1 white .. 0 black
    paint = obj & (g >= 200)
    return line, paint, obj

# ---------- pencil marks ----------
def strokes(shape_hw, angle, spacing, width, jitter=0.25, length=None, wobble=1.5):
    """Parallel pencil strokes over the whole box, returned as darkness 0..1."""
    h, w = shape_hw
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im)
    a = math.radians(angle); ca, sa = math.cos(a), math.sin(a)
    diag = int(math.hypot(w, h))
    for off in np.arange(-diag, diag, spacing):
        off += random.uniform(-spacing * jitter, spacing * jitter)
        t = -diag
        while t < diag:
            seg = length or diag * 2
            t2 = t + seg * random.uniform(0.6, 1.0)
            cx, cy = w / 2 - sa * off, h / 2 + ca * off
            p1 = (cx + ca * t, cy + sa * t); p2 = (cx + ca * t2, cy + sa * t2)
            v = random.randint(150, 255)
            d.line([p1, p2], fill=v, width=max(1, int(width + random.uniform(-wobble, wobble))))
            t = t2 + random.uniform(4, 18)
    return np.asarray(im, np.float32) / 255.0

def scribble(shape_hw, loops, width):
    h, w = shape_hw
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im)
    pts = []
    x, y = w * 0.5, h * 0.5
    for i in range(loops * 40):
        ang = i * 0.55 + random.uniform(-0.4, 0.4)
        r = random.uniform(0.18, 0.55) * min(w, h)
        x = w * 0.5 + math.cos(ang * 0.37) * w * 0.32 + math.cos(ang) * r * 0.6
        y = h * 0.5 + math.sin(ang * 0.29) * h * 0.30 + math.sin(ang) * r * 0.6
        pts.append((x, y))
    d.line(pts, fill=255, width=width, joint='curve')
    return np.asarray(im, np.float32) / 255.0

def put(line, paint, dark, clip=True):
    """Shade: dark = 0..1 darkness map. Lines stay black on top."""
    dark = np.clip(dark, 0, 1)
    if clip: dark = dark * paint
    shade = 1.0 - dark
    out = np.minimum(shade, line) if clip else np.minimum(1.0 - dark, line)
    return out

def png_uri(arr, width_px):
    im = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8), 'L')
    if im.width > width_px:
        im = im.resize((width_px, int(im.height * width_px / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode(), im.size

# ---------- the three examples ----------
star_page = render_page(34)          # book page 27, Starfish
scal_page = render_page(44)          # book page 37, Scallop (+ its little fish)

s_line, s_paint, s_obj = cut(star_page, (60, 150, 620, 680), (340, 470))
light = put(s_line, s_paint, 0.32 * strokes(s_line.shape, 60, 11, 4, length=90))
hard = put(s_line, s_paint, 0.80 * np.maximum(strokes(s_line.shape, 60, 6, 6, length=120),
                                              strokes(s_line.shape, 64, 7, 6, length=120)))

c_line, c_paint, c_obj = cut(scal_page, (140, 215, 510, 545), (330, 420))
neat = put(c_line, c_paint, 0.45 * strokes(c_line.shape, 45, 7, 5, length=None, wobble=0.6, jitter=0.1))
mess = put(c_line, c_paint, 0.75 * scribble(c_line.shape, 9, 7), clip=False)

f_line, f_paint, f_obj = cut(scal_page, (395, 170, 465, 210), (418, 190))
base = 0.20 * strokes(f_line.shape, 30, 5, 4, length=60)
hgt = f_line.shape[0]
lower = np.clip((np.arange(hgt)[:, None] / hgt - 0.35) / 0.5, 0, 1)
mid = 0.40 * lower * strokes(f_line.shape, 35, 4, 4, length=50)
dist = ndi.distance_transform_edt(f_obj)
edge = np.clip(1 - dist / (0.16 * hgt), 0, 1)
deep = 0.55 * np.maximum(edge, lower ** 2) * strokes(f_line.shape, 40, 4, 4, length=40)
step1 = put(f_line, f_paint, base)
step2 = put(f_line, f_paint, base + mid)
step3 = put(f_line, f_paint, base + mid + deep)

# ---------- page ----------
def esc(t): return t.replace('&', '&amp;').replace('<', '&lt;')
def txt(x, y, s, size=18, weight=500, anchor='middle', font=LAT):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-weight="{weight}" font-size="{size}" '
            f'text-anchor="{anchor}">{esc(s)}</text>')

def fit_image(arr, cx, top, maxw, maxh):
    h, w = arr.shape; s = min(maxw / w, maxh / h)
    dw, dh = w * s, h * s
    uri, _ = png_uri(arr, int(dw / 775 * 285.75 / 25.4 * 300) + 1)   # 300 dpi at print size
    return (f'<image x="{cx - dw/2:.1f}" y="{top + (maxh - dh)/2:.1f}" width="{dw:.1f}" height="{dh:.1f}" '
            f'preserveAspectRatio="none" xlink:href="{uri}"/>')

def panel(y, hgt, head):
    return (f'<rect x="40" y="{y}" width="{W-80}" height="{hgt}" rx="22" fill="#fff" stroke="#000" stroke-width="3"/>'
            f'<line x1="40" y1="{y+46}" x2="{W-40}" y2="{y+46}" stroke="#000" stroke-width="2.4"/>'
            + txt(W/2, y + 32, head, 24, 600))

def badge(x, y, good):
    mark = ('<path d="M-8 0 L-2 7 L9 -7" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
            if good else '<path d="M-6 -6 L6 6 M6 -6 L-6 6" stroke="#fff" stroke-width="4" stroke-linecap="round"/>')
    return f'<g transform="translate({x},{y})"><circle r="15" fill="#000"/>{mark}</g>'

body = ['<rect x="8" y="8" width="759" height="990" rx="46" fill="#fff" stroke="#000" stroke-width="7"/>',
        txt(W/2, 104, 'How to color', 64, 700, font=TITLE),
        txt(W/2, 146, 'Three tricks to make your sea friends shine!', 20)]

# 1. light vs hard
y = 172; ph = 262
body.append(panel(y, ph, '1. Press lightly or press hard'))
for cx, arr, cap in ((W*0.3, light, 'Light: soft and pale'), (W*0.7, hard, 'Hard: bold and dark')):
    body.append(fit_image(arr, cx, y + 58, 240, 158))
    body.append(txt(cx, y + 238, cap, 18))
body.append(txt(W/2, y + 140, '→', 40, 500))

# 2. same way vs scribble
y = 448
body.append(panel(y, ph, '2. Color the same way, no scribbles'))
for cx, arr, cap, good in ((W*0.3, neat, 'Small strokes, same way', True),
                           (W*0.7, mess, 'Scribbles go outside', False)):
    body.append(fit_image(arr, cx, y + 58, 240, 158))
    body.append(txt(cx, y + 238, cap, 18))
    body.append(badge(cx + 108, y + 72, good))
ax = 62
body.append(f'<path d="M{ax} {y+78} l36 36" stroke="#000" stroke-width="3" fill="none" marker-end="url(#ahc)"/>')

# 3. layering
y = 724
body.append(panel(y, ph, '3. Color in layers'))
steps = ((W*0.2, step1, 'Step 1', 'Light all over'),
         (W*0.5, step2, 'Step 2', 'Darker underneath'),
         (W*0.8, step3, 'Step 3', 'Shadows at the edges'))
for i, (cx, arr, s, cap) in enumerate(steps):
    body.append(fit_image(arr, cx, y + 64, 200, 130))
    body.append(txt(cx, y + 218, s, 19, 600))
    body.append(txt(cx, y + 242, cap, 16))
    if i < 2: body.append(txt(cx + W*0.15, y + 138, '→', 30, 500))

DEFS = ('<defs><marker id="ahc" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4" markerHeight="4" '
        'orient="auto" markerUnits="strokeWidth"><path d="M0,0 L10,5 L0,10 z" fill="#000"/></marker></defs>')
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
       f'width="{W}" height="{H}" viewBox="0 0 {W} {H}">{DEFS}' + ''.join(body) + '</svg>')
sp = os.path.join(OUT, 'how-to-color.svg')
open(sp, 'w').write(svg)
subprocess.run([INK, sp, '--export-width=1550', '--export-background=white',
                f'--export-filename={os.path.join(OUT, "how-to-color.png")}'], check=True, capture_output=True)
print('ok', os.path.getsize(sp) // 1024, 'KB')
