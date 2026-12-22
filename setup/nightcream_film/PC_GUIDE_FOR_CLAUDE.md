# LUMIRYAA product films on the Windows PC (RTX 3060 Ti): full context for Claude

Read this whole file before running anything. This PC belongs to the person you are helping
(the studio owner). It renders tonight, overnight, at the **highest quality**: time is not the
limit, quality is.

## What this job is

LUMIRYAA is a premium Indian skincare brand. Its homepage shows each product in its own
"world": a short looping film of the real product on a deep crimson studio set.

This kit renders all four films, desktop and phone:

| product | the pack |
|---------|----------|
| `night`: Repair & Reset Night Cream | frosted red glass jar filled with cream, ivory label, scarlet cap |
| `cleanser`: Velvet Melt Cleanser | matte red tube standing on a glossy red flip cap |
| `serum`: Velvet Radiance Serum | matte red dropper bottle, polished silver collar, white bulb |
| `spf`: Radiance Veil Moisturiser + Sunscreen SPF 50 | matte red tube, tall vertical LUMIRYAA wordmark |

**How a film is made:**
1. Blender (Cycles, on the NVIDIA card) renders the real 3D pack and its soft shadow on a
   transparent background, 101 frames per film. The pack slowly sways 30 degrees each way, so
   every angle comes twice and only half the frames need rendering.
2. In the `finish` step, the same Blender lays each frame onto that product's approved
   background (`assets/plates/`, made from the approved concept frames), fills in the mirrored
   half, and encodes `out\site\lumiryaa_<product>_<desk|phone>.mp4`. It does this twice: on the
   approved crimson set (`plates/`) and on the same set graded to the wall colour behind the
   model in the homepage banner (`plates_banner/`, files ending `_banner.mp4`). The studio picks
   one later. Each video is 8 s, 25 fps, 200 frames, seamless loop: desk 1920 x 1080, phone
   1080 x 1920.

Quality **ultra** (the default here) renders at twice the size (3840 x 2160 desk, 2160 x 3840
phone) with 512 samples and the high-quality denoiser, then scales down. That keeps the small
label print razor sharp. **high** is the same at 256 samples, roughly half the time.

## Files

| file | what it is |
|------|------------|
| `run_on_pc.ps1` | the only thing you run (`test` / `film`) |
| `PC test.bat`, `PC film.bat` | the same, as double-click files for the owner |
| `film.py`, `nc_kit.py`, `packs.py` | the scenes, lights, packs, render and finish steps |
| `assets/` | label artwork, pack outlines, per-product looks (`look_*.json`), the backgrounds (`plates/`) |
| `run_on_mac.sh`, `CONTEXT_FOR_CLAUDE.md`, ... | the Mac version of the same job, not used here |

**Do not edit any of these files.** If something fails, report it (see "If something goes wrong").

## 1. Check the PC

```powershell
Get-CimInstance Win32_VideoController | Select-Object Name, DriverVersion
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv
Get-CimInstance Win32_Processor | Select-Object Name
[math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory/1GB)
Get-PSDrive -PSProvider FileSystem | Select-Object Name, @{n='FreeGB';e={[math]::Round($_.Free/1GB)}}
```

- **GPU:** an NVIDIA RTX card (here a 3060 Ti, 8 GB). The NVIDIA driver should be recent (550 or
  newer). If it is much older, tell the owner to update it with NVIDIA's app or from nvidia.com
  before rendering, because Blender 5 needs it for OptiX.
- **Disk:** about 6 GB free on the drive with this folder (the 4K frames take 3-5 GB).
- **Blender 5.x** in `C:\Program Files\Blender Foundation\Blender 5.x\`. If it is missing, ask the
  owner before installing Blender 5.3 for Windows (x64) from https://www.blender.org/download/
  (the installer, or `winget install BlenderFoundation.Blender`). If Blender lives elsewhere, set
  `$env:BLENDER` to its blender.exe before running.
- **Overnight safety** (tell the owner, they do it in Settings): pause Windows Update for a week
  (Settings > Windows Update > Pause updates), so it cannot restart the PC at night. Plug in and
  close games and heavy apps. The script keeps the PC awake itself (the screen may turn off).

## 2. The test (about 10-20 minutes)

From inside this folder:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\run_on_pc.ps1 test ultra
```

