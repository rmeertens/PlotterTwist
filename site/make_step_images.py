# Cuts the heading off the build manual's pages (images/manual/NN_*.png): the website writes that part as text.
# python3 make_step_images.py [folder with the manual pages]   (needs numpy, Pillow)
import glob, os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'images', 'manual')
os.makedirs(os.path.join(HERE, 'steps'), exist_ok=True)
for f in sorted(glob.glob(os.path.join(SRC, '[0-9][0-9]_*.png'))) + [os.path.join(SRC, '00e_join.png')]:
    n = os.path.basename(f)[:2].replace('00', 'join')     # the page about the split parts has no number
    if n in ('03', '17'):       # these pages are only text
        continue
    im = Image.open(f).convert('RGB'); a = np.asarray(im).min(2) < 245
    rows = a.any(1); y = 150                    # below the title, find the gap under the intro text
    left = a[:, 200:1500].any(1)
    text_end = max(i for i in range(100, 330) if left[i] and not left[i + 1:i + 14].any())
    b = a.copy(); b[:text_end + 6] = False
    ys, xs = np.where(b); p = 24
    im = im.crop((max(0, xs.min() - p), max(text_end + 6, ys.min() - p), min(im.width, xs.max() + p), min(im.height, ys.max() + p)))
    im = im.resize((round(im.width * 2 / 3), round(im.height * 2 / 3)), Image.LANCZOS)
    im.quantize(256, method=1).save(os.path.join(HERE, 'steps', n + '.png'), optimize=True)
    print(n, im.size, text_end)
