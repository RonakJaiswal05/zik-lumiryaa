"""Keeps the graphics card at about 90 % over time: after every frame it rests for a ninth of that frame's
render time. Every render started with this file also takes turns with the others, one frame at a time, so two
jobs together never pass 90 % either. Loaded before the film script, which stays untouched:

    blender -b --factory-startup -P rest.py -P film.py -- <kit> film <product> both ultra
"""
import msvcrt
import os
import tempfile
import time

import bpy
from bpy.app.handlers import persistent

_t = {'start': 0.0}
_lock = open(os.path.join(tempfile.gettempdir(), 'lumiryaa_gpu.lock'), 'a+b')   # freed by Windows if a job dies
_held = {'on': False}


def _take():
    while not _held['on']:
        try:
            _lock.seek(0)
            msvcrt.locking(_lock.fileno(), msvcrt.LK_NBLCK, 1)
            _held['on'] = True
        except OSError:
            time.sleep(0.1)


def _free():
    if _held['on']:
        _lock.seek(0)
        msvcrt.locking(_lock.fileno(), msvcrt.LK_UNLCK, 1)
        _held['on'] = False


@persistent
def _pre(*_a):
    _take()
    _t['start'] = time.time()


@persistent
def _post(*_a):
    if _t['start']:
        took = time.time() - _t['start']
        rest = min(30.0, took / 9)
        _t['start'] = 0.0
        print('REST %.1fs after %.1fs' % (rest, took), flush=True)
        time.sleep(rest)
    _free()
    time.sleep(0.4)                     # long enough for a waiting job to take the next turn


bpy.app.handlers.render_init.append(_pre)
bpy.app.handlers.render_complete.append(_post)
bpy.app.handlers.render_cancel.append(_post)
