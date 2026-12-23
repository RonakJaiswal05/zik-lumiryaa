# "From leaf to lab" in Blender: brief for the four builders

LUMIRYAA is a premium Indian skincare brand. On its homepage, right after the ritual shelf, "From leaf to
lab" shows four pairs: an Ayurvedic ingredient turns into its clinical partner as the visitor scrolls. The
current footage is AI-made (glass leaves, sparkles, swirling threads, a watermark). It is replaced by real
3D, in the same oxblood studio as the product films, at the highest quality. The owner's words: "highest
quality only, very finished work". The client dislikes anything that looks AI-generated and disliked
cream splashing around.

## The shared studio (`lab_kit.py`, owned by the lead: do not edit)

- One room, one camera, one light direction (soft key from the front left) and one clear glass dish at the
  origin for all four pairs. Only what is in and above the dish changes, so the pairs cut together.
- You write one file: `pairs/<pair>.py` with `build(L)` and `pose(L, t)`. `pose` must depend on `t` only
  (frames are rendered in any order). Bake or compute anything simulated inside `build`.
- 78 frames, t = frame/77. The site plays them in 3 s with its own ease-in-out, so move at an even pace:
  t 0-0.10 the plant, whole and still; 0.10-0.88 the change; 0.88-1 the clinical partner, settled.
- Units are metres; floor z = 0; contents rest on `L.DISH_FLOOR` (2.2 mm); inside radius `L.DISH_R` (40.2 mm).
- Helpers: `L.glass_mat` (glass, liquids; colour liquids with density/absorb only), `L.principled`, `L.ramp`,
  `L.lerp`, `L.clamp`, `L.subject_light` (an extra light for your objects, only if really needed), `L.project`.
- **Stay in the box:** everything inside x 28-72 % and y 12-80 % of the frame at every t (phones crop the
  sides). In metres roughly x within +-0.055 and z up to 0.086 (camera moved closer at 01:12). Text sits bottom left, bottom right and
  bottom centre of the frame.

## Drafts

    powershell -NoProfile -ExecutionPolicy Bypass -File "C:\Users\ronak\Projects\ZIK\lumiryaa\setup\lab_films\draft.ps1" -Pair <pair> -Frames 0,20,40,60,77 -Width 640 -Spp 32

It renders on the processor and writes `out\draft\<pair>\f_XXXX.png` and `sheet.jpg`. Open the pictures and
look at them. Two drafts run at once on this PC, others wait their turn, so ask for only the frames you need.
Before you finish, render frames 0, 38 and 77 at `-Width 1280 -Spp 96` and judge them at full size.

## The bar

- It must pass as a macro photograph from a product shoot: right botany, real scale, thickness, small
  irregularities, subsurface light in leaves and petals, wet or dry where it should be, contact with the dish.
- No sparkles, star glints, glow trails, swirls, energy effects, floating magic, neon, smoke. Nothing splashes.
- The change must be physical and calm: something crumbles, melts, dissolves, settles or clears. Every frame
  between must also look good, because visitors stop mid-scroll: no popping, no intersecting messes, no morph mush.
- No text, no labels, no claims, no brand marks in the picture.
- Moderate geometry: the PC has 16 GB of memory. Keep a frame under about 3 million triangles, use instancing
  or geometry nodes for grains.
- Everything procedural: no downloads, no asset libraries, no AI images.

## House rules

- Only create or edit your own `pairs/<pair>.py` (and files under `out/draft/<pair>/`). Never touch
  `setup/nightcream_film/`: its render is running and reads those files.
- Never use the GPU, never stop or kill any Blender process you did not start, no git commands, no publishing.
- There is no Python on this PC outside Blender; use Blender's Python, ffmpeg or node.
