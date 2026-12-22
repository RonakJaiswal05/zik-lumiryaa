# Lumiryaa banner film: master prompts for Higgsfield

## The film in one line

One unbroken, locked-off take:
1. A sheet of handmade paper carries two red ink drawings, the saffron crocus on the left (Ayurveda) and the DNA helix on the right (science).
2. A fingertip tears it open between them, and a real woman looks through the gap.
3. She lets go, the paper falls, and she steps back into a dim red room.

That is "Knowledge became science. Science became care." told without a word. The site lays the words over the footage, so **the footage itself never contains text**.

## Why the current banner reads as AI, and what replaces it

| What gives it away now | What these prompts ask for instead |
| --- | --- |
| Poreless, glossy, perfectly even skin and a generic face | Pores, fine facial hair, uneven tone, an undereye shadow, a mole, untidy brows, no makeup |
| Weightless flakes floating in a black void, lit differently from her | Heavy cotton paper that stretches, tears in real pulls and drops; nothing in the air |
| A four-point sparkle in the bottom-right corner of the current footage, the generator's visible mark | New footage from a paid Higgsfield plan, which adds no visible mark |
| Drawings floating over the paper as a separate layer | Ink sitting in the paper fibres, tearing with the paper |
| Beauty lighting from everywhere | One window, camera left, the same light on the paper and on her |
| A digital look | 50 mm lens, Kodak Portra 400, fine grain, true colour, slight edge softness |
| Physics that don't add up | One camera position for the whole film, and every distance worked out |

**Do this if you can:** a real photo still beats any generated face. Take one daylight phone photo of an actual model behind a real torn sheet of khadi paper (about ₹100 from a stationery shop), with the camera on a stool 85 cm from the paper. Use it as keyframe A and skip step 1.

**Casting:** "an Indian woman in her early thirties" is my call, because the brand is Indian and Ayurvedic and the current face doesn't read that way. Change it if the client has someone in mind, and keep every skin and hair detail.

## The set, so every prompt agrees

| | |
| --- | --- |
| Camera | Full-frame, 50 mm, on a tripod at her eye level, square to the paper. It never moves. |
| Paper | One sheet of handmade cotton-rag paper, stretched taut on a frame bigger than the shot, so no edge of the frame shows. It sits 85 cm from the lens. |
| Her | 10–15 cm behind the paper while she looks through. At the end she stands about 2 m from the lens. |
| Room | A lime-plaster wall in deep oxblood red, 1.5 m behind her. |
| Light | One tall north-facing window, camera left, 45° to the scene, slightly above eye level. Daylight around 5000 K, warmed by the room. The paper bounces some fill. Nothing else: no rim light, no hair light, no reflector. |
| Text zones | The site's words sit in the centre band of the first frame, the right third of keyframe A, and the right half of keyframe B. Those zones stay plain. |

## Models and credits

Your plan has **589.74 credits**. Prices are from higgsfield.ai/pricing (updated 18 Dec 2026) and Higgsfield's Seedance 2.5 pricing post. The Generate button always shows the real cost before you run, so check it there.

| Step | Model | How many | Credits |
| --- | --- | --- | --- |
| 0. Cast the woman | Higgsfield Soul 2.0 | 8–12 | Free: your plan includes 5,000 Soul generations |
| 1. Keyframe A | Nano Banana 3, 2K, masked edit | 6–8 | Free while Unlimited is on (up to 2K, on the website) |
| 2. Keyframe B | Nano Banana 3, 2K | 4–6 | Free while Unlimited is on |
| 3. Video drafts | Seedance 2.5, 480p, 12 s | 4 | About 36 each, so about 144 |
| 3. Final video | Seedance 2.5, finish the best draft at 1080p | 1 | Not published. About 170 if it's double the 720p price (84 for 12 s) |
| **Total** | | | **About 300**, which leaves room for 2–3 more drafts |

The free generations only work on the Higgsfield **website**, with Unlimited switched on. If the button shows a credit cost, Unlimited isn't covering that run. Your plan has no unlimited video model, so the video always costs credits.

## Step 0: cast the woman (image)

