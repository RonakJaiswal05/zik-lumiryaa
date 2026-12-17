// Creates the store content the theme reads, from the approved prototype (setup/pages.json and setup/articles.json,
// both written by build_pages.py):
//   page and article metafield definitions, the Shopify pages (with their templates), the four Shopify policies,
//   the Journal blog and its articles (hero images uploaded to Files), the ritual product template, and the menus.
// Safe to re-run: existing items are found by handle and updated, never duplicated.
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { gql, check, onlineStorePublication, STORE } from './lib.mjs';

const Q = n => readFileSync(new URL(`./gql/${n}.graphql`, import.meta.url), 'utf8');
const J = n => JSON.parse(readFileSync(new URL(n, import.meta.url), 'utf8'));
const IMG = new URL('../website_source/img/', import.meta.url);
// uploaded image URLs, cached per store (a store's CDN URLs are no use on another store)
const CACHE = new URL(`./journal_images.${STORE.split('.')[0]}.json`, import.meta.url);
const only = process.argv.slice(2);           // optional: defs pages policies journal ritual menus shop
const run = k => !only.length || only.includes(k);
const log = (...a) => console.log(...a);
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const sleep = ms => new Promise(r => setTimeout(r, ms));

const HANDLE = { cleanser: 'velvet-melt-cleanser', serum: 'velvet-radiance-serum', spf: 'radiance-veil-spf-50', night: 'repair-reset-night-cream', ritual: 'the-ritual' };
const productId = (() => { const c = {}; return h => c[h] || (c[h] = gql(Q('product_by_handle'), { identifier: { handle: h } }, { mutate: false }).productByIdentifier.id); })();

// ---------- metafield definitions ----------
const DEFS = [
  ['PAGE', 'lede', 'Lede', 'single_line_text_field', 'The line under the page title on policy and help pages.'],
  ['ARTICLE', 'read_time', 'Read time', 'number_integer', 'Minutes to read, shown on Journal cards and articles.'],
  ['ARTICLE', 'product', 'Product', 'product_reference', 'The product this article is about. Shown as "In this article" at the end.']
];
function ensureDefinitions() {
  for (const owner of ['PAGE', 'ARTICLE']) {
    const have = new Set(gql(Q('metafield_defs_query'), { ownerType: owner, namespace: 'lumiryaa' }, { mutate: false }).metafieldDefinitions.nodes.map(d => d.key));
    for (const [o, key, name, type, description] of DEFS) {
      if (o !== owner || have.has(key)) continue;
      check(gql(Q('metafield_def_create'), { definition: { name, namespace: 'lumiryaa', key, type, ownerType: owner, description, access: { storefront: 'PUBLIC_READ' } } }).metafieldDefinitionCreate, 'def ' + key);
      log('definition', owner, key);
    }
  }
}

// ---------- pages ----------
const HELP_DESC = 'Orders, delivery, returns and how to use each step. If you cannot find an answer, write to us.';
function upsertPages() {
  const ids = {};
  for (const p of J('./pages.json')) {
    const desc = p.desc || (p.handle === 'help' ? HELP_DESC : p.lede);
    const metafields = [{ namespace: 'global', key: 'description_tag', type: 'single_line_text_field', value: desc }];
    if (p.lede) metafields.push({ namespace: 'lumiryaa', key: 'lede', type: 'single_line_text_field', value: p.lede });
    const page = { title: p.title, body: p.body || '', templateSuffix: p.template, isPublished: true, metafields };
    const found = gql(Q('page_find'), { q: `handle:${p.handle}` }, { mutate: false }).pages.nodes.find(n => n.handle === p.handle);
    if (found) {
      ids[p.handle] = check(gql(Q('page_update'), { id: found.id, page }).pageUpdate, 'pageUpdate ' + p.handle).page.id;
      log('page updated', p.handle, '->', p.template);
    } else {
      ids[p.handle] = check(gql(Q('page_create'), { page: { ...page, handle: p.handle } }).pageCreate, 'pageCreate ' + p.handle).page.id;
      log('page created', p.handle, '->', p.template);
    }
  }
  return ids;
}

