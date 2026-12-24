"""Night Cream pictures for its own page, from the approved 3D jar in setup/nightcream_film (which this only reads).

  blender -b --factory-startup -P setup/night_page/shots.py -- <what> [quality] [first] [last]

  what     photos   the four product photos: front, angle, back, from above (transparent, 1400 x 1400)
           spin     the 72 frames of the 3D view, one full turn, 5 degrees apart (transparent, 1200 x 900)
  quality  as film.py: high (best here, needs a graphics card) | final (default) | fast | draft
Set NC_DEVICE=CPU on a computer without a graphics card. Finished pictures are skipped, so it can be stopped and
started again. Output: setup/night_page/out/. Then: python setup/night_page/finish.py
"""
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.environ.get('NC_KIT') or os.path.join(os.path.dirname(HERE), 'nightcream_film')
a = sys.argv[sys.argv.index('--') + 1:]
WHAT, QUALITY = a[0], (a[1] if len(a) > 1 else 'final')
OUT = os.path.join(HERE, 'out', WHAT)
os.makedirs(OUT, exist_ok=True)

# film.py runs as a script: load its functions without starting a film
src = open(os.path.join(KIT, 'film.py'), encoding='utf-8').read()
cut = src.index("\nproducts = PRODUCTS if PRODUCT == 'all'")
sys.argv = [sys.argv[0], '--', KIT, 'none', 'night', 'desk', QUALITY]
film = {'__name__': 'film', '__file__': os.path.join(KIT, 'film.py')}
exec(compile(src[:cut], film['__file__'], 'exec'), film)
bpy, K = film['bpy'], film['K']

# the same distance as the film (so the same perspective), through a longer lens; everything in focus
FILM_SHARE, FILM_LENS = 0.32, 100
film['FRAMING']['photos'] = dict(w=1400, h=1400, box_h=0.72, box_w=0.72, cy=0.55)
film['FRAMING']['spin'] = dict(w=1200, h=900, box_h=0.80, box_w=0.63, cy=0.47)
VIEWS = {   # name: (turn of the jar in degrees, how far the camera looks down)
    'photos': [('front', 0, 4), ('q', -32, 9), ('back', 180, 4), ('high', -14, 34)],
    'spin': [('%03d' % i, -5 * i, 6) for i in range(72)],     # the front moves left as the number grows
}[WHAT]
first, last = (int(a[2]) if len(a) > 2 else 0), (int(a[3]) if len(a) > 3 else len(VIEWS) - 1)

share = film['FRAMING'][WHAT]['box_w']
_cam = K.camera


def long_lens(loc, target, lens=100, **kw):
    ob = _cam(loc, target, lens=FILM_LENS * share / FILM_SHARE, **kw)
    ob.data.dof.use_dof = False
    return ob


K.camera = long_lens
_place = film['place_camera']
elev = [None]


def place(*p):
    film['LOOK']['elev'] = elev[0]
    return _place(*p)


film['place_camera'] = place
built = None
t0, done = time.time(), 0
for name, turn, el in VIEWS[first:last + 1]:
    path = os.path.join(OUT, name + '.png')
    if os.path.exists(path):
        continue
    if built != el:
        elev[0] = el
        sc, root, cam = film['build'](WHAT, 'night')
        for ob in bpy.data.objects:
            if getattr(ob, 'is_shadow_catcher', False):       # the red room still lights the jar but is not in the picture
                ob.is_shadow_catcher = False
                ob.visible_camera = False
        if os.environ.get('NC_THREADS'):
            sc.render.threads_mode, sc.render.threads = 'FIXED', int(os.environ['NC_THREADS'])
        built = el
    root.rotation_euler.z = math.radians(turn)
    tmp = path[:-4] + '.part.png'
    sc.render.filepath = tmp
    t = time.time()
    bpy.ops.render.render(write_still=True)
    os.replace(tmp, path)
    done += 1
    print('SHOT %s %s %.0fs' % (WHAT, name, time.time() - t), flush=True)
print('ALL_DONE', WHAT, done, 'new, %.0fs' % (time.time() - t0), flush=True)
