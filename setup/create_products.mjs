// Creates the lumiryaa.* product metafield definitions and the five products (four steps + The Ritual),
// with copy, prices, images and metafields taken from the approved prototype (website_source/assets/data.js).
// Safe to re-run: existing definitions are skipped, existing products are updated rather than duplicated.
import { readFileSync, statSync } from 'node:fs';
import vm from 'node:vm';
import { gql, check, onlineStorePublication } from './lib.mjs';

const Q = n => readFileSync(new URL(`./gql/${n}.graphql`, import.meta.url), 'utf8');
const IMG = new URL('../website_source/img/', import.meta.url);
const ONLINE_STORE = onlineStorePublication();

// ---- prototype data ----
const ctx = {}; ctx.window = ctx; vm.createContext(ctx);
vm.runInContext(readFileSync(new URL('../website_source/assets/data.js', import.meta.url), 'utf8'), ctx);
const L = ctx.LUM;

const HANDLE = { cleanser: 'velvet-melt-cleanser', serum: 'velvet-radiance-serum', spf: 'radiance-veil-spf-50', night: 'repair-reset-night-cream', ritual: 'the-ritual' };
const TYPE = { cleanser: 'Cleanser', serum: 'Serum', spf: 'Sunscreen', night: 'Night cream', ritual: 'Skincare set' };

// ---- metafield definitions (namespace lumiryaa, owner PRODUCT) ----
const T = { s: 'single_line_text_field', m: 'multi_line_text_field', i: 'number_integer', c: 'color', l: 'list.single_line_text_field', j: 'json' };
const DEFS = [
  ['key', 'Lumiryaa product key', T.s, 'cleanser, serum, spf, night or ritual. The theme uses it to tie the product to its film world.'],
  ['step', 'Ritual step', T.i, 'Position in the four-step ritual (1 to 4).', true],
  ['verb', 'Step verb', T.s, 'Cleanse, Treat, Protect or Repair.'],
  ['short_name', 'Short name', T.s, 'Name used on cards and in the bag, for example Velvet Radiance.'],
  ['size', 'Pack size', T.s, 'For example 30 ml.'],
  ['actives', 'Key actives line', T.s, 'Both actives with doses, as printed on the front.'],
  ['with_line', 'Supporting actives line', T.s, 'For example: With Tranexamic Acid, Alpha-Arbutin and Niacinamide.'],
  ['benefits', 'Benefits', T.l, 'Short benefit chips under the description.'],
  ['kind', 'Product kind', T.s, 'For example Brightening face serum.'],
  ['tagline', 'Tagline', T.m, 'One or two sentences under the title.'],
  ['ayurveda_active', 'Ayurveda active', T.s, 'Dose and name, for example 4% Kumkumadi.', true],
  ['clinical_active', 'Clinical active', T.s, 'Dose and name, for example 1% Cica Exosomes.', true],
  ['ayurveda_note', 'Ayurveda active note', T.s, 'What the Ayurvedic ingredient does.'],
  ['clinical_note', 'Clinical active note', T.s, 'What the clinical active does.'],
  ['world_colour', 'World colour', T.c, 'Background of the product world on the homepage and product page.', true],
  ['world_ink', 'World text colour', T.c, 'Text colour inside the product world.'],
  ['world_accent', 'World accent colour', T.c, 'Accent colour inside the product world.'],
  ['world_video', 'World film', T.s, 'File name of the looping film in Files, without _m or .mp4 (for example w_serum).'],
  ['texture_image', 'Texture image', T.s, 'Theme image of the texture swatch, without .webp (for example tx_serum).'],
  ['spin_key', '3D spin bundle', T.s, 'Frame bundle name in Files, without .b.lfr (for example p_serum).'],
  ['cutout', 'Cut-out image', T.s, 'Theme image of the pack on its own, without .webp.'],
  ['formulated', 'Formulated for', T.m, 'The "Formulated for" paragraph.'],
  ['how_to_use', 'How to use', T.m, 'Directions, as printed on the pack.', true],
  ['does', 'What it does', T.j, 'List of [ingredient, what it does] pairs.', true],
  ['badges', 'Badges', T.l, 'Claims printed on the pack, for example Dermatologically tested.'],
  ['badge_note', 'Badge footnote', T.s, 'Footnote under the badges, if the pack has one.'],
  ['ingredients', 'Full ingredients (INCI)', T.m, 'Full ingredient list, as printed on the pack.', true],
  ['precautions', 'Precautions', T.m, 'Precautions, as printed on the pack.', true],
  ['storage', 'Storage', T.m, 'Storage directions.'],
  ['concern', 'Concerns', T.l, 'Skin concerns this product is for. Used by the shop filters and comparison table.'],
  ['faq', 'Questions', T.j, 'List of [question, answer] pairs shown on the product page and in Help.']
];

