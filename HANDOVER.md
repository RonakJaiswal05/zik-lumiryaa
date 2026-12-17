# Lumiryaa on Shopify: handover

Store: **bbvjit-ng.myshopify.com** (the main store, from 9 Dec 2026)
Theme: **Lumiryaa** (id 192910295318), **published on 9 Dec 2026** and live at https://bbvjit-ng.myshopify.com. The previous theme, Horizon (id 192563249430), stays in the theme library unpublished: to roll back, publish Horizon again from Online Store > Themes.

- Theme editor: https://bbvjit-ng.myshopify.com/admin/themes/192910295318/editor

The first build went to a staging store, lumiryaa-ynwtu1pn.myshopify.com (theme 190442733794). Everything was then set up again on the main store: the same products, pages, Journal, menus, shop collection, film frames and videos, and the theme. The setup scripts now point at the main store; set `LUM_STORE=lumiryaa-ynwtu1pn.myshopify.com` to run them against staging.

## What is built

**Theme** (`theme/`, Online Store 2.0):

- **Homepage scroll-film:** the `lumiryaa-film` section and `assets/lumiryaa-film.js`.
  - Frame bundles and videos are served from Files.
  - `_m` videos load on screens narrower than 820px.
  - Reduced-motion support is included.
- **Product pages:**
  - `product.json` for the four steps and `product.ritual.json` for The Ritual.
  - 3D spin, gallery, buy box, accordions, world band and FAQ.
  - Every "Add the ritual" button adds The Ritual product.
- **Shop:** `collection.json`, with step chips, a concern filter, sorting and the comparison table.
- **Story pages:** Our story, Founders and Ingredients.
- **Journal:** the blog and article templates, with tag filters, read time and the "In this article" product.
- **Help pages:**
  - Help and FAQ, Contact (a Shopify contact form) and Track order.
  - Six policy pages that share one template.
- **Bag:** a cart drawer on every page and a full bag page, with a free-delivery bar and a ritual upsell.
- **Other templates:** 404, search, plain page, collections list, the password page (with the waitlist) and the gift card.
- **Accessibility and consent:**
  - Skip link, visible focus and focus-trapped drawers.
  - The cookie banner (essential or all) records consent through Shopify's Customer Privacy API.
- **Structured data and SEO:**
  - JSON-LD: Organization and WebSite on the homepage, Product and Breadcrumb on products, Article and Breadcrumb on articles.
  - Every page has its own title and description.
- **Checks:** Shopify theme check reports 58 files and no problems. Every Liquid file was validated.
- **Styles are inlined:** the stylesheets in `theme/assets/*.css` are the source, but pages read them from the `lum-css-*` snippets, so no stylesheet request holds up the first paint. After editing a `.css` file, run `node setup/build_inline_css.mjs` and push the snippets too.

**Store content** (created through the Admin API, and safe to re-run):

- **Products:** 5 products (the four steps and The Ritual), with `lumiryaa.*` metafields and published to the Online Store.
- **Pages:** 12 pages, each on its template:
  - our-story, founders, ingredients, help, contact, track-order.
  - privacy-policy, terms, refund-policy, shipping-policy, cookie-policy, disclaimer.
- **Shopify policies:** Terms of service, Refund and Shipping now use the Lumiryaa text.
- **Journal:** the blog holds 7 articles with hero images (with alt text), tags, dates, read times and linked products.
- **Menus:**
  - `main-menu`: Shop, The Ritual, Ingredients, Our story, Journal.
  - `mobile-menu`: the same, plus Founders.
- **Waitlist and newsletter:** sign-ups create Shopify customers tagged `waitlist` or `newsletter`.

## Search, AI answers and conversion (added 8 Dec 2026)

- **Structured data:**
  - Every page now describes the brand. That covers the name, legal name, address in Kota, founders, contact point, India as the area served, and social profiles once they're set.
  - **Product pages** add the delivery cost (free from ₹999), the 7-day free-pickup return policy, the actives and doses, the ritual step, and the product's questions as an FAQ.
  - **The shop** lists its products as a collection. **The Journal** lists its posts. **Each article** names the product it covers.
  - **Our story and Founders** are marked as about pages, **Contact** as a contact page, and **Help** as an FAQ page.
