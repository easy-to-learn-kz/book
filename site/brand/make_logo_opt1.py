"""PNG favicons from logo_opt1.svg (three stepping hexagons, TG 8895), 8x supersampled with PIL.
logo-16.png: only the top coral hexagon if the three are unreadable at 16 px (SINGLE16).
logo-180.png (apple-touch-icon) and logo-512.png (og fallback) on a white square, iOS draws transparency black.
Run: python3 site/brand/make_logo_opt1.py"""
import os, re
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SVG = open(os.path.join(HERE, 'logo_opt1.svg'), encoding='utf-8').read()
POLYS = [([tuple(map(float, p.split(','))) for p in pts.split()], fill)
         for pts, fill in re.findall(r'<polygon points="([^"]+)" fill="([^"]+)"', SVG)]
SW = 2.4     # white stroke width in the 64-unit box (paint-order stroke: half shows outside the fill)
SINGLE16 = True


def render(size, polys, box=(0, 0, 64, 64), bg=None, pad=0.0):
    ss = 8
    S = size * ss
    im = Image.new('RGBA', (S, S), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = box
    side = max(x1 - x0, y1 - y0) * (1 + 2 * pad)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    k = S / side
    tr = lambda p: ((p[0] - cx) * k + S / 2, (p[1] - cy) * k + S / 2)
    for pts, fill in polys:
        q = [tr(p) for p in pts]
        d.line(q + [q[0]], fill='#ffffff', width=max(1, round(SW * k)), joint='curve')
        d.polygon(q, fill=fill)
    return im.resize((size, size), Image.LANCZOS)


def bbox(polys):
    xs = [x for pts, _ in polys for x, _ in pts]; ys = [y for pts, _ in polys for _, y in pts]
    return min(xs), min(ys), max(xs), max(ys)


if __name__ == '__main__':
    full = bbox(POLYS)
    render(32, POLYS, full, pad=0.02).save(os.path.join(HERE, 'logo-32.png'))
    top = [POLYS[-1]]
    (render(16, top, bbox(top), pad=0.02) if SINGLE16 else render(16, POLYS, full)).save(os.path.join(HERE, 'logo-16.png'))
    render(180, POLYS, full, bg='#ffffff', pad=0.12).save(os.path.join(HERE, 'logo-180.png'))
    render(512, POLYS, full, bg='#ffffff', pad=0.12).save(os.path.join(HERE, 'logo-512.png'))
    ico = render(48, POLYS, full, pad=0.02)
    ico.save(os.path.join(HERE, 'favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48)])
    print('ok')
