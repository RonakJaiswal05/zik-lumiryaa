# The ritual shelf in the banner's maroon (23 Dec 2026, asked for by the owner): the red plaster takes the colour of the
# wall behind her at the end of the opening film, the window light on it stays as a soft warm patch, the wood keeps its own
# colour, a little deeper. Works in linear light so the plaster's texture and the shadows survive.
#   python setup/paint_shelf.py <in> <out> [lit]
import sys
import numpy as np
from PIL import Image


def lin(x): return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
def srgb(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055)
def smooth(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


BOARD = (.712, .778, .043, .952)      # top, bottom, left, right of the board and its brass edge, as shares of the picture


def paint(im, lit=128):
    a = lin(np.asarray(im.convert('RGB')).astype(np.float64) / 255)
    r = np.maximum(a[..., 0], 1e-5); green = a[..., 1] / r
    lo, hi = np.percentile(r, 3), np.percentile(r[green < .22], 99.3)
    d, l = lin(np.array([34, lit]) / 255.)                                  # her wall: 34 in the corners, about 90 where lit, window light above that
    g = np.log(l / d) / np.log(hi / lo)
    w = d * (r / lo) ** g
    t = smooth(w, l * .35, l * 1.1)[..., None]                              # plaster in shade is wine, in the window light a little warmer
    tint = np.array([1, .172, .162]) * (1 - t) + np.array([1, .215, .165]) * t
    wall = w[..., None] * tint
    H, W = r.shape; yy, xx = np.mgrid[0:H, 0:W]; yy = yy / H; xx = xx / W
    box = smooth(yy, BOARD[0] - .004, BOARD[0]) * (1 - smooth(yy, BOARD[1] - .002, BOARD[1] + .001)) * smooth(xx, BOARD[2] - .002, BOARD[2]) * (1 - smooth(xx, BOARD[3] - .001, BOARD[3] + .002))
    wood = (smooth(green, .10, .24) * box)[..., None]                       # the board and its brass are far less red than the wall
    y = a @ np.array([.2126, .7152, .0722]); board = (a * .75 + y[..., None] * .25) * np.array([.86, .80, .78])
    return Image.fromarray((srgb(wall * (1 - wood) + board * wood) * 255 + .5).astype(np.uint8))


if __name__ == '__main__':
    out = paint(Image.open(sys.argv[1]), float(sys.argv[3]) if len(sys.argv) > 3 else 128)
    out.save(sys.argv[2], quality=90, method=6) if sys.argv[2].endswith('.webp') else out.save(sys.argv[2], quality=93)