- **AI fact files:** `/llms.txt` (a short brand and product summary) and `/llms-full.txt` (directions, full ingredients, precautions and questions for every product, plus the Journal in full).
  - Both are built by `node setup/build_llms.mjs` from the same product data as the store. Re-run it after any price or formula change.
  - `/agents.md` stays as Shopify's own version, which shopping agents use to buy.
- **India signals:** the pages declare the language `en-IN`, the social cards use the `en_IN` locale, and a `geo.region` tag marks India.
- **Shop page:** `/collections/all` is now a real collection, "Shop the ritual". It has its own search title and description.
- **Homepage description:** the homepage falls back to the brand description from Theme settings > Search and AI answers.
- **Product pages:**
  - The delivery line now says "Free delivery on this product" when the product qualifies on its own.
  - A "From the Journal" list links to the articles about that product.
  - A slot below the questions takes app blocks, such as a reviews app.
- **Bag:** a reassurance line sits next to Checkout: GST included, cash on delivery, 7-day returns.
- **Apps:** a new "Apps" section can be added to any page in the theme editor.

## Checked on the main store (9 Dec 2026)

**Against the prototype:** all 17 pages, at 1440, 1296 and 390 wide, compared screenshot by screenshot with `website_source/`. They match, apart from these deliberate differences:

- **Shop:** the Concern filter.
- **Product pages:** the "From the Journal" cards, and the delivery line that says when a product ships free on its own.
- **Track order:** one field and a link to the account, until the courier is chosen.
- **Journal and articles:** 96px more space above the footer.
- **Homepage footer:** the social icons stay hidden until the handles are set.
- **Phones:** the footer's email field is a full 52px field. In the prototype it collapses to about 24px.
- **"Skin, up close" on the homepage:** the items not in focus are dimmed less (68% instead of 30%), so their text stays readable (4.5:1).

**Fixed along the way:**

- **Film frames and the 3D view:** the frame indexes left out a Content Credentials block in each bundle's first frame, which broke every frame after it. The indexes are now read from the files.
- **3D view:** it shows its first frame straight away, and downloads the full spin after the page has loaded.
- **Homepage downloads:** the homepage no longer loads all the world films up front. It downloads 14MB before scrolling, down from 31.5MB, and the rest arrives as you scroll.
- **Homepage stutter (10 Dec 2026):** the "From leaf to lab" footage (1600px, or 1100px on phones) was decoded at 1920px. Chrome does that resize on the page's main thread, about 50ms a frame, which made scrolling stutter. It is now decoded at its own size and enlarged by the GPU, which looks the same. A section that only touches the screen edge is no longer drawn. Measured on this laptop (Intel UHD 620), scrolling went from 54–56 fps with dozens of frozen frames to a steady 60 fps.
- **Journal descriptions:** article descriptions use the article's own summary, and excerpts are no longer escaped twice.
- **Accessibility:** heading order, field focus, spellcheck off on email fields, and in-page links landing clear of the header.

**Bag:** adding to the bag, the drawer and the bag page all work. Checkout was not tested, because payments aren't set up yet.

**Structured data:** it parses on every page.

**Lighthouse, mobile** (preview mode, simulated slow 4G):

| Page | Performance | Accessibility | Best practices | SEO |
| --- | --- | --- | --- | --- |
| Home | 42 | 97 | 79 | 100 |
| Product | 34 | 97 | 79 | 100 |
| Shop | 36 | 96 | 79 | 100 |
| Our story | 37 | 96 | 79 | 100 |
| Article | 36 | 96 | 79 | 100 |

- **The remaining fails are Shopify's own:**
  - The accessibility fail is the preview bar's frame title.
  - The best-practices fails are Shop Pay's third-party cookies and the preview bar.
- **The preview bar is gone now that the theme is published.** Measured with it blocked, Performance is 62 on the homepage, 46 on Our story and 41 on a product page, and first paint drops from about 5.5s to 2.5s.
- **What still costs most is Shopify's own code.** Its performance monitor and pixel manager take 1.5 to 2 seconds of main-thread time on a slowed phone, and every Shopify store loads them. Unthrottled, the homepage paints in 0.9s and Our story in 1.4s.
- **After launch,** judge speed by real-visitor data (Search Console > Core Web Vitals) rather than lab scores.

## Your steps in Shopify admin

These are store settings or payments, so I did not change them myself.

1. **Store name** (Settings > General): the store is still called "My Store", and page titles, social cards and the structured data read that name. Change it to **Lumiryaa**.
2. **Payments** (Settings > Payments):
   - Connect a payment provider for UPI, cards, netbanking and wallets.
   - Add **Cash on Delivery** as a manual payment method.
