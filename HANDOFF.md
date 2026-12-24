# LUMIRYAA: handoff (updated 24 Dec 2026, 08:05 IST, home PC)

Read this first when you continue, on any computer. `HANDOVER.md` is the older Shopify build
handover (store, themes, scripts); this file is the current state of the work.

## The project in one paragraph

LUMIRYAA is a premium Indian skincare brand (client: Abhinn Mittal; WhatsApp group
"LUMIRYAA x ZIK"). We (ZIK Digital) rebuilt its site as a Shopify OS 2.0 theme on
**bbvjit-ng.myshopify.com** (IST).
- **Live theme:** Lumiryaa 192910295318. Pushes to it hit the live site, so they need `LUM_ALLOW_LIVE=1`.
- **Rollback:** Horizon 192563249430.
- **Unpublished, scheduled for the launch:** Countdown 193257734422 and Pre-launch 193258455318.
- The source of every theme change is `theme/`. The countdown and pre-launch themes are built
  from it (`setup/build_teaser_theme.py`, `setup/build_prelaunch_theme.py`, output in
  `theme_teaser/` and `theme_prelaunch/`).

**Launch timeline** (nothing may appear before its social reveal, not even in page code):
- 25 Dec: teaser.
- 1 Jan 2027 00:00: site opens.
- Fri 8 Jan 12:00: Night Cream reveal.
- Fri 15 Jan 12:00: Cleanser, Serum and SPF reveal.

## Done today (22 Dec)

1. **Banner tear film live** (opening5, a model tearing through paper) on all 3 themes. Frames:
   `website_source/seq/opening5.*`.
2. **9:16 reel for Flow/Instagram** done with Higgsfield Seedance 2.5 (56 credits). The balance is
   now 1336.49, **below the 1400 floor**, so no more Higgsfield spend without the user's yes.
   - Files are in `setup/reel/`: the 720p take, a 1080x1920 upscale, the frames used and the prompt.
   - The tear and shred are right; the ending is face-on, not the planned last-frame pose.
3. **The four homepage product films are being remade in real 3D (Blender)** from the real packs.
   No AI footage and no Higgsfield for these, as the user ruled. Details below. This is the main
   open job.

## Render run on the home PC (23 Dec): read this before touching the films

