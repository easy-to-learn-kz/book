"""Logo = flat silhouette of the book's triangle mascot (alpha of illustrations/trial13/mascot_cut_noarm.png,
the cut used on the cover) inside a flat-top coral hexagon (cover tile colour). Pure vector: the alpha is traced
with OpenCV contours into an SVG path; PNG favicons are drawn from the same path (8x supersampled).
TG 8854 (mascot in a hexagon), TG 8861 (silhouette only). Run: python3 site/brand/make_logo.py"""
import math, os, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
MASCOT = os.path.join(PROJ, 'illustrations', 'trial13', 'mascot_cut_noarm.png')   # mascot drawing, not in this repository
CORAL, CORAL_SIDE, NAVY = '#EE7B60', '#C9614B', '#363C7C'
FG = os.environ.get('LOGO_FG', NAVY)   # silhouette colour
R, CX, CY = 49.0, 50.0, 48.9   # flat-top hex in a 100x100 box (+2.2 side strip below)
MH, MY = 66.0, 50.0            # silhouette height and centre y, box units


def hex_pts(dy=0.0):
    return [(CX + R * math.cos(math.radians(a)), CY + dy + R * math.sin(math.radians(a))) for a in range(0, 360, 60)]


def silhouette():
    """-> list of polygons (box units) traced from the mascot alpha; outer contours and holes (even-odd)."""
    a = np.array(Image.open(MASCOT).convert('RGBA').split()[3])
    a = cv2.resize(a, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
    a = cv2.GaussianBlur(a, (0, 0), 3)
    _, bw = cv2.threshold(a, 128, 255, cv2.THRESH_BINARY)
    bw = cv2.morphologyEx(bw, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    cs, _ = cv2.findContours(bw, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    cs = [c for c in cs if cv2.contourArea(c) > 400]
    x0, y0, w, h = cv2.boundingRect(np.vstack(cs))
    k = MH / h
    ox, oy = CX - w * k / 2, MY - MH / 2
    return [[(ox + (x - x0) * k, oy + (y - y0) * k) for x, y in cv2.approxPolyDP(c, 1.2, True)[:, 0, :]] for c in cs]


def path_d(polys):
    return ''.join('M' + ' '.join('%.2f %.2f' % p for p in poly) + 'Z' for poly in polys)


def svg(polys):
    pts = lambda dy: ' '.join('%.2f,%.2f' % p for p in hex_pts(dy))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
            '<polygon points="%s" fill="%s"/><polygon points="%s" fill="%s"/>'
            '<path fill="%s" fill-rule="evenodd" d="%s"/></svg>') % (pts(2.2), CORAL_SIDE, pts(0), CORAL, FG, path_d(polys))


def png(polys, size, ss=8):
    S = size * ss; k = S / 100.0
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(x * k, y * k) for x, y in hex_pts(2.2)], fill=CORAL_SIDE)
    d.polygon([(x * k, y * k) for x, y in hex_pts()], fill=CORAL)
    mask = Image.new('L', (S, S), 0); md = ImageDraw.Draw(mask)
    for poly in polys:   # even-odd: xor each contour
        layer = Image.new('L', (S, S), 0); ImageDraw.Draw(layer).polygon([(x * k, y * k) for x, y in poly], fill=255)
        mask = Image.fromarray(np.bitwise_xor(np.array(mask), np.array(layer)))
    im.paste(Image.new('RGBA', (S, S), FG), (0, 0), mask)
    return im.resize((size, size), Image.LANCZOS)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else HERE
    polys = silhouette()
    open(os.path.join(out, 'logo.svg'), 'w').write(svg(polys))
    for s in (16, 32, 180, 512):
        png(polys, s).save(os.path.join(out, 'logo-%d.png' % s), optimize=True)
    print('ok', len(polys), 'contours', {f: os.path.getsize(os.path.join(out, f)) for f in sorted(os.listdir(out)) if f.startswith('logo')})