// ---------- policies ----------
const POLICY = { 'privacy-policy': 'PRIVACY_POLICY', terms: 'TERMS_OF_SERVICE', 'refund-policy': 'REFUND_POLICY', 'shipping-policy': 'SHIPPING_POLICY' };
function updatePolicies() {
  for (const p of J('./pages.json')) {
    if (!POLICY[p.handle]) continue;
    const r = gql(Q('policy_update'), { shopPolicy: { type: POLICY[p.handle], body: p.body } }).shopPolicyUpdate;
    // Shopify keeps an automatically managed policy until the merchant turns that off in Settings > Policies
    if (r.userErrors.length && /Automatic management/i.test(r.userErrors[0].message)) { log('policy', POLICY[p.handle], 'SKIPPED (managed automatically by Shopify)'); continue; }
    check(r, 'policy ' + p.handle);
    log('policy', POLICY[p.handle]);
  }
}

// ---------- journal ----------
const ALT = {
  'lab1_poster.webp': 'A neem sprig rendered in glass above a wooden counter, with a brass mortar, saffron and lab glassware against a red wall',
  'ps_serum_back.webp': 'The back of the Velvet Radiance Serum bottle, showing directions, precautions and the printed price',
  'w_serum.webp': 'Velvet Radiance Serum on a wooden counter, wrapped in a ribbon of golden Kumkumadi oil',
  'tx_cleanser.webp': 'A ribbon of pink Velvet Melt Cleanser gel with bubbles and green leaves on a dark background',
  'w_night.webp': 'An open jar of Repair & Reset Night Cream with a swirl of cream and saffron threads rising from it',
  'w_spf.webp': 'Radiance Veil SPF 50 tube on a wooden counter, wrapped in a sheer golden veil',
  'ritual_wide.webp': 'The four Lumiryaa steps side by side: Velvet Melt Cleanser, Velvet Radiance Serum, Radiance Veil SPF 50 and Repair & Reset Night Cream'
};
const MONTH = { January: 1, February: 2, March: 3, April: 4, May: 5, June: 6, July: 7, August: 8, September: 9, October: 10, November: 11, December: 12 };
function publishDate(d) {
  const [day, mon, year] = d.split(' ');
  const iso = `${year}-${String(MONTH[mon]).padStart(2, '0')}-${String(day).padStart(2, '0')}T09:00:00+05:30`;
  // an article dated today but later than now would be scheduled rather than published
  return new Date(iso) > new Date() ? new Date(Date.now() - 60000).toISOString() : iso;
}

async function uploadImage(name) {
  const cache = existsSync(CACHE) ? JSON.parse(readFileSync(CACHE, 'utf8')) : {};
  if (cache[name]) return cache[name];
  const bytes = readFileSync(new URL(name, IMG));
  const st = check(gql(Q('staged_upload'), { input: [{ filename: 'journal-' + name, mimeType: 'image/webp', resource: 'IMAGE', httpMethod: 'POST', fileSize: String(bytes.length) }] }).stagedUploadsCreate, 'stage ' + name);
  const t = st.stagedTargets[0], form = new FormData();
  t.parameters.forEach(p => form.append(p.name, p.value));
  form.append('file', new Blob([bytes], { type: 'image/webp' }), 'journal-' + name);
  const res = await fetch(t.url, { method: 'POST', body: form });
  if (!res.ok) throw new Error('upload ' + name + ' HTTP ' + res.status);
  const f = check(gql(Q('image_file_create'), { files: [{ originalSource: t.resourceUrl, contentType: 'IMAGE', alt: ALT[name], filename: 'journal-' + name }] }).fileCreate, 'fileCreate ' + name).files[0];
  for (let i = 0; i < 30; i++) {
    const n = gql(Q('file_node'), { id: f.id }, { mutate: false }).node;
    if (n && n.fileStatus === 'FAILED') throw new Error('file processing failed: ' + name);
    if (n && n.image && n.image.url) { cache[name] = n.image.url; writeFileSync(CACHE, JSON.stringify(cache, null, 1)); return n.image.url; }
    await sleep(2000);
  }
  throw new Error('image not ready: ' + name);
}

