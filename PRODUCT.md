# Product

Lumiryaa: a premium Indian skincare brand of four products that form one ritual (Cleanse, Treat, Protect, Repair), sold from a Shopify store. Built by Zik Digital for TASV Cosmeceuticals Pvt. Ltd., Kota, Rajasthan.

## Platform

web

## Stack

- Live store: Shopify OS 2.0 theme in `theme/` (Liquid, vanilla JS, generated inline CSS), store bbvjit-ng.myshopify.com.
- Approved static prototype in `website_source/` (HTML, CSS, JS) is the visual and copy reference.
- Pre-launch prototype in `prelaunch/`: static HTML/CSS/JS, published as a claude.ai artifact for client review.

## Users

- Shoppers in India looking for skincare they don't have to research: busy, phone-first, often on mobile data. (Inferred from the brand story and the approved prototype; not confirmed by research.)
- The client (the founding family) reviews and approves every launch step.

## Product Purpose

Sell a four-step ritual where every product pairs one Ayurvedic ingredient with one clinical active, at doses printed on the front of the pack.

## Positioning

"Skincare should not feel like a second job." Four products, decided for you. Knowledge (Ayurveda), science (clinical actives at doses that matter), radiance: the tagline ज्ञान विज्ञान निखारः.

## Operating Context

Launch sequence (confirmed by the user, 17 Dec 2026):
- Teaser from Fri 25 Dec: logo, film and countdown only.
- Site opens 1 Jan 00:00 IST with no products shown.
- Repair & Reset Night Cream revealed and on sale Fri 8 Jan, 12 pm IST, in sync with its social post.
- The other three revealed from 15 Jan (dates set by the social calendar).
- Before a product's reveal the site may show its step, its Ayurvedic ingredient and its benefit words. Name, pack, dose and price stay hidden (user decision, 17 Dec 2026).

## Capabilities and Constraints

- No product may appear before its social reveal, including in page code.
- Prices include GST; cash on delivery offered; 7-day returns on unopened products (settings still to be confirmed by the client).
- Payments, GST and shipping are not set up on the store yet.

## Brand Commitments

- Brand red #A62825, cream, brass #F0C98A. Marcellus for display, Aspekta for text, a Devanagari face for the tagline.
- Nothing that looks AI-generated. No black backgrounds behind products.
- Label text and claims come only from the real pack artwork and approved copy. If it cannot be proved, it is not said.
- No invented reviews, testimonials or results.

## Evidence on Hand

- Real product cut-outs, packshots and the ritual shelf image in `theme/assets/`.
- Product copy transcribed from the packs in `website_source/assets/data.js`.
- Story copy in `website_source/story.html`.

## Product Principles

- One idea per screen; the products are the heroes.
- Every claim is provable and printed.

## Accessibility & Inclusion

- Readable on low-end phones and slow connections; motion respects reduced-motion settings.
- English first; Devanagari appears in the tagline.
