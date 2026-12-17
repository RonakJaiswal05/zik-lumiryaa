---
name: Lumiryaa
description: A four-step ritual shelf in lime-plaster red, waiting for brass light.
colors:
  lime-plaster-red: "#A62825"
  niche-shadow: "#4a0f0c"
  deep-wall: "#2a0707"
  ivory: "#F4ECE1"
  ivory-muted: "#e9d9c6"
  brass-light: "#F0C98A"
  warm-paper: "#EFE5D6"
  red-ink: "#3b1210"
  red-ink-muted: "#6b3a33"
typography:
  display:
    fontFamily: "Marcellus, Georgia, serif"
    fontSize: "clamp(2rem, 1.1rem + 2.6vw, 3.25rem)"
    fontWeight: 400
    lineHeight: 1.08
    letterSpacing: "-0.005em"
  headline:
    fontFamily: "Marcellus, Georgia, serif"
    fontSize: "clamp(2rem, 1.2rem + 2.4vw, 3.25rem)"
    fontWeight: 400
    lineHeight: 1.08
    letterSpacing: "-0.005em"
  numeral:
    fontFamily: "Marcellus, Georgia, serif"
    fontSize: "clamp(2.1rem, 1.3rem + 2.6vw, 4rem)"
    fontWeight: 400
    lineHeight: 1
    fontFeature: "tnum"
  tagline-devanagari:
    fontFamily: "Deva, Tiro Devanagari Hindi, serif"
    fontSize: "clamp(2.6rem, 1.4rem + 4vw, 5rem)"
    fontWeight: 400
    lineHeight: 1.25
  title:
    fontFamily: "Marcellus, Georgia, serif"
    fontSize: "1.6rem"
    fontWeight: 400
    lineHeight: 1.08
  lead:
    fontFamily: "Aspekta, system-ui, sans-serif"
    fontSize: "clamp(16px, 1.2vw, 18px)"
    fontWeight: 400
    lineHeight: 1.6
  body:
    fontFamily: "Aspekta, system-ui, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.6
  label:
    fontFamily: "Aspekta, system-ui, sans-serif"
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.4
rounded:
  bar: "2px"
  frame: "4px"
  slot: "10px"
  panel: "14px"
  plate: "18px"
  pill: "999px"
spacing:
  gutter: "20px"
  container: "1240px"
  band: "clamp(72px, 9vw, 128px)"
  section-gap: "56px"
components:
  button-brass:
    backgroundColor: "{colors.brass-light}"
    textColor: "{colors.deep-wall}"
    rounded: "{rounded.pill}"
    padding: "0 22px"
    height: "46px"
  button-brass-hover:
    backgroundColor: "#f6d7a4"
  button-ghost:
    backgroundColor: "transparent"
    textColor: "{colors.ivory}"
    rounded: "{rounded.pill}"
    padding: "0 22px"
    height: "46px"
  button-on-paper:
    backgroundColor: "{colors.lime-plaster-red}"
    textColor: "{colors.ivory}"
    rounded: "{rounded.pill}"
    padding: "0 22px"
    height: "46px"
  button-on-paper-hover:
    backgroundColor: "#8f201d"
  input-contact:
    backgroundColor: "rgba(42,7,7,.35)"
    textColor: "{colors.ivory}"
    rounded: "{rounded.pill}"
    padding: "0 18px"
    height: "52px"
  step-panel:
    backgroundColor: "{colors.deep-wall}"
    textColor: "{colors.ivory}"
    rounded: "{rounded.panel}"
    padding: "26px 26px 24px"
    width: "min(420px, calc(100% - 32px))"
  dose-slot:
    backgroundColor: "{colors.lime-plaster-red}"
    textColor: "{colors.brass-light}"
    rounded: "{rounded.slot}"
    padding: "14px 16px"
  dose-plate:
    backgroundColor: "{colors.lime-plaster-red}"
    textColor: "{colors.ivory}"
    rounded: "{rounded.plate}"
    padding: "clamp(22px, 3vw, 40px)"
  ritual-chip:
    backgroundColor: "rgba(244,236,225,.06)"
    textColor: "{colors.ivory}"
    rounded: "{rounded.pill}"
    padding: "10px 18px 10px 12px"
---

# Design System: Lumiryaa

## Overview