**Model:** Higgsfield Soul 2.0, 3:4, 2K, general style with no preset. Make 8–12 and pick one face. That one picture is her identity for every later step, so **get the client to approve it first.**

```
Casting photograph of an Indian woman in her early thirties, head and shoulders, facing the camera, calm and unsmiling, a hint of warmth in her eyes. Medium-brown skin with a warm olive undertone, an oval face with a slightly asymmetric jaw, dark brown eyes, full natural eyebrows with stray hairs. Real, unretouched skin: visible pores on the nose and cheeks, fine facial hair on the cheek and jaw, faint darker patches on the cheekbones and upper lip, slight shadow under the eyes, one small mole near the jaw, a natural sheen on the forehead. No makeup, clear balm on the lips. Black-brown hair, centre-parted, in a loose low bun with a few flyaway strands. Small plain gold studs and a tiny gold nose stud. A plain deep red ribbed cotton crew-neck knit. Standing against a plain warm off-white wall, lit by one soft window from the left, with the far side of her face in gentle shadow. Shot on a 50mm lens at f/4 on Kodak Portra 400: fine grain, true skin colour, nothing smoothed. She looks like a real person photographed in daylight, not a model in a campaign.
```

---

## Step 1: keyframe A, the face through the tear (image)

**Model:** Nano Banana 3, 2K, as a masked edit. The mask lets it paint only inside the white area, so your paper, both drawings and the right third can't change. If the website doesn't take a mask file, paint the same area with its brush. Nano Banana Pro with the same prompt and no mask is the backup.

**Settings:** 16:9. Make 6–8 and keep the best.

**Attach, in this order:**
1. `start_frame_paper.png`, the image to edit.
2. `mask_tear.png`, as the mask.
3. The face you chose in step 0, as a reference.

In the prompt below, "the woman in the second attached image" means that step 0 face.

```
Edit this photograph. Keep the paper sheet, its fibre texture, its soft light from the left and both red ink drawings (the saffron crocus on the left, the DNA helix top right) exactly as they are, the same size and in the same place, line for line.

THE TEAR: tear one hole through the paper. Its centre sits 42% from the left edge and 45% from the top, and it is about a third of the frame wide and slightly taller than wide. This is thick handmade cotton paper, so it does not snap cleanly: the edge is ragged and irregular, feathered with a 3-6 mm fringe of loose white cotton fibres that catch the light. You can see the thickness of the paper along the tear. Three or four flaps curl back toward the camera, each casting a thin soft shadow onto the sheet. Neither drawing is touched by the hole.

HER: close behind the hole, 10-15 cm behind the paper, the woman in the second attached image (keep her face exactly) looks straight into the lens. Her face fills most of the hole, eyes slightly above the hole's centre. She is calm and unsmiling, with only a hint of warmth in the eyes. Not a model pout, not a smile.
Face: medium-brown skin with a warm olive undertone, an oval face, a slightly asymmetric jaw, dark brown eyes, full natural eyebrows with stray hairs, untouched.
Skin, unretouched: visible pores on the nose and cheeks, fine vellus hair on the cheek and jaw catching the light, faint darker patches on the cheekbones and upper lip, slight shadow under the eyes, one small mole near the jaw, a natural sheen on the forehead and nose (not oil, not glow).
No makeup except clear balm on the lips. Lips natural, slightly uneven in colour.
Hair: black-brown, centre-parted, pulled into a loose low bun, with a few flyaway strands at the temples.
Jewellery: small plain gold studs and a tiny gold nose stud.

HAND: the index and middle fingertips of her right hand hook over the lower edge of the tear, pressing the paper slightly. Five fingers, short natural nails, no polish, visible knuckle creases and cuticles.

LIGHT: the same window light from the left that lights the paper falls through the hole onto her face. The torn edge casts a soft, ragged shadow across part of her right cheek. Behind her the room is dim and warm. Light ratio on her face about 3:1.

CAMERA AND LOOK: photographed, not rendered. Full-frame camera, 50mm lens at f/4, focus on her eyes, the paper's front surface slightly soft. Kodak Portra 400 film scan: fine even grain, soft highlight roll-off, true-to-life skin colour, gentle warmth, nothing oversharpened.

FRAME: the right third of the frame is plain paper with nothing on it. Nothing new is added anywhere else on the sheet.

NO: text, letters, logo, watermark, sparkles, glow, halo, bloom, lens flare, retouched or airbrushed skin, glossy skin, makeup, nail polish, extra or fused fingers, a second hand, CGI-looking paper, paper flakes or particles in the air.
```

