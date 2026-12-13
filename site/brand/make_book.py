"""Static paperback mockup of the front cover for the landing hero (TG 8867: no CSS 3D animation).
One-off CSS scene rendered in headless Chromium with a transparent background -> book.webp / book.png
(860 px wide = 2x of the ~430 px slot). Run: python3 site/brand/make_book.py"""
import base64, io, os
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
COVER = os.path.join(ROOT, 'book', 'covers', 'front.png')

im = Image.open(COVER).convert('RGB'); im = im.resize((760, round(im.height * 760 / im.width)), Image.LANCZOS)
buf = io.BytesIO(); im.save(buf, 'JPEG', quality=92)
SRC = 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()
W, H, T = 380, round(380 * im.height / im.width), 40    # cover size and book thickness, CSS px

HTML = f'''<!doctype html><html><head><style>
html,body{{margin:0;background:transparent}}
.stage{{width:430px;height:600px;position:relative;perspective:1300px;perspective-origin:-40% 40%}}
.shadow{{position:absolute;left:62px;top:500px;width:340px;height:60px;border-radius:50%;
  background:radial-gradient(closest-side,rgba(24,26,52,.42),rgba(24,26,52,.18) 55%,rgba(24,26,52,0));filter:blur(6px)}}
.shadow2{{position:absolute;left:120px;top:72px;width:290px;height:470px;background:rgba(24,26,52,.22);filter:blur(22px);border-radius:12px;transform:skewX(-4deg)}}
.book{{position:absolute;left:58px;top:28px;width:{W}px;height:{H}px;transform-style:preserve-3d;transform:rotateY(15deg) rotateX(2deg) scale(.86)}}
.face{{position:absolute;inset:0;backface-visibility:hidden}}
.front{{transform:translateZ({T/2}px);background:url({SRC}) center/cover;border-radius:1px 4px 4px 1px;overflow:hidden}}
.front::before{{content:"";position:absolute;inset:0;background:
  linear-gradient(90deg,rgba(0,0,0,.20) 0,rgba(255,255,255,.25) 1.4%,rgba(0,0,0,.10) 2.6%,rgba(0,0,0,0) 4.5%),
  linear-gradient(115deg,rgba(255,255,255,.18),rgba(255,255,255,0) 40%,rgba(0,0,0,0) 70%,rgba(0,0,0,.08))}}
.spine{{width:{T}px;left:0;transform:rotateY(-90deg) translateZ({T/2}px);transform-origin:center;
  left:0;background:linear-gradient(90deg,#20244f,#363C7C 45%,#2b3066)}}
.pages{{width:{T-4}px;left:{W-T/2-2}px;top:3px;height:{H-6}px;transform:rotateY(90deg);
  background:repeating-linear-gradient(90deg,#f4f1ea 0 2px,#d9d4ca 2px 3px),#eee}}
.bottom{{height:{T-4}px;top:{H-T/2-2}px;left:3px;width:{W-6}px;transform:rotateX(-90deg);
  background:repeating-linear-gradient(0deg,#f1eee6 0 2px,#d6d1c6 2px 3px)}}
.edge{{left:{W-1}px;top:4px;width:5px;height:{H-8}px;transform:translateZ({T/2-3}px);border-radius:0 2px 2px 0;
  background:repeating-linear-gradient(90deg,#fbf9f3 0 1px,#d8d2c6 1px 2px);box-shadow:1px 0 0 #cfc8ba}}
.back{{transform:translateZ(-{T/2}px) rotateY(180deg);background:#2a2f63}}
</style></head><body><div class="stage"><div class="shadow2"></div><div class="shadow"></div>
<div class="book"><div class="face back"></div><div class="face pages"></div><div class="face bottom"></div>
<div class="face spine"></div><div class="face edge"></div><div class="face front"></div></div></div></body></html>'''

if __name__ == '__main__':
    out = os.environ.get('OUT', HERE)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 430, 'height': 600}, device_scale_factor=2)
        pg.set_content(HTML); pg.wait_for_timeout(500)
        png = os.path.join(out, 'book_raw.png'); pg.screenshot(path=png, omit_background=True); b.close()
    im = Image.open(png); im = im.crop(im.getbbox()); os.remove(png)
    im.save(os.path.join(out, 'book.png'), optimize=True)
    im.save(os.path.join(out, 'book.webp'), 'WEBP', quality=82, method=6)
    q = Image.open(os.path.join(out, 'book.png')).quantize(256, method=Image.Quantize.FASTOCTREE)
    q.save(os.path.join(out, 'book.png'), optimize=True)
    print('ok', im.size, {f: os.path.getsize(os.path.join(out, f)) for f in ('book.png', 'book.webp')})
