# The Ritual page's shelf in two lights (23 Dec 2026), painted from the banner shelf theme/assets/shelf.webp, no outside service.
#   set_am.webp  the window light stronger and warmer, falling from the left
#   set_week.webp  the night without the lamp, for the seven jars: each lit one brings its own light
#   set_pm.webp  the window gone dark: the plaster keeps its texture, a low lamp glows from the right and along the board
# All share every edge with shelf_maroon.webp, so they cross-fade without a jump.
#   python setup/paint_set_light.py <out folder>
import sys
import numpy as np
from PIL import Image
from paint_shelf import paint, lin, srgb, smooth, BOARD

SRC = 'theme/assets/shelf.webp'
W, H = 1920, 1280                                   # a quarter larger than the source, so a wide screen does not stretch it


def blur(a, r):
    """three box passes, close to a gaussian of radius r"""
    k = max(1, int(round(r * .94)))
    for _ in range(3):
        for ax in (0, 1):
            p = np.pad(a, [(k + 1, k) if i == ax else (0, 0) for i in (0, 1)], mode='edge').cumsum(ax)
            n = a.shape[ax]
            a = (np.take(p, np.arange(2 * k + 1, 2 * k + 1 + n), ax) - np.take(p, np.arange(0, n), ax)) / (2 * k + 1)
    return a


def grain(a, n, seed):
    g = np.random.default_rng(seed).normal(0, n, a.shape[:2])[..., None]
    return np.clip(a + g, 0, 1)


def main(out):
    src = Image.open(SRC).convert('RGB').resize((W, H), Image.LANCZOS)
    yy, xx = np.mgrid[0:H, 0:W]; y = yy / H; x = xx / W

    onboard = (y > BOARD[0] - .001) & (y < BOARD[1] + .002) & (x > BOARD[2]) & (x < BOARD[3])
    m = blur(onboard.astype(np.float64), 1)[..., None]
    base = lin(np.asarray(paint(src, 128)).astype(np.float64) / 255)

    # morning: her wall with the sun on it; the plaster in the sun turns towards apricot
    am = lin(np.asarray(paint(src, 172)).astype(np.float64) / 255)
    hot = smooth(am @ np.array([.2126, .7152, .0722]), .030, .12)[..., None]
    am = am * (1 + hot * np.array([.06, .36, .10]))
    am = am * (.88 + .36 * np.exp(-(((x - .10) / .62) ** 2 + ((y - .30) / .75) ** 2))[..., None])
    am = am * (1 - m) + base * np.array([1.06, 1.02, .98]) * m

    # night: the sun in the window is pressed down to a little moonlight, then one lamp glows behind the last pack
    r = lin(np.asarray(paint(src, 128)).astype(np.float64) / 255)[..., 0]
    cap = np.percentile(r, 40)
    flat = cap * (1 - np.exp(-r / cap))
    moon = np.maximum(r - cap * 1.25, 0) * (1 - smooth(x, .40, .72))      # only the window, not the glints on the right
    wall = flat[..., None] * np.array([1, .150, .175]) * .62 + moon[..., None] * np.array([.31, .118, .165])
    lamp = np.exp(-(((x - .735) / .135) ** 2 + ((y - .575) / .175) ** 2)) + .30 * np.exp(-(((x - .73) / .36) ** 2 + ((y - .58) / .36) ** 2))
    still = wall * .98 - moon[..., None] * np.array([.10, .042, .078])
    wall = wall + flat[..., None] * lamp[..., None] * np.array([7.2, 1.62, .84])
    shine = .085 + .60 * np.exp(-((x - .735) / .22) ** 2)
    bl = base * shine[..., None] * np.array([1.12, .80, .64])
    pm = wall * (1 - m) + bl * m
    week = still * (1 - m) + base * np.array([.150, .098, .078]) * m
    for name, a, seed in (('set_am', am, 3), ('set_pm', pm, 4), ('set_week', week, 5)):
        im = Image.fromarray((grain(srgb(a), .0055, seed) * 255 + .5).astype(np.uint8))
        im.save(f'{out}/{name}.webp', quality=84, method=6)


if __name__ == '__main__':
    main(sys.argv[1])
