# The homepage banner as real video (23 Dec 2026). The frame bundle made the browser decode a full-HD picture 24 times a
# second on its main thread, which is what stuttered; an H.264 file is decoded by the graphics chip.
#   python setup/build_banner_video.py
# Same frames as setup/build_opening6.py (paper, the peek at frame PEEK, the tear, she stands), one file for all three stops.
# 30 fps, so on a 60 Hz screen every frame is held for exactly two refreshes (24 fps alternates between two and three).
# Key frames sit on the stops, so going back is an instant seek.
# Out: setup/banner_out/ban7_d.mp4 (1920 x 1080), ban7_m.mp4 (the part a phone shows, 1080 x 1080), stills ban7_*.webp, ban7.json
import json, subprocess, sys
from pathlib import Path
import cv2
import imageio_ffmpeg
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_opening6 import compose
OUT = Path(__file__).resolve().parent / 'banner_out'; OUT.mkdir(exist_ok=True)
FPS, PX, START = 30, 330, 2     # PX: left edge of the phone crop

def encode(frames, name, w, h, crf, peek):
    n = len(frames)
    keys = ','.join(f'{k / FPS:.4f}' for k in (0, peek, n - 1))
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-',
           '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-crf', str(crf),
           '-g', '30', '-force_key_frames', keys, '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', '-an', str(OUT / name)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(f.tobytes())
    p.stdin.close(); assert p.wait() == 0

film, peek = compose()
film = film[START:]; peek -= START; n = len(film)
crop = [f[:, PX:PX + 1080].copy() for f in film]
encode(film, 'ban7_d.mp4', 1920, 1080, 20, peek)
encode(crop, 'ban7_m.mp4', 1080, 1080, 21, peek)
for tag, k in (('0', 0), ('1', peek), ('2', n - 1)):
    cv2.imwrite(str(OUT / f'ban7_{tag}.webp'), film[k], [cv2.IMWRITE_WEBP_QUALITY, 82])
    cv2.imwrite(str(OUT / f'ban7_{tag}_m.webp'), crop[k], [cv2.IMWRITE_WEBP_QUALITY, 80])
edge = [[int(v) for v in f[950:, :].reshape(-1, 3).mean(0)[::-1]] for f in crop[::6]]
json.dump({'n': n, 'peek': peek, 'fps': FPS, 'edge': edge}, open(OUT / 'ban7.json', 'w'))
print(n, 'frames, peek', peek, {p.name: round(p.stat().st_size / 1e6, 2) for p in OUT.iterdir()})
print('bottom edge colours', edge)