**Do not start `run_on_pc.ps1` on the home PC, and do not edit `setup/nightcream_film` or `setup/lab_films` on another
computer while this runs.** The renders are run by `setup/lab_films/run_queue.ps1`, which reads
`setup/lab_films/queue.txt` before every job. It is resumable: after a stop, start it again and it carries on.
```powershell
Start-Process powershell -WindowStyle Hidden -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File',"$PWD\setup\lab_films\run_queue.ps1"
```
- Logs: `setup/lab_films/out/queue_log.txt` and `log_<job>.txt`. Finished jobs: `queue_done.txt`.
- `rest.py` keeps the graphics card at 90 % (the user's limit) and makes all renders take turns. Load it before every GPU render.
- The PC lost power about 03:22 on 23 Dec and came back at 09:14. Windows shows the same kind of cut on 13, 18, 19 and 20 Dec.
  Nothing restarts the queue by itself yet (asked the user).
- Rendered frames, drafts and logs are not in git (`.gitignore`); they exist only on the home PC. Finished films are in git.

**Order (user, 23 Dec):** desktop films first, then phone, then the two Night Cream films again with the real, filled jar,
then leaf to lab. Quality stays ultra.

| Film | State at 08:05 on 24 Dec |
|---|---|
| Serum, Cleanser, SPF, Night Cream desk | **Finished and checked**, crimson and banner tone: `setup/nightcream_film/out/site/` |
| Serum, Cleanser, SPF, Night Cream phone | **Finished and checked**, same folder. Night Cream in two sizes (`_codexsize` = smaller jar) |
| Leaf to lab, four pairs | neem rendering, all four ready about 12:45 |

- The user paused the renders from 21:24 to 23:52 on 23 Dec to use the PC. If they ask again: stop `run_queue.ps1` and its
  Blender right after a frame is written; it carries on from there.

- **Night Cream was changed on 23 Dec.** The first films matched the Codex frame, which shows a flat dark maroon jar. The user
  said it looks fake and wants the real jar filled with cream: crimson glow through frosted glass, smoky band below, thin ruby
  foot line, rosy satin lid. They approved the new look at full quality ("Yes, that's it"),
  then asked for it to be "identical" to the real jar. So on 24 Dec the jar was measured on `refs/jar_photos` (p07 and p02):
  lid, gap, glass and foot heights and roundings (`nc_kit.build_jar`), the size and place of every line of print
  (`label_bake.py`, `assets/label_blocks.npy`), the pale gold ink, and a satin metal lid with its own light (`cap_*`, `own` in the look).
  - Not compared yet with the user's own jar video: it is not on the home PC. The cream's colour follows the numbers the laptop took from it.
  - The last "e" of "radiance" in the tagline is damaged in `label_mask.png`. It sits at the back and never shows in the films.
  - The look is in `setup/nightcream_film/assets/look_night.json`. For this product the real jar beats the Codex match.
  - `lumiryaa_night_desk.mp4` and `lumiryaa_night_desk_banner.mp4` are the new jar since 24 Dec, 05:30. Any copy taken before that is
    the old dark jar: replace it. The old frames are kept only on the home PC, in `out/dark_jar/`.
- `setup/nightcream_film/stills/`: first frames as PNG, for posters and the product page. `night_desk_0000/0050/0150.png` are transparent (made with
  `setup/lab_films/make_stills.py`). `night_phone_0000.png` is transparent too; `night_phone_banner_large/codexsize_0000.png` show both phone sizes.
- `setup/lab_films/check_film.sh <product> <framing> <folder>` checks a finished film: format, even motion, steady background,
  loop, and a 7-frame sheet. A small jump exactly on a keyframe is only the encoder; the `c_*.png` frames show the real motion.
- Night Cream on the phone: the kit standard shows the jar at 0.55 of the width, Codex at 0.37.
  `setup/lab_films/finish_codex_size.py` makes the Codex size from the same frames. The user still has to choose.
  `finish night phone` deletes the Codex-size MP4s, so run `finish_codex_size.py` after it.
- Saving: the user allowed saving finished films, pictures and notes to `wip` through the morning of 24 Dec without asking each time.

**"From leaf to lab" (the section below the ritual) is being remade in Blender too**, in `setup/lab_films/`:
neem, kumkumadi, hibiscus and saffron, 78 frames each, 3200 px. All four looks are approved and queued.
`node setup/lab_films/pack_labs.mjs` packs the finished frames into the format of `website_source/seq/lab*.webp`
and `labs.json` (into `out/site`; it does not touch the site).

## Product films: where they stand

Everything is in **`setup/nightcream_film/`**, and that folder is a complete render kit.

**How a film is made**
1. Blender 5.3 (Cycles) renders the real pack plus its soft shadow on a transparent background:
   `film.py`, `packs.py`, `nc_kit.py`.
   - Packs: the Night Cream jar is measured from the real jar. Cleanser, Serum and SPF come from
     the client's mock-ups via `prep_packs.py`.
   - The floor is a shadow catcher that still bounces the room colour onto the pack.
2. `film.py ... finish` lays each frame onto a background "plate", mirrors the frames and encodes
   the MP4s with Blender's own encoder.
3. Plates:
   - `assets/plates/`: the approved Codex concept frames (`refs/codex/`) with the Codex pack and
     text removed by `plates2.py`. This is the scarlet "Codex crimson" set.
   - `assets/plates_banner/`: the same plates graded by `banner_tone.py` to the oxblood wall
     behind the model at the end of the banner (`refs/banner_end_frame.png`).
   - Every film is finished on **both** sets, giving `lumiryaa_<product>_<desk|phone>.mp4` and
     `..._banner.mp4`. Switching sets only needs `finish` re-run, never a re-render.
4. **Decision:** the user asked which background is better. I recommended the **banner tone** and
   the user went with it ("work harder if we can make it better"). The client still has to see it.
   - Comparison sheets: `setup/nightcream_film/look/banner_tone_vs_crimson_desk.jpg` and `banner_tone_phone.jpg`.
   - Suggested client message: "We matched the product backgrounds to the wall colour behind the
     model in the banner, so the homepage flows as one shoot, and the packs stand out more."

**The standard (same for all four)**
- **Motion:** a ±30° sine sway, 8 s, 25 fps, 200 frames, seamless. Only 101 frames are unique and
  rendered; `finish` fills in the rest.
- **Desk** 1920x1080: box_h 0.76, box_w 0.32, centre 0.53.
- **Phone** 1080x1920: box_h 0.35, box_w 0.55, centre 0.34.
- Tall packs fill the box height; the jar fills its width.
- The camera looks down 8.5°, with a 100 mm lens. The Night Cream uses `elev` 4 so only a sliver of
  the cap top shows, as in Codex.
- **Room colour** (since this evening, in film.py `LOOK`): set (0.031, 0.0068, 0.0062) and world
  (0.0077, 0.0017, 0.0015). That is the banner oxblood, so no pink bounce glow on the packs.
- **Per-product looks** are in `assets/look_<product>.json`: lights, materials and shadow, tuned by
  agents against Codex and then re-tuned for the banner room.

**Quality presets** (last argument):
- `ultra`: 2x supersampled (4K), 512 spp, HQ denoise. This is the one for tonight.
- `high`: the same at 256 spp, about half the time.
- `final`, `fast`, `draft`.

**Status at 18:15: everything merged and tested. Ready for the overnight render.**
- **Round 1** (Codex match, 4 product agents + 1 plate agent): merged.
- **Round 2** (re-tune for the banner room, 4 product agents + 1 plate agent): merged.
  - **All four looks** were re-tuned for the oxblood room:
    - a softer key light from camera-left that falls off to a darker right side, like the model's light in the banner;
    - the pink edge glow is gone;
    - the Night Cream ink no longer glows (`ink_glow` removed);
    - the serum bulb is now a neutral off-white;
    - the cleanser cap is glossy red.
  - **`plates_banner`** now carries the banner wall's painted, mottled canvas texture (made by
    `banner_plates2.py` from `refs/banner_end_frame.png`). The phone glow is no longer egg-shaped.
  - **Grain in film.py `finish` and comp.py** went from σ0.8 to **σ1.6/255**. An H.264 test
    (`video_test.py`) showed 1-code contour banding on the dark floor at 0.8, and none at 1.6.
    The cost is about 2x file size.
