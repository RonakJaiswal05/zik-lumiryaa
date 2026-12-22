# LUMIRYAA render kit: full context for Claude on this Mac

You are helping the owner of this Mac (a MacBook Air, Apple M5) run a 3D render job for a
friend's design studio, ZIK Digital. Read this whole file before doing anything, and follow it
exactly. The studio has a hard deadline today and there is no time for a second attempt.

Everything the job needs is in this folder. Nothing here uploads anything, signs in anywhere,
or touches files outside this folder, except the result zips it puts on the Desktop.

---------------------------------------------------------------------------------------------

## 1. What this job is

LUMIRYAA is a premium Indian skincare brand. Its website homepage shows each product in its
own "world": a short looping film of the real product on a deep crimson studio set.

This kit renders the **product layer** of those films for **all four products**, in this order
(the order they are needed):

| # | product (name in the scripts) | the pack, as built in 3D |
|---|-------------------------------|---------------------------|
| 1 | `night`: Repair & Reset Night Cream | frosted red glass jar filled with cream, real label in ivory, scarlet cap |
| 2 | `cleanser`: Velvet Melt Cleanser | matte red squeeze tube standing on a glossy red flip cap |
| 3 | `serum`: Velvet Radiance Serum | matte red dropper bottle, silver collar, white bulb |
| 4 | `spf`: Radiance Veil Moisturiser + Sunscreen SPF 50 | matte red tube, vertical LUMIRYAA wordmark, glossy cap |

**What the frames look like:** each rendered frame (`f_XXXX.png`) is a PNG with a **transparent
background**: only the pack and its soft shadow (the floor is invisible; it only catches the
shadow and bounces red light onto the pack). In Finder you will see the red pack floating on
white or a checkerboard. That is correct. The kit then lays each frame onto the approved crimson
background (`assets/plates/`): those are the `comp_XXXX.png` check pictures and, for the films,
the finished videos `out/site/lumiryaa_<product>_<desk|phone>.mp4`.

The jar was measured from the real product; the other three were built from the brand's
approved 3D mock-ups (outline, colours, printed artwork). The light, colour and framing were
matched to the approved concept frames.

**Every product follows the same standard:**
- the same lights and camera (8.5 degrees down, 100 mm lens);
- every pack fits the same box on screen, centred: the tall packs fill its height, the wide jar
  fills its width;
- the same motion: a slow, gentle sway of 30 degrees each way. Each loop is 8 seconds at
  25 fps, 200 frames, seamless.

Because the sway passes every angle twice, only **101 of the 200 frames are rendered**:
`f_0000` to `f_0050` and `f_0150` to `f_0199`. The studio fills in the rest from these. So
each finished folder has **101 PNGs** and the numbers jump from 0050 to 0150. That is correct.

Each product renders in two framings:

| framing | size        | what it is for |
|---------|-------------|----------------|
| desk    | 1920 x 1080 | desktop homepage |
| phone   | 1080 x 1920 | phone homepage and 9:16 reels |

Rendering uses Blender's Cycles engine on the Mac's GPU (Metal), which the scripts pick
automatically.

## 2. Files in this folder

| file | what it does |
|------|--------------|
| `run_on_mac.sh` | the only thing you run: `test` or `film` (see sections 4 and 5) |
| `film.py` | builds each scene, frames the camera, renders the frames |
| `nc_kit.py` | the Night Cream jar, the set, lights, render settings, GPU choice |
| `packs.py` | the cleanser, serum and SPF packs, built from the mock-up data in `assets/` |
| `comp.py` | used by the studio afterwards (not on this Mac) |
| `assets/` | label and pack artwork, outlines, and each product's look settings (`look_*.json`) |
| `READ ME FIRST.txt` | the same steps in short, for a person |
| `PROMPT_TO_PASTE_IN_CLAUDE.txt` | the prompt the owner pasted to you |

**Do not edit any of these files.** If something fails, report it (section 6) instead of
changing code.

## 3. Before you start: check the Mac

Run these and keep the output, because the owner sends it back:

```bash
sw_vers
system_profiler SPHardwareDataType | grep -E "Model Name|Model Identifier|Chip|Memory"
pmset -g batt | head -2
df -h ~ | tail -1
/Applications/Blender.app/Contents/MacOS/Blender --version | head -1
```

- **Power:** the Mac must be on its charger. If `pmset` says "Battery Power", ask the owner to
  plug it in before you render.