function ensureDefinitions() {
  const have = new Set(gql(Q('metafield_defs_query'), { ownerType: 'PRODUCT', namespace: 'lumiryaa' }, { mutate: false })
    .metafieldDefinitions.nodes.map(d => d.key));
  for (const [key, name, type, description, pin] of DEFS) {
    if (have.has(key)) continue;
    const def = { name, namespace: 'lumiryaa', key, type, description, ownerType: 'PRODUCT', pin: !!pin, access: { storefront: 'PUBLIC_READ' } };
    if (key === 'step') def.validations = [{ name: 'min', value: '1' }, { name: 'max', value: '4' }];
    check(gql(Q('metafield_def_create'), { definition: def }).metafieldDefinitionCreate, 'definition ' + key);
    console.log('definition', key);
  }
}

// ---- product content ----
function metafieldsFor(id) {
  const mf = (key, type, value) => ({ namespace: 'lumiryaa', key, type, value: typeof value === 'string' ? value : JSON.stringify(value) });
  if (id === 'ritual') return [mf('key', T.s, 'ritual'), mf('short_name', T.s, L.RITUAL.short), mf('size', T.s, L.RITUAL.size), mf('kind', T.s, 'All four steps, one Ayurvedic and one clinical active in each')];
  const p = L.PRODUCTS[id], w = p.world;
  const out = [
    mf('key', T.s, id), mf('step', T.i, String(p.step)), mf('verb', T.s, p.verb), mf('short_name', T.s, p.short), mf('size', T.s, p.size),
    mf('actives', T.s, p.actives), mf('with_line', T.s, p.withs), mf('benefits', T.l, p.benefits), mf('kind', T.s, p.kind), mf('tagline', T.m, p.line),
    mf('ayurveda_active', T.s, p.pair.a.join(' ')), mf('clinical_active', T.s, p.pair.b.join(' ')), mf('ayurveda_note', T.s, p.pair.aNote), mf('clinical_note', T.s, p.pair.bNote),
    mf('world_colour', T.c, w.bg), mf('world_ink', T.c, w.ink), mf('world_accent', T.c, w.accent), mf('world_video', T.s, w.video), mf('texture_image', T.s, w.tx),
    mf('spin_key', T.s, p.spin), mf('cutout', T.s, p.cut), mf('formulated', T.m, p.formulated), mf('how_to_use', T.m, p.directions), mf('does', T.j, p.does),
    mf('badges', T.l, p.badges), mf('ingredients', T.m, p.inci), mf('precautions', T.m, p.precaution), mf('storage', T.m, p.storage), mf('concern', T.l, p.concern), mf('faq', T.j, p.faq)
  ];
  if (p.badgeNote) out.push(mf('badge_note', T.s, p.badgeNote));
  return out;
}