**Keep a frame only if:** the hand has five clear fingers, both drawings are untouched, her skin has pores, and the right third is clean. **Show this frame to the client before you go further.**

## Step 2: keyframe B, the last frame (image)

**Model:** Nano Banana 3, 2K, as a normal generation with references and no mask.

**Settings:** 16:9. Make 4–6.

**Attach:** your chosen keyframe A, and the step 0 face as a second reference.

```
The same woman as in the attached photograph: the same face, skin, eyebrows, mole, hair, gold studs and nose stud, unchanged.

SHOT: the same camera as the attached photograph, a 50mm lens at eye level, square to the scene, now with her standing about 2 metres away. Medium shot from the top of the head to just above the waist. Her face is centred about 38% from the left edge of the frame and her eyes sit about 38% from the top. Her body turns very slightly toward the window, her face square to the lens, and she looks just past the lens. Calm, still, unposed, arms relaxed at her sides.

WARDROBE: a deep red ribbed cotton crew-neck knit (the colour of dried sindoor, brick-red rather than pink), slightly worn and lightly pilled, sleeves pushed up to the forearms.

ROOM: a lime-plaster wall in deep oxblood red, 1.5 metres behind her, with a softly uneven, hand-trowelled surface. It falls into near-black shadow across the whole right half of the frame, which stays completely empty.

LIGHT: one tall window, camera left, at 45 degrees, slightly above eye level: soft, warm daylight that falls off quickly. The far side of her face and body drop into shadow, with a light ratio of about 4:1. No rim light, no hair light, no fill.

SKIN AND LOOK: exactly as in the attached photograph, with pores, fine facial hair, uneven tone and no retouching. 50mm at f/2.8, focus on the eyes, Kodak Portra 400 scan, fine grain, true colour, deep but not crushed shadows.

NO: text, letters, logo, watermark, paper anywhere in the frame, particles, haze, glow, halo, rim light, beauty lighting, glossy skin, makeup, a different face.
```

## Step 3: the video

**Model:** Seedance 2.5, mode "omni reference". If it fails twice, use Cinema Studio Video 3.0, which also takes a first and last frame, with the same prompt.

**Settings:** 16:9, 12 seconds, audio off, high bitrate. Make 4 drafts at 480p, about 36 credits each. Finish only the best draft at 1080p within 7 days; the button shows the price.

**Attach:**

| File | Role |
| --- | --- |
| `start_frame_paper.png` | Start frame |
| Keyframe B | End frame |
| Keyframe A | Reference image 1: her face and the tear |
| `ref_helix_ink.png` | Reference image 2: the helix drawing |
| `ref_crocus_ink.png` | Reference image 3: the crocus drawing |

