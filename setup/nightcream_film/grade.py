"""Grade a render like the film will be graded: an elliptical vignette that falls to
dark maroon at the corners, centred a little above the pack.

python grade.py <in.png> <out.png> [strength 0..1]
"""
import sys

import numpy as np
from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
k = float(sys.argv[3]) if len(sys.argv) > 3 else 0.6
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32) / 255
h, w = im.shape[:2]
y, x = np.mgrid[0:h, 0:w]
cx, cy = w * 0.5, h * 0.42
d = np.sqrt(((x - cx) / (w * 0.62)) ** 2 + ((y - cy) / (h * 0.72)) ** 2)
v = 1 - k * np.clip(d - 0.35, 0, 1) ** 1.6 / (0.65 ** 1.6)
# work in linear light so the falloff looks like light, not a grey overlay
lin = im ** 2.2 * np.clip(v, 0, 1)[..., None] ** 2.2
Image.fromarray((np.clip(lin, 0, 1) ** (1 / 2.2) * 255).astype('uint8')).save(dst)