- **Disk:** the frames take about 1.5-2 GB. Stop and tell the owner if there is less than 6 GB free.
- **Blender** must be 5.x; 5.3 is what the studio tested with.
  - If Blender is missing or older than 5.0, **ask the owner before installing anything**.
  - Then install Blender 5.3 for macOS, Apple Silicon, from https://www.blender.org/download/
    (the .dmg: open it and drag Blender into Applications). If Homebrew is installed,
    `brew install --cask blender` also works, as long as it gives 5.x.
  - After installing, open Blender once from Applications so macOS clears its first-launch
    check, then quit it.
- **Lid and sleep:** the scripts run under `caffeinate`, so the Mac won't sleep while they
  render. The lid must stay open.
- **Other apps:** close heavy apps (browsers with many tabs, video calls, games).
- **An older version of this kit:** if there is an older kit folder or an older `out/` folder
  from an earlier Night Cream test, ignore it. Use only this folder.

## 4. Step one: the test (do this now)

From inside this folder:

```bash
nohup bash run_on_mac.sh test > out_test_console.txt 2>&1 &
```

Check on it every minute or two with `tail -6 out_test_console.txt` until it prints
`ALL_DONE test` and `Done`.

What it does: for each of the four products, desk and phone, it renders 2 frames at full final
quality: frame 0 (the pack facing the camera) and frame 50 (the sway at its widest, the pack
turned 30 degrees). That is 16 frames, each with its render time. It takes roughly 5 to 15
minutes. The very first frame is slower, because Blender compiles its GPU kernels once.

What you should see printed (numbers will differ):

```
Using Blender 5.3.x
BLENDER 5.3.x MODE test PRODUCTS ['night', 'cleanser', 'serum', 'spf'] QUALITY final
CYCLES_DEVICE METAL
FRAMING 1920 1080 pack h=0.568 w=0.328 centre=0.530 dist=0.532 shift=...
FRAMES night desk to render: 2 of 2
FRAME night desk 0000  ...s
FRAME night desk 0050  ...s
CYCLES_DEVICE METAL
FRAMING 1080 1920 pack h=... w=... centre=0.340 ...
...  (the same for cleanser, serum and spf)
ALL_DONE test
Done ... Send back: ~/Desktop/lumiryaa_test_out.zip
```

Check every point below:
1. **GPU:** every `CYCLES_DEVICE` line says `METAL`. If any says `CPU`, the GPU was not used
   and the films would take far too long. Stop and report it.
2. **Framing:** every desk `FRAMING` line says `centre=0.530` and every phone line `centre=0.340`
   (give or take 0.003). On desk, the tall packs (cleanser, serum, spf) show `h=` about 0.78-0.82
   and the jar `w=` about 0.32-0.33. On phone, the tall packs show `h=` about 0.36-0.38 and the
   jar `w=` about 0.55-0.57.
3. **The pictures:** 16 PNGs in `out/check/<product>/desk/` and `out/check/<product>/phone/`.
   Open all eight `comp_0000.png` (the frame laid on its background; select them in Finder and
   press the space bar). In each you should see:
   - one red pack, centred, sharp, on the crimson set with a warm glow behind it and a soft
     shadow to the right of its foot;
   - no hard edge or patch around the pack, no grey or white pack, no visible grain on the pack.

   And per product:
   - **night:** a red frosted jar with a red cap, the ivory label readable on the front:
     an emblem in a circle, "LUMIRYAA", "REPAIR & RESET NIGHT CREAM", "0.3% Retinol + 2% Saffron";
   - **cleanser:** a red tube standing on its glossy cap (crimped end at the top), emblem,
     "LUMIRYAA", "VELVET MELT CLEANSER", "5% Niacinamide + 2% Neem" in gold;
   - **serum:** a red bottle with a silver collar and a white dropper bulb, emblem, "LUMIRYAA",
     "VELVET RADIANCE SERUM", "1% Cica Exosomes + 4% Kumkumadi" in gold;
   - **spf:** a red tube on its cap, "RADIANCE VEIL MOISTURISER + SUNSCREEN" at the top left,
     a tall vertical "LUMIRYAA" down the right side, "SPF 50 PA+++" lower down.

   Frame 0050 shows the same pack turned to one side.
4. **Work out the time** from the frame times printed. For each product use its frame **0050**
   times (frame 0000 of the first product includes the one-time GPU compile):
   - one product ≈ 101 × (its desk 0050 seconds + its phone 0050 seconds), plus about 2 minutes;
   - all four = the sum of the four;
   - `film fast` takes roughly half the render time.

   Tell the owner, for final and for fast: the total in hours and minutes and **the clock time
   each would finish if started now**, for Night Cream alone and for all four.