```
STATIC CAMERA. One continuous take on a locked-off tripod: no pan, no tilt, no zoom, no dolly, no shake, no cuts, no speed ramps. Real-time speed. This film is scrubbed frame by frame as a visitor scrolls a website, so every single frame must be clean, sharp and stable.

SET: a full-frame camera with a 50mm lens at eye level, square to a large sheet of handmade cotton-rag paper. The sheet is stretched taut 85 cm in front of the lens and fills the frame edge to edge. Behind it is a dim room with a deep oxblood-red lime-plaster wall. The only light is a tall window camera left: soft daylight that lights the paper and, later, her.

INK: two drawings are printed in fine red ink in the paper's fibres: a saffron crocus on the left and a DNA double helix at the top right, exactly as in reference images 2 and 3 and as placed in the first frame. They are as fixed as the paper's texture. They move only when the piece of paper they are on moves. They never redraw, animate, float, glow, blur or change shape.

0.0-2.0s: stillness. The paper hangs still in the daylight. Only the faintest breath of air moves the sheet, a millimetre at most. The light is steady.
2.0-3.0s: from behind, a single fingertip presses into the paper just left of centre. The paper dents outward toward the camera, stretching, with the fibres whitening at the pressure point.
3.0-5.5s: the paper punctures, and the tear opens slowly in three distinct pulls, each a short pause apart. Thick cotton paper stretches before it gives: the edges feather into white fibres, the tear follows the grain irregularly, and the flaps bend back toward the camera with their thickness visible. The hole grows to exactly the shape in reference image 1. The drawings stay intact on their sides.
5.5-7.5s: the woman from reference image 1 is right behind the hole, matching that image: the same face, the same direct calm gaze into the lens, her fingertips hooked over the lower edge. She holds almost still, breathes once visibly through her shoulders, and blinks once, slowly. The torn edge casts a ragged shadow on her cheek.
7.5-9.5s: she lets go of the edge. The sheet gives way and its two halves drop out of frame to the floor under their own weight. Each swings once as it falls, heavy, like thick fabric-paper, not like a feather. The window light now falls fully on her, and the oxblood wall is revealed.
9.5-11.0s: she steps back two unhurried paces into the window light and settles, her body turned very slightly toward the window, her face square to the lens.
11.0-12.0s: she holds still, matching the last frame exactly, and breathes.

HER, IN EVERY FRAME: the same woman as reference image 1, with an identical face and features: medium-brown skin with a warm olive undertone, visible pores, fine facial hair, uneven tone, one small mole near the jaw, untidy natural brows, no makeup, black-brown hair in a loose low bun with flyaways, small gold studs and a tiny gold nose stud, and a deep red ribbed cotton knit. Her movements are unhurried, human and slightly imperfect.

LOOK: a real photograph in motion. Kodak Portra 400 film: fine even grain that stays consistent across frames, soft highlight roll-off, true-to-life colour, gentle warmth, deep but not crushed shadows. 24 frames per second, natural motion blur only on moving parts, nothing oversharpened. Silent.

NEVER: text, letters, numbers, logos, watermarks, subtitles; floating particles, flakes, confetti, dust, smoke, haze, sparkles, glow, bloom, halos, lens flares, light leaks; CGI or plastic-looking paper; plastic, waxy or airbrushed skin; morphing faces; extra, missing or fused fingers; any camera movement; flicker; a change in lighting; slow motion.
```

### Reject a take if

- The camera moves at all, even by a few pixels.
- A drawing changes shape, redraws itself, or leaves the paper.
- Any text, number or mark appears.
- A hand has the wrong number of fingers.
- Her face drifts from keyframe A at any point.
- The skin turns smooth or glossy, or anything glows.
- Paper breaks into flakes, or anything floats in the air.
- The light flickers or changes.

### If a take fails, add the matching line at the very top of the prompt and run it again

| Problem | Line to add |
| --- | --- |
| Camera drifts | `The camera is bolted down. Not one pixel of camera movement in the whole film.` |
| Drawings morph | `The two red drawings are printed ink, identical to reference images 2 and 3 in every frame, like a stain in the paper.` |
| Face changes | `Her face matches reference image 1 exactly in every frame: the same eyes, nose, brows, mole and skin.` |
| Tear is too fast or explodes | `The tear is slow and effortful, three seconds long, the paper stretching before it gives.` |
| Particles or flakes | `Nothing is in the air at any moment. The paper stays in large pieces.` |
| Plastic skin | `Unretouched skin with visible pores and fine hair, as in a Kodak Portra 400 scan.` |
| Falling paper looks wrong | `Both halves fall straight down out of frame within one second.` |

## After you have it

Send me the MP4. I'll:
- cut it into the scroll frames;
- take the old drawn-on ink layer off the site, since the drawings now live in the footage;
- time "Skinimalism." to split along the real tear, "Four products. Nothing extra." to appear while she looks through, and the thesis line to sit in the dark half at the end.

One video serves desktop and phone, which is why the face stays near the centre.

If "the one we attached" is a different drawing from the crocus, send it and I'll redo `start_frame_paper.png` and its reference with it.