It renders 16 frames at full ultra quality (4 products x desk/phone x the front and the sway at
its widest), lays each on its background, and prints:
- `GPU back-end used: OPTIX` (or `CUDA`). **If it says CPU, stop**: the graphics card was not
  used. Report it with the GPU details.
- every `FRAMING` line: desk `centre=0.530`, phone `centre=0.340` (give or take 0.003);
- the seconds per frame for each product, the estimated time for the films, and the clock time
  they would finish if started now.

Then **look at all 16 pictures** in `out\check\<product>\desk\` and `...\phone\`:
`comp_0000.png` (front) and `comp_0050.png` (turned 30 degrees) on the crimson set, and
`comp_banner_0000.png` / `comp_banner_0050.png` on the darker banner-coloured set. Each must show:
- one sharp red pack, centred, on the set with the soft glow behind it, a soft shadow to the
  right of its foot, no hard edge or patch around the pack, no text from a website on it;
- **night:** red frosted jar, red cap, ivory label: emblem, "LUMIRYAA", "REPAIR & RESET NIGHT CREAM";
- **cleanser:** red tube on its glossy cap, emblem, "LUMIRYAA", "VELVET MELT CLEANSER", gold line;
- **serum:** red bottle, bright silver collar, white bulb, "VELVET RADIANCE SERUM", gold line;
- **spf:** red tube, "RADIANCE VEIL MOISTURISER + SUNSCREEN" top left, tall "LUMIRYAA" down the right.

The 16 pictures and the log are also zipped to `Desktop\lumiryaa_test_out.zip`.

Tell the owner: pass or fail per product (with anything that looks wrong), seconds per frame,
the estimated total and finish time for ultra.

## 3. The films (overnight)

Pick the quality from the test estimate:
- **ultra** if all four finish within about 12 hours (that is, by the morning);
- otherwise **high** (about half the time);
- if the owner names a quality or products, do exactly that.

Ask the owner for the go, then start it in its own window so it keeps running if this session
ends:

```powershell
Start-Process powershell -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-NoExit','-File',"$PWD\run_on_pc.ps1",'film','ultra'
```

(or the owner double-clicks `PC film.bat`). Products render in this order: night, cleanser,
serum, spf. Night Cream is ready first. The log is `out\film_log.txt`; check it with
`Get-Content out\film_log.txt -Tail 5 | Select-String 'FRAME|FINISH|==='`.

After each product the PC writes `out\site\lumiryaa_<product>_desk.mp4`, `_phone.mp4`,
`_desk_banner.mp4` and `_phone_banner.mp4`. When all four are done, the 16 videos are also
zipped to `Desktop\lumiryaa_films.zip`.

It is **resumable**: if the PC restarts or anything stops it, run the same command again and it
carries on from the last finished frame. If a crash left a broken last frame (0 bytes, or it
won't open), delete that one `f_XXXX.png` first.

When it is done, check:
- 101 files `f_*.png` in each `out\<product>\desk` and `out\<product>\phone`;
- 16 MP4s in `out\site\` (8 crimson, 8 `_banner`), each 8 seconds; open one per product and watch it loop once.

## If something goes wrong

Don't change code. Show the owner the command, the last 40 lines of the log
(`Get-Content out\film_log.txt -Tail 40` or `out\test_log.txt`), and the PC details from step 1.

- **CPU instead of OPTIX/CUDA:** update the NVIDIA driver, then test again.
- **Out of GPU memory:** close other apps that use the GPU (games, browsers with video) and run
  the same command again (it resumes). If it still fails, use quality `high`.
- **`Traceback` or `Error`:** stop and send the last 40 lines of the log to the studio.

## Please don't

- Edit any kit file or change settings.
- Upload anything anywhere or sign in to anything. Install nothing but Blender (with the owner's OK).
- Delete `out\` before the studio confirms it has the videos.