- **Final check sheets:** `setup/nightcream_film/look/banner_room_final_desk.jpg` and
  `banner_room_final_phone.jpg`. Each shows the banner end frame, then the four packs.
- **Known small things** (agents' notes, all optional):
  - The serum's polished collar clips to white on its left panel. The Codex frame does the same.
  - The Night Cream cap is the hottest red in the frame. If it looks too bright beside the model,
    try `cap` [0.52, 0.05, 0.07].
  - The cleanser cap shows two small glints. If they look too strong, set `top` to 0.03.
  - The SPF has no Codex-style highlight band, because it turned pink in this room.
- **Kit test:** a fresh unzip with `run_on_pc.ps1 test draft` (CPU, NC_SCALE=8) passed: all four
  products, 16 composites, estimates printed.
- **Kit zip for other machines:** `C:\Users\HP\Downloads\Lumiryaa_M5_render_kit.zip` (25 MB, office
  laptop only). The repo folder `setup/nightcream_film/` is the same kit, identical file for file,
  plus `refs/`, `tools/` and `look/`. On the home PC, just use the repo folder.

## Next steps

1. **Home PC: replaced by the render run described above.** The steps below are only for a computer that is not already rendering:
   - Install Blender 5.3 if it's missing.
   - Pause Windows Update for a week, so it can't restart the PC overnight.
   - Then, from `setup/nightcream_film/`, run the test:
     ```powershell
     powershell -NoProfile -ExecutionPolicy Bypass -File .\run_on_pc.ps1 test ultra
     ```
     It prints `GPU back-end used: OPTIX` (stop if CPU), the s/frame, the total and the finish
     time. Look at `out\check\*\*\comp_banner_0000.png`.
   - Then run the films (the PC stays awake by itself):
     ```powershell
     Start-Process powershell -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-NoExit','-File',"$PWD\run_on_pc.ps1",'film','ultra'
     ```
     Or double-click `PC test.bat`, then `PC film.bat`. Full guide: `PC_GUIDE_FOR_CLAUDE.md`.
   - If ultra would run past the morning, use `high`.
   - The run is resumable: run the same command again after any stop.
   - Output: `out\site\lumiryaa_<p>_<desk|phone>[_banner].mp4` (16 files), also zipped to
     `Desktop\lumiryaa_films.zip`.
   - The Mac (a friend's M5 Air) is the backup: `run_on_mac.sh`, `CONTEXT_FOR_CLAUDE.md`, `PROMPT_TO_PASTE_IN_CLAUDE.txt`.
2. **Before relying on the run,** check the test pictures for every product: one sharp pack, no
   patch or edge around it, a soft shadow, a crisp label.
3. **Tomorrow, putting the films on the site:**
   - The homepage film plays each world as `vid/w_<id>.mp4`, plus `_m` for mobile, with posters
     `img/w_<id>.webp`, all set in `theme/snippets/lum-seq.liquid`.
     - ids: cleanser, serum, sunscreen, nightcream.
   - Use the `_banner` MP4s. Remux them with `+faststart`, make the posters and update `lum-seq`.
   - Fix `PROD_K` in `theme/assets/lumiryaa-film.js`: the sizes are inconsistent (night 0.36 vs
     tubes 0.6), and the new films need one standard.
   - **Reveal rules:** the Night Cream film may appear only from 8 Jan 12:00, the other three only
     from 15 Jan 12:00.
     - That includes page code: the pre-launch and countdown themes must not reference them before then.
   - Rebuild and push the countdown and pre-launch themes, and live with `LUM_ALLOW_LIVE=1`.
     Publish only on the user's word.
4. Send the client the banner-tone comparison (and the reel).
5. Older open items:
   - delete the failed Higgsfield jobs from history;
   - test the phone waitlist;
   - make the theme switches for 25 Dec and 1 Jan.

## How to check a look quickly (no GPU needed)

```bash
python setup/nightcream_film/tools/lookcheck_b.py --kit setup/nightcream_film --product serum --framing desk --scale 30 --tag t1
```
This renders a draft on the CPU and lays it on the banner plate. It writes a sheet with ours on
top and, below, the banner frame and the Codex pack crop. `lookcheck.py` does the same against
the Codex crimson.

## Rules that stay in force

- **Publishing:** never publish or switch themes without the user's explicit yes. Pushes to
  192910295318 are live.
- **Git:** daily work goes to `wip` only; never push main.
- **Secrets:** no `.env`, passwords or API keys in the repo. Never enter passwords; the user signs in.
- **Content:** no AI-made label text and no fabricated reviews.
- **PRODUCT.md:** "Nothing that looks AI-generated. No black backgrounds behind products." No
  product before its reveal, in page code too.
- **Higgsfield:** price first, get a yes, keep the 1400 floor. None for the 3D films.
- **Paid video finishes:** show a draft before paying for one.
- Don't use the mock-up folder's `AI_Generations`.
- Don't modify the public "Lumiryaa Homepage" artifact (8091ec2a-…).
- Don't repeat the client's phone number anywhere.