3. **Shipping** (Settings > Shipping and delivery). Set these rates for the India zone:
   - Standard ₹79 for orders under ₹999.
   - Standard free from ₹999.
   - Express ₹149.

   The bag shows these same numbers from Theme settings > Store details, so keep the two in step.
4. **Taxes** (Settings > Taxes and duties): turn on "Include tax in prices" so prices are GST-inclusive, and add the GSTIN.
5. **Privacy policy:** Shopify manages this one automatically, so I left it alone. The footer links to the Lumiryaa page at /pages/privacy-policy.
   - To use the Lumiryaa text at checkout too, turn off automatic management in Settings > Policies.
   - Then run `node setup/create_content.mjs policies`.
6. **Cookie banner** (Settings > Customer privacy): if Shopify's own cookie banner is on, turn it off. The theme has its own banner, and visitors would otherwise see two.
7. **Theme settings > Store details:** once you have them, fill in:
   - Courier name and tracking URL (use `{awb}` where the tracking number goes).
   - GSTIN and registered address.
   - Social links. Each social icon appears only once its link is set.
8. **Search engines, after launch:**
   - Verify the site in Google Search Console and Bing Webmaster Tools. Bing also feeds ChatGPT search and Copilot.
   - Paste each verification code into Theme settings > Search and AI answers.
   - Submit `/sitemap.xml` to both.
9. **Reviews:** install a reviews app (for example Judge.me) and place its block in the product page's app slot. Ask real buyers for reviews. No reviews or ratings were written for the site.
10. **Tracking:** connect the Google & YouTube app and the Facebook & Instagram app. They respect the cookie choices visitors make in the theme's banner.
11. **Checkout:** turn on abandoned-checkout emails (Settings > Notifications). For cash on delivery, ask for a phone number at checkout (Settings > Checkout).
12. **Launch:** the Lumiryaa theme was published on 9 Dec 2026 and the store has no password, so the site is open now. Until payments are connected, customers can fill the bag but cannot complete checkout. To pause while you finish these steps, turn on the store password (Online Store > Preferences); visitors then see the waitlist page.

## Open questions for the client

- **Grandfather:** he appears in the legacy section, Our story and Founders, as in the approved prototype. Please confirm his name and wording, or say what to change.
- **Founders' note and photos:** the page still shows the marked drafts.
- **Courier and tracking:** Track order currently sends customers to their account and care email.
- **Payment gateway:** which provider to use.
- **GSTIN and registered address:** for the contact page, policies and invoices.
- **Delivery and returns wording:** the Help page shows draft text, which can be hidden with the section's "show drafts" setting.
- **Social handles:** Instagram, Facebook, YouTube and LinkedIn.
- **Ritual stock:** The Ritual is its own product, so its stock is separate from the four single products. If one stock count should cover both, add Shopify's Bundles app.
- **WhatsApp waitlist:** Shopify's forms need an email address. A WhatsApp number entered on the waitlist opens a prepared WhatsApp message to the care number instead. Collecting numbers directly needs an SMS tool such as Klaviyo.

## Re-running the setup

Run these from `setup/`. They use the Shopify CLI session, and no tokens are stored.

- `python build_pages.py`: rebuilds Our story, Founders, `pages.json` and `articles.json` from `website_source/`.
- `python build_home.py`: rebuilds the homepage film section and script.
- `node create_products.mjs`: products and product metafields.
- `node create_content.mjs [defs|pages|policies|journal|ritual|menus]`: pages, policies, the Journal, the ritual template and menus.
- `node upload_all_media.mjs`: uploads the film frame bundles and the world videos to Files. Files already there are skipped.
- `node build_theme_assets.mjs frames`: rewrites the frame indexes (`snippets/lum-seq.liquid`, `assets/lum-spin.json`) and the 3D view posters (`assets/p_*.poster.webp`) from the frame files in `website_source/seq/`. The indexes are read from the files themselves: the first frame of every bundle carries a Content Credentials (C2PA) block, which the prototype's index left out and which broke every frame after it.
- `node build_inline_css.mjs`: rebuilds the inlined styles after a `.css` change.
- `shopify theme push --path theme --theme 192910295318 --store bbvjit-ng.myshopify.com`: from the project root, uploads the theme.