**Creative North Star: "The Shelf Waiting for Light"**

The page is a lime-plaster niche in a red wall. Four product shapes stand on a lit shelf, and time is the interface: each reveal is brass light reaching a silhouette and filling it with the real pack. Everything warm and bright on the page is that same light, so brass is reserved for what glows: rims, countdown numerals, the reveal beam, prices, focus rings, the primary action. The rest of the world is plaster red in three depths, with ivory type.

Reading happens in bands. The red world alternates with warm paper bands set in red ink, so long copy (the doses, the family) reads like a printed sheet laid against the wall. Density is low: one idea per band, wide band padding, a single 1240px column. Type is calm and upright: Marcellus for anything spoken in the brand's voice, Aspekta for everything practical, Devanagari for the tagline and herb names at display size in brass.

The shelf, the lockup, the pack cut-outs and the photographic shelf are the brand's own assets from the live Shopify theme, not drawn for this page. The system's job is to frame them, never to imitate them.

**Key Characteristics:**
- Red wall in three depths (plaster, niche, deep) with ivory type.
- Brass is the only light, and the only primary-action colour on red grounds.
- Warm paper reading bands in red ink, alternating with red and deep bands.
- Unrevealed facts sit under brass redaction bars, never blurred or faked.
- Sentence case everywhere; no uppercase labels, no tracking.
- One expressive motion, the light-sweep reveal; everything else is a short fade.

## Colors

A monochrome red world lit by a single warm metal, with a paper stock for reading.