function productInput(id) {
  const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
  if (id === 'ritual') {
    const desc = 'All four Lumiryaa steps, each pairing one Ayurvedic ingredient with one clinical active. Used in order, each step prepares skin for the next.';
    return {
      title: L.RITUAL.name, handle: HANDLE.ritual, vendor: 'Lumiryaa', productType: TYPE.ritual, status: 'ACTIVE',
      tags: ['ritual', 'set', 'cleanse', 'treat', 'protect', 'repair'],
      descriptionHtml: `<p>${esc(desc)}</p><ul>${L.ORDER.map(k => { const q = L.PRODUCTS[k]; return `<li>${esc(q.name)}, ${esc(q.size)}. ${esc(q.actives)}.</li>`; }).join('')}</ul>`,
      seo: { title: 'The Ritual: all four Lumiryaa steps', description: `Cleanse, treat, protect, repair. All four Lumiryaa steps for ₹${L.RITUAL.price.toLocaleString('en-IN')} instead of ₹${L.RITUAL.full.toLocaleString('en-IN')}. Every dose printed on the pack.` }
    };
  }
  const p = L.PRODUCTS[id];
  let sd = `${p.kind} with ${p.actives}. ${p.line}`;
  if (sd.length > 160) sd = `${p.kind} with ${p.actives}. ${p.benefits.join(', ')}.`;
  return {
    title: p.name, handle: HANDLE[id], vendor: 'Lumiryaa', productType: TYPE[id], status: 'ACTIVE',
    tags: [`step-${p.step}`, p.verb.toLowerCase(), ...p.concern.map(c => c.toLowerCase())],
    descriptionHtml: `<p>${esc(p.line)}</p><p>${esc(p.formulated)}</p>`,
    seo: { title: `${p.name}, ${p.actives}`.slice(0, 70), description: sd.slice(0, 320) }
  };
}

function mediaList(id) {
  if (id === 'ritual') return [['ritual_set.webp', 'The Ritual: all four Lumiryaa products'], ['ritual_wide.webp', 'The Ritual: the four products side by side']]
    .concat(L.ORDER.map(k => [`ps_${k}_front.webp`, `${L.PRODUCTS[k].name}, front of pack`]));
  const n = L.PRODUCTS[id].name;
  return [[`ps_${id}_front.webp`, `${n}, front of pack`], [`ps_${id}_q.webp`, `${n}, at an angle`], [`ps_${id}_back.webp`, `${n}, back of pack with full ingredients`], [`ps_${id}_high.webp`, `${n}, from above`]];
}

async function stageImage(file) {
  const path = new URL(file, IMG), size = statSync(path).size;
  const st = check(gql(Q('staged_upload'), { input: [{ filename: file, mimeType: 'image/webp', resource: 'IMAGE', httpMethod: 'POST', fileSize: String(size) }] }).stagedUploadsCreate, 'stagedUploadsCreate');
  const t = st.stagedTargets[0], form = new FormData();
  t.parameters.forEach(p => form.append(p.name, p.value));
  form.append('file', new Blob([readFileSync(path)], { type: 'image/webp' }), file);
  const res = await fetch(t.url, { method: 'POST', body: form });
  if (!res.ok) throw new Error('upload ' + file + ' HTTP ' + res.status);
  return t.resourceUrl;
}

async function ensureProduct(id) {
  const handle = HANDLE[id];
  let prod = gql(Q('product_by_handle'), { identifier: { handle } }, { mutate: false }).productByIdentifier;
  if (!prod) {
    const media = [];
    for (const [file, alt] of mediaList(id)) media.push({ originalSource: await stageImage(file), alt, mediaContentType: 'IMAGE' });
    const r = check(gql(Q('product_create'), { product: productInput(id), media }).productCreate, 'productCreate ' + id);
    prod = { id: r.product.id, variants: r.product.variants };
    console.log('created', handle, prod.id);
  } else console.log('exists', handle, prod.id);

  // price, compare-at and GST: one variant per product, stock not tracked until the warehouse is set up
  const price = id === 'ritual' ? L.RITUAL.price : L.PRODUCTS[id].price;
  const variant = { id: prod.variants.nodes[0].id, price: price.toFixed(2), compareAtPrice: id === 'ritual' ? L.RITUAL.full.toFixed(2) : null, taxable: true, inventoryItem: { tracked: false, requiresShipping: true } };
  check(gql(Q('variants_update'), { productId: prod.id, variants: [variant] }).productVariantsBulkUpdate, 'variants ' + id);

  const mfs = metafieldsFor(id).map(m => ({ ...m, ownerId: prod.id }));
  for (let i = 0; i < mfs.length; i += 25) check(gql(Q('metafields_set'), { metafields: mfs.slice(i, i + 25) }).metafieldsSet, 'metafields ' + id);

  check(gql(Q('publish'), { id: prod.id, input: [{ publicationId: ONLINE_STORE }] }).publishablePublish, 'publish ' + id);
  console.log('ready', handle, '₹' + price);
  return prod.id;
}

ensureDefinitions();
for (const id of [...L.ORDER, 'ritual']) await ensureProduct(id);
console.log('DONE');
