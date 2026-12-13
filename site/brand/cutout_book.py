"""book_photo_1.png (book on a light-grey studio background) -> book_cutout.png/.webp with alpha (TG 8895 follow-up):
the book is the polygon traced from its edges (Canny + convex hull, corners below), anti-aliased; outside it a
synthetic soft shadow (semi-transparent black), see TG 8923 below. Run: python3 site/brand/cutout_book.py"""
import os
import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
POLY = [[604, 94], [605, 776], [570, 795], [550, 795], [133, 759], [126, 157], [128, 104], [569, 85]]

im = cv2.imread(os.path.join(HERE, 'book_photo_1.png'))
H, W = im.shape[:2]
k = 4                                      # anti-aliased book mask
big = np.zeros((H * k, W * k), np.uint8)
cv2.fillPoly(big, [np.array(POLY, np.int32) * k + k // 2], 255)
book = cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255

# TG 8923: the photo's own shadow was clipped by the frame on the right (hard vertical edge at x=680, hard top edge
# at y~690), so it is replaced by a synthetic one: a tight contact shadow along the bottom edge + a faint soft drop
# shadow down-right. The canvas is padded first so no shadow touches the image edge; the result is cropped to the
# visible pixels (the old file had ~20% transparent margin on the left/top, which made the book look small).
PAD = 70
H, W = H + 2 * PAD, W + 2 * PAD
book = np.pad(book, PAD)
im = cv2.copyMakeBorder(im, PAD, PAD, PAD, PAD, cv2.BORDER_REPLICATE)
YY, XX = np.mgrid[0:H, 0:W]
poly = np.array(POLY, np.float32) + PAD
base = np.zeros((H, W), np.float32)            # contact band under the bottom edge (points 1..4 of POLY)
bottom = poly[[1, 2, 3, 4]]
band = np.vstack([bottom, (bottom + [0, 9])[::-1]]).astype(np.int32)
cv2.fillPoly(base, [band], 1.0)
contact = cv2.GaussianBlur(base, (0, 0), 5) * 0.55
M = np.float32([[1, 0, 12], [0, 1, 10]])       # soft drop shadow, offset down-right
drop = cv2.GaussianBlur(cv2.warpAffine(book, M, (W, H)), (0, 0), 16) * 0.22
sh = np.clip(contact + drop, 0, 1)
alpha = book + (1 - book) * sh
rgb = cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32)
rgb = rgb * book[..., None]                # shadow pixels are black, book pixels keep their colour
out = np.dstack([rgb / np.maximum(alpha, 1e-6)[..., None] * (alpha > 0)[..., None], alpha * 255])
out = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA')
a = np.array(out)[..., 3]
ys, xs = np.nonzero(a > 3)
out = out.crop((max(xs.min() - 2, 0), max(ys.min() - 2, 0), min(xs.max() + 3, W), min(ys.max() + 3, H)))
print('cropped size', out.size)
out.save(os.path.join(HERE, 'book_cutout.png'), optimize=True)
for q in (90, 85, 80, 75, 70):
    out.save(os.path.join(HERE, 'book_cutout.webp'), 'WEBP', quality=q, alpha_quality=90, method=6)
    if os.path.getsize(os.path.join(HERE, 'book_cutout.webp')) <= 60000:
        break
print('webp', os.path.getsize(os.path.join(HERE, 'book_cutout.webp')), 'q', q, 'png', os.path.getsize(os.path.join(HERE, 'book_cutout.png')))