async function journal() {
  let blog = gql(Q('blog_find'), { q: 'handle:journal' }, { mutate: false }).blogs.nodes.find(b => b.handle === 'journal');
  if (!blog) {
    const b = check(gql(Q('blog_create'), { blog: { title: 'Journal', handle: 'journal', commentPolicy: 'CLOSED' } }).blogCreate, 'blogCreate').blog;
    blog = { ...b, articles: { nodes: [] } };
    log('blog created', b.handle);
  }
  const existing = Object.fromEntries(blog.articles.nodes.map(a => [a.handle, a.id]));
  for (const a of J('./articles.json')) {
    const url = await uploadImage(a.image);
    const metafields = [
      { namespace: 'lumiryaa', key: 'read_time', type: 'number_integer', value: String(a.read) },
      { namespace: 'global', key: 'description_tag', type: 'single_line_text_field', value: a.desc || a.dek }
    ];
    if (a.product) metafields.push({ namespace: 'lumiryaa', key: 'product', type: 'product_reference', value: productId(HANDLE[a.product]) });
    const article = {
      title: a.title, body: a.body, summary: `<p>${esc(a.dek)}</p>`, tags: [a.tag], author: { name: 'Lumiryaa team' },
      isPublished: true, publishDate: publishDate(a.date), image: { url, altText: ALT[a.image] }, metafields
    };
    if (existing[a.handle]) {
      check(gql(Q('article_update'), { id: existing[a.handle], article }).articleUpdate, 'articleUpdate ' + a.handle);
      log('article updated', a.handle);
    } else {
      check(gql(Q('article_create'), { article: { ...article, blogId: blog.id, handle: a.handle } }).articleCreate, 'articleCreate ' + a.handle);
      log('article created', a.handle);
    }
  }
}

// ---------- ritual template ----------
function ritualTemplate() {
  check(gql(Q('product_update'), { product: { id: productId('the-ritual'), templateSuffix: 'ritual' } }).productUpdate, 'productUpdate ritual');
  log('the-ritual -> product.ritual');
}

// ---------- menus ----------
function menus(pageIds) {
  const pid = h => pageIds[h] || gql(Q('page_find'), { q: `handle:${h}` }, { mutate: false }).pages.nodes.find(n => n.handle === h).id;
  const blogId = gql(Q('blog_find'), { q: 'handle:journal' }, { mutate: false }).blogs.nodes.find(b => b.handle === 'journal').id;
  const main = [
    { title: 'Shop', type: 'CATALOG' },
    { title: 'The Ritual', type: 'PRODUCT', resourceId: productId('the-ritual') },
    { title: 'Ingredients', type: 'PAGE', resourceId: pid('ingredients') },
    { title: 'Our story', type: 'PAGE', resourceId: pid('our-story') },
    { title: 'Journal', type: 'BLOG', resourceId: blogId }
  ];
  const mobile = [...main.slice(0, 4), { title: 'Founders', type: 'PAGE', resourceId: pid('founders') }, main[4]];
  const have = gql(Q('menus_query'), {}, { mutate: false }).menus.nodes;
  for (const [handle, title, items] of [['main-menu', 'Main menu', main], ['mobile-menu', 'Mobile menu', mobile]]) {
    const m = have.find(x => x.handle === handle);
    if (m) check(gql(Q('menu_update'), { id: m.id, title, handle, items }).menuUpdate, 'menuUpdate ' + handle);
    else check(gql(Q('menu_create'), { title, handle, items }).menuCreate, 'menuCreate ' + handle);
    log('menu', handle, m ? 'updated' : 'created', items.map(i => i.title).join(' / '));
  }
}

// ---------- the shop: a real collection at /collections/all, so it has its own title and description ----------
function shopCollection() {
  const have = gql(Q('collection_by_handle'), { identifier: { handle: 'all' } }, { mutate: false }).collectionByIdentifier;
  if (have) { log('collection all exists', have.id); return; }
  const c = check(gql(Q('collection_create'), { collection: {
    title: 'Shop the ritual', handle: 'all', sortOrder: 'MANUAL',
    descriptionHtml: '<p>Four steps, each pairing one Ayurvedic ingredient with one clinical active, with both doses printed on the front of the pack.</p>',
    seo: { title: 'Shop Lumiryaa: cleanser, serum, SPF 50 and night cream', description: 'Four skincare steps, each pairing an Ayurvedic ingredient with a clinical active, doses on the front. Prices include GST. Free delivery from ₹999 across India.' }
  } }).collectionCreate, 'collectionCreate').collection;
  const ids = ['velvet-melt-cleanser', 'velvet-radiance-serum', 'radiance-veil-spf-50', 'repair-reset-night-cream', 'the-ritual'].map(productId);
  check(gql(Q('collection_add_products'), { id: c.id, productIds: ids }).collectionAddProducts, 'collectionAddProducts');
  check(gql(Q('publish'), { id: c.id, input: [{ publicationId: onlineStorePublication() }] }).publishablePublish, 'publish collection');
  log('collection created and published', c.handle, c.id);
}

if (run('defs')) ensureDefinitions();
const pageIds = run('pages') ? upsertPages() : {};
if (run('policies')) updatePolicies();
if (run('journal')) await journal();
if (run('ritual')) ritualTemplate();
if (run('menus')) menus(pageIds);
if (run('shop')) shopCollection();
log('done');