### Primary
- **Lime-Plaster Red** (#A62825): the brand red. Owns the red bands (the tagline band, sign-up, ritual set), the dose plate, the dose slot inside the step panel, and the primary button on paper. Also the heading colour on paper.

### Secondary
- **Brass Light** (#F0C98A): the only light in the world. Countdown numerals, Devanagari tagline and herb names, prices, step and reveal-date accents, redaction bars on red, hairlines (at 18 to 35% alpha), the silhouette glow, the reveal beam, focus rings, selection, and the brass primary button. Its warmer, brighter relatives in the reveal beam and halo (rgba(255,226,170) to rgba(255,244,220)) are the same light at full intensity, never a separate accent.

### Neutral
- **Niche Shadow** (#4a0f0c): the page ground and the wall around the shelf; the hero scene's edge vignette fades into it on every viewport, mobile included.
- **Deep Wall** (#2a0707): the step panel, the ritual band, the solid header, and the button text on brass.
- **Ivory** (#F4ECE1): primary text and headings on every red ground; the toast surface.
- **Muted Ivory** (#e9d9c6): secondary text, units, captions and nav links on red.
- **Warm Paper** (#EFE5D6): the reading bands (doses, family) and the walkthrough chrome.
- **Red Ink** (#3b1210): body text and redaction bars on paper.
- **Muted Red Ink** (#6b3a33): leads, captions and line icons on paper.

### Named Rules
**The One Light Rule.** Brass is the only light. Anything that glows, counts down, costs money or takes focus is brass; nothing else is. On paper the light is absent, so actions and focus turn red instead.

**The Redaction Rule.** A fact not yet revealed is shown as a solid bar the width of the hidden text (brass on red, red ink on paper, 2px corners, 0.78em tall). Never blur, never mask with a placeholder word, and never put the real value in the page code.

## Typography

**Display Font:** Marcellus (with Georgia, serif)
**Body Font:** Aspekta 400 and 500 (with system-ui, sans-serif); the rupee sign comes from a subset Inter face
**Devanagari:** local Deva face (with Tiro Devanagari Hindi, serif)

**Character:** Marcellus is carved and quiet, a label engraved in brass; Aspekta is the plain, legible voice that explains doses and dates. The Devanagari tagline ज्ञान विज्ञान निखारः is set as display, never as decoration.

### Hierarchy
- **Display** (400, clamp(2rem, 1.1rem + 2.6vw, 3.25rem), 1.08): the hero headline over the upper wall, ivory, balanced.
- **Headline** (400, clamp(2rem, 1.2rem + 2.4vw, 3.25rem), 1.08): band headings; ivory on red, red on paper.
- **Numeral** (400, clamp(2.1rem, 1.3rem + 2.6vw, 4rem), 1, tabular): countdown digits in brass, units in muted ivory 12.5px below.
- **Tagline Devanagari** (400, clamp(2.6rem, 1.4rem + 4vw, 5rem), 1.25): the tagline band in brass; herb names use the same face at clamp(2rem, 1.3rem + 2vw, 3rem) and 2rem in the panel.
- **Title** (400, 1.35 to 2rem, 1.08): card, column and panel titles in Marcellus; shelf tags use 13 to 19px.
- **Lead** (400, clamp(16px, 1.2vw, 18px), 1.6, max 58ch): the paragraph under a band heading.
- **Body** (400, 16px, 1.6): running text; 14.5 to 15px inside panels and lists.
- **Label** (400 or 500, 12.5 to 14px): units, captions, fine print, form labels. Sentence case, no letter-spacing.

### Named Rules
**The Spoken-Voice Rule.** Marcellus carries what the brand says (headings, prices, doses, quotes, numerals); Aspekta carries what the shopper needs to act (labels, dates, fine print, buttons). Never set a button or a label in Marcellus.

**The No-Shouting Rule.** No uppercase, no tracked-out labels, no small text above a heading. Hierarchy comes from face and size alone.

## Layout

A single centred column, `min(1240px, 100% - 40px)`, inside full-bleed bands. Bands pad clamp(72px, 9vw, 128px) top and bottom; content inside a band opens 48 to 64px below its lead. Bands alternate grounds in a fixed rhythm: red niche hero, paper, red, paper, deep, red, then the deepest footer (#1f0505).

The hero is a 3:2 scene, capped by viewport height (`min(100%, 100svh * 1.5)`), with the shelf top at 72.8% of the scene and products placed by percentage so they stand at true relative size. The headline sits at 11% from the top, the countdown and primary action at 4.5% from the bottom. On desktop the step panel docks right and the whole shelf slides left just enough to keep the tapped product visible beside it.

Breakpoints: 1024px (panel docks right above, becomes a bottom sheet below, max 56svh), 900px (nav collapses to the primary action; two-column grids stack), 700px (hero becomes a 1:1 crop with copy and countdown flowing above and below the scene; the teaser becomes 3:5), 420px (herb grid to one column). Multi-column groups (three pillars, four herbs) are divided by brass hairlines, not gutters or cards.

## Elevation & Depth

Depth is mostly light and tone, not shadow. The shelf photograph and gradients carry the room's depth; surfaces that float above it (the step panel, the dose plate, the toast) take one long, soft, low-opacity shadow tinted toward the wall's own dark. Hairlines in brass at 18 to 35% alpha separate rows and columns.

### Shadow Vocabulary
- **Panel float** (`box-shadow: 0 24px 60px -12px rgba(10,1,1,.6)`): the step panel over the shelf.
- **Plate lift** (`box-shadow: 0 30px 60px -28px rgba(59,18,16,.55)`): the red dose plate on paper.
- **Toast** (`box-shadow: 0 12px 30px -10px rgba(0,0,0,.5)`): the add-to-bag confirmation.
- **Header rule** (`box-shadow: 0 1px 0 rgba(240,201,138,.18)`): the header once solid.
- **Silhouette glow** (`filter: drop-shadow(0 0 10px rgba(240,201,138,.45))`): hover and focus on a shelf item.

### Named Rules
**The Light-Not-Lift Rule.** Interactive objects on the wall answer with brass light (glow, halo, rim), never with a lift or a heavier shadow.

## Shapes

Two families. Actions and tokens are full pills (999px): buttons, the contact field, ritual chips, benefit lists, placeholder tags. Surfaces are softly squared: the dose slot (10px), the step panel (14px, 18px top corners as a mobile sheet), the dose plate (18px), photo frames (4px), redaction bars (2px). The hero scene has no corners: its edges dissolve into the wall through gradient vignettes. Product silhouettes are umber-black cut-outs of the real packs, rim-lit in brass from the window side.

## Components

### Buttons
Quiet, solid, warm.
- **Shape:** full pill (999px), 46px tall (52px beside the contact field, 40px in the mobile header), 22px side padding, Aspekta 500.
- **Brass (primary on red and deep):** brass ground, deep-wall text; hover lightens to #f6d7a4.
- **On paper:** the primary turns lime-plaster red with ivory text; hover #8f201d.
- **Ghost:** transparent with an inset 1px ivory hairline at 45%; hover adds an 8% ivory wash.
- **Press:** scale to 0.96 over 150ms ease-out. Focus: 2px brass ring, 3px offset (red on paper).

### Chips
- **Ritual chip:** pill, 6% ivory wash with an inset 1px brass hairline at 30%; a 30 by 44px product slot (brass-tinted silhouette before reveal, the real cut-out after), title in Aspekta 500 15px, herb or step in muted ivory 13px. Joined by a brass arrow.
- **Benefit tag:** pill, 1px brass outline at 35%, 14px text, inside the step panel.

### Cards / Containers
- **Dose plate:** red slab on paper, 18px corners, plate-lift shadow, rows of step label (muted ivory 14px) and dose (Marcellus, brass) divided by brass hairlines. Revealed doses resolve from a 4px blur over 0.6s.
- **Family frame:** 5:4 (16:10 on mobile) paper-toned gradient, 4px corners, a single line icon and caption until the photograph arrives.

### Inputs / Fields
- **Contact field:** pill, 52px, 1px brass outline at 50%, deep-wall wash at 35%, ivory text, brass caret, placeholder ivory at 74%.
- **Focus:** 2px brass ring, 2px offset. **Error:** message in brass below the field with `aria-invalid`; focus returns to the field.

### Navigation
Fixed header, transparent over the hero, turning deep wall at 94% with a brass hairline after 40px of scroll. Ivory lockup at 44px (36px mobile) top-left; nav links in muted ivory 15px, ivory on hover; the brass "Tell me first" pill last. Below 900px only the pill remains. Hidden entirely during the teaser.

### Shelf Item (signature)
A button per product standing on the shelf: silhouette image, contact shadow, hidden halo, and a brass beam. Reveal: the halo washes in, a blurred brass beam crosses left to right while the real pack wipes in under `clip-path: inset(0 100% 0 0)` to `inset(0)`, 1.15s at cubic-bezier(.2,0,0,1) after a 0.25s pause, then the silhouette fades out. Under the shelf, a centred tag names the step in Marcellus with a brass date (before) or price (after).

### Step Panel (signature)
Opens on tapping a shelf item. Deep-wall card with a brass hairline border, 14px corners, panel-float shadow; slides 16px in from the right over 0.35s (bottom sheet below 1024px). Contents in order: title (step verb before reveal, product name after), a brass subtitle line, herb in Devanagari and Marcellus, the dose slot (red, brass Marcellus, redacted until reveal), benefit tags, then either the reveal date or the price and Add to bag. Escape and outside click close it; focus returns to the item.

### Countdown
Days, hours, minutes and seconds in brass Marcellus numerals with muted ivory units and half-brass colon separators. Digits change instantly, never roll or flip. Paired with a two-line "until" note and the primary action.

## Do's and Don'ts

### Do:
- **Do** keep brass (#F0C98A) for light, numerals, prices, focus and the primary action only (The One Light Rule).
- **Do** hide unrevealed names, doses and prices under redaction bars sized to the text, and keep the real values out of the page code.
- **Do** set long reading on warm paper (#EFE5D6) in red ink (#3b1210), headings in lime-plaster red.
- **Do** separate columns and rows with brass hairlines (18 to 35% alpha) instead of boxing them into cards.
- **Do** let the hero's edges dissolve into the niche shadow (#4a0f0c) on every viewport, so the shelf reads as part of the wall.
- **Do** reserve expressive motion for the light-sweep reveal; everything else is a 150 to 350ms fade or slide, and every move has a `prefers-reduced-motion` fallback (the reveal becomes a 0.3s fade; ambient light and dust are removed).
- **Do** use the brand's own shelf, lockup and pack cut-outs from the Shopify theme; product imagery is never redrawn.

### Don't:
- **Don't** introduce a second accent colour or a cool tone anywhere in the world.
- **Don't** set uppercase or letter-spaced labels, or a small line of text above a heading.
- **Don't** put a product on a black ground; silhouettes stand on the red shelf, rim-lit in brass.
- **Don't** blur or fake an unrevealed product; the silhouette and the redaction bar are the only pre-reveal forms.
- **Don't** animate countdown digits.
- **Don't** answer hover on the shelf with lift or scale; answer with brass glow.