The script puts `~/Desktop/lumiryaa_test_out.zip` on the Desktop: the 16 test frames plus the
log. Tell the owner to send that zip back to the studio (WhatsApp as a document is fine), along
with your time estimates and the Mac details from section 3.

**Then stop and wait.** Do not start the films until the owner says go. The studio checks the
test frames on the real background first.

## 5. Step two: the films (only when the owner says go)

The studio needs the frames back by about **6:30 to 7 pm today**, the owner's local time. Before
starting, compare the finish times from the test with that deadline:

- If **final** quality finishes all four with at least 20 minutes to spare: run final.
- If final would be too late but **fast** fits: tell the owner, and with their OK run fast.
- If even fast would be too late for all four: tell the owner the numbers. The usual choice is
  fast, left running: Night Cream comes first, and the Desktop zip is refreshed after every
  product, so whatever is done by the deadline can be sent and the rest follows later.
- If the studio or the owner names a quality or a set of products, do exactly that.

Run it in the background, so it keeps going even if your own session is interrupted:

```bash
nohup bash run_on_mac.sh film > out_film_console.txt 2>&1 &         # final quality, all four
nohup bash run_on_mac.sh film fast > out_film_console.txt 2>&1 &    # or: fast, all four
nohup bash run_on_mac.sh film fast serum spf > out_film_console.txt 2>&1 &   # only some products
```

Check on it with `tail -3 out_film_console.txt`. It prints a line per frame with the time left
for the current product, and a `=== <product> finished` line after each product. Keep the owner
posted about every 15-20 minutes.

What it does, for each product in turn (night, cleanser, serum, spf):
1. renders its 101 frames for desk, then for phone, into `out/<product>/desk/` and
   `out/<product>/phone/`;
2. lays them on the background and encodes `out/site/lumiryaa_<product>_desk.mp4` and `_phone.mp4`,
   plus the same on the banner-coloured background (`..._banner.mp4`); a `FINISH` line per video;
3. refreshes `~/Desktop/lumiryaa_film_out.zip` with the videos of every product finished so far,
   plus the log.

It is **resumable**. If it stops for any reason (Ctrl+C, sleep, a crash), run the same command
again: frames already on disk are skipped and it carries on where it stopped. If a crash
leaves a half-written frame, delete that one file (the newest `f_XXXX.png`, if it is 0 bytes or
does not open) before running again.

When it finishes (or at the deadline, for the products done so far), check:
- 101 files in each finished folder:
  `for d in out/night out/cleanser out/serum out/spf; do for f in desk phone; do [ -d $d/$f ] && echo "$d/$f $(ls $d/$f | wc -l)"; done; done`
- open a few frames from the middle (for example `f_0025.png` and `f_0175.png`): the same pack,
  turned a little one way and the other way.

- open one MP4 per product in `out/site/` and watch it loop once.

Then tell the owner to send `~/Desktop/lumiryaa_film_out.zip` back (the 16 videos, well under
200 MB: WhatsApp as a document, Google Drive or AirDrop). Keep the `out/` folder on the Mac until
the studio confirms it has everything.

## 6. If something goes wrong

Report it instead of editing the code. Show the owner:
- the command you ran;
- the last 40 lines of the log: `tail -40 out/test_log.txt` or `tail -40 out/film_log.txt`;
- the Mac details from section 3.

Common cases:
- **"Blender is not in Applications"**: install it (section 3, with the owner's OK).
- **"This kit needs Blender 5.x"**: install 5.3 (section 3, with the owner's OK).
- **macOS says Blender "cannot be opened" or is "damaged"**: open Blender once from
  Applications by right-clicking it and choosing Open, then run the script again.
- **`CYCLES_DEVICE CPU`**: Metal was not found. Report it with the Mac details. Don't run the
  films on the CPU.
- **Out of memory, or Blender quits mid-render**: close other apps and run the same command
  again (it resumes).
- **A `Traceback` or `Error` line**: stop, and send the studio the last 40 lines of the log.

## 7. Please don't

- Edit `film.py`, `nc_kit.py`, `packs.py`, `comp.py`, `run_on_mac.sh` or anything in `assets/`,
  or change any setting.
- Upload anything anywhere, sign in to anything, or install anything other than Blender.
- Start the films before the owner says go.
- Delete the frame folders before the studio confirms it has the result.
- Leave anything running when the job is done. `caffeinate` stops by itself when the script ends.
