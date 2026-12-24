// Puts the articles of setup/journal into the store's Journal as HIDDEN articles (isPublished false). Safe to run again:
// an article is found by its handle and updated, never duplicated.
//   node setup/journal/push_articles.mjs                  all of them
//   node setup/journal/push_articles.mjs <handle> ...     only these
//   node setup/journal/push_articles.mjs --old-faq        adds the questions in faq_existing.json to the 7 older articles
//                                                         (their lumiryaa.faq metafield only; text and dates stay as they are)
//   node setup/journal/push_articles.mjs --covers         shows what would change: the picture and its description of the
//                                                         hidden articles, nothing else. Add --send to do it.
//   node setup/journal/push_articles.mjs --old-covers     the same for the 7 older articles, which are PUBLIC: with --send
//                                                         their new pictures are on the live site at once.
// It never publishes and never sets a date. An article that is already public is left alone. The planned date and time are
// kept in articles.json (publish_at); on the day, open the article in Shopify and set it to visible.
// Runs check.mjs first and stops if anything fails.
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { gql, check, STORE } from '../lib.mjs';

const at = p => new URL(p, import.meta.url);
const Q = n => readFileSync(at(`../gql/${n}.graphql`), 'utf8');
const J = n => JSON.parse(readFileSync(at(n), 'utf8'));
const CACHE = at(`../journal_images.${STORE.split('.')[0]}.json`);
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const args = process.argv.slice(2);
// the covers made for the Journal (setup/journal/covers) come first, then pictures the theme already has
const source = name => [`./covers/${name}`, `../../theme/assets/${name}`, `../../website_source/img/${name}`].map(at).find(u => existsSync(u));

execFileSync(process.execPath, [fileURLToPath(at('./check.mjs'))], { stdio: ['ignore', 'ignore', 'inherit'] });

// ---------- metafield definitions the theme reads ----------
const DEFS = [
  ['reveal', 'Reveal', 'single_line_text_field', 'When the article may be seen during the launch: brand (from 1 January), night (from 8 January) or full (from 15 January). Empty means full.', [{ name: 'choices', value: '["brand","night","full"]' }]],
  ['faq', 'Questions and answers', 'json', 'A list of [question, answer] shown at the end of the article. Leave empty when the article has its own questions.', []]
];
const have = new Set(gql(Q('metafield_defs_query'), { ownerType: 'ARTICLE', namespace: 'lumiryaa' }, { mutate: false }).metafieldDefinitions.nodes.map(d => d.key));
for (const [key, name, type, description, validations] of DEFS) {
  if (have.has(key)) continue;
  check(gql(Q('metafield_def_create'), { definition: { name, namespace: 'lumiryaa', key, type, ownerType: 'ARTICLE', description, validations, access: { storefront: 'PUBLIC_READ' } } }).metafieldDefinitionCreate, 'definition ' + key);
  console.log('definition', key);
}

const blog = gql(`query { blogs(first: 1, query: "handle:journal") { nodes { id articles(first: 100) { nodes { id handle isPublished } } } } }`, {}, { mutate: false }).blogs.nodes[0];
const live = Object.fromEntries(blog.articles.nodes.map(a => [a.handle, a]));

if (args[0] === '--old-faq') {
  for (const [handle, faq] of Object.entries(J('./faq_existing.json'))) {
    if (!live[handle]) { console.log('missing', handle); continue; }
    check(gql(Q('article_update'), { id: live[handle].id, article: { metafields: [{ namespace: 'lumiryaa', key: 'faq', type: 'json', value: JSON.stringify(faq) }] } }).articleUpdate, 'faq ' + handle);
    console.log('questions added', handle);
  }
  process.exit(0);
}

// ---------- only the pictures ----------
if (args[0] === '--covers' || args[0] === '--old-covers') {
  const old = args[0] === '--old-covers', send = args.includes('--send'), only = args.slice(1).filter(a => !a.startsWith('--'));
  const LOOK = `query { blogs(first: 1, query: "handle:journal") { nodes { articles(first: 100) { nodes { id handle title body summary tags isPublished publishedAt image { url altText } metafields(first: 30) { nodes { namespace key value } } } } } } }`;
  const look = () => Object.fromEntries(gql(LOOK, {}, { mutate: false }).blogs.nodes[0].articles.nodes.map(a => [a.handle, a]));
  const before = look(), list = (old ? J('./covers_existing.json') : J('./articles.json')).filter(a => !only.length || only.includes(a.handle));
  const sent = [];
  for (const a of list) {
    const was = before[a.handle], src = source(a.image);
    if (!was) { console.log('not in the store:', a.handle); continue; }
    if (was.isPublished !== old) { console.log(old ? 'left alone, not public:' : 'left alone, already public:', a.handle); continue; }
    if (!src || !src.href.includes('/journal/covers/')) { console.log('left alone, no cover made for it:', a.handle); continue; }
    if (!send) { console.log(`would send ${a.handle}\n   ${JSON.stringify({ id: was.id, article: { image: { url: 'the uploaded covers/' + a.image, altText: a.alt } } })}\n   now: ${was.image ? was.image.url.split('/').pop() : 'no picture'}`); continue; }
    const url = await uploadImage(a.image, a.alt);
    check(gql(Q('article_update'), { id: was.id, article: { image: { url, altText: a.alt } } }).articleUpdate, 'cover ' + a.handle);
    sent.push(a.handle); console.log('cover set', a.handle);
  }
  if (!send) { console.log('\nNothing was sent. Add --send to do it.'); process.exit(0); }
  // nothing but the picture may have moved, in any article of the Journal
  const after = look(), rest = a => JSON.stringify([a.title, a.body, a.summary, a.tags, a.isPublished, a.publishedAt, a.metafields.nodes.map(m => [m.namespace, m.key, m.value]).sort()]);
  let wrong = 0;
  for (const h of new Set([...Object.keys(before), ...Object.keys(after)])) {
    const x = before[h], y = after[h];
    if (!x || !y || rest(x) !== rest(y)) { wrong++; console.log('CHANGED BESIDES THE PICTURE:', h); }
    else if (!sent.includes(h) && JSON.stringify(x.image) !== JSON.stringify(y.image)) { wrong++; console.log('PICTURE CHANGED BUT WAS NOT SENT:', h); }
  }
  const all = Object.values(after);
  console.log(`${sent.length} pictures set. In the store: ${all.filter(a => a.isPublished).length} public, ${all.filter(a => !a.isPublished).length} hidden, ${all.filter(a => !a.isPublished && a.publishedAt).length} hidden with a date. ${wrong ? wrong + ' PROBLEM(S)' : 'Nothing else changed.'}`);
  process.exit(wrong ? 1 : 0);
}

const productId = (() => { const c = {}; return h => c[h] || (c[h] = gql(Q('product_by_handle'), { identifier: { handle: h } }, { mutate: false }).productByIdentifier.id); })();

async function uploadImage(name, alt) {
  const cache = existsSync(CACHE) ? JSON.parse(readFileSync(CACHE, 'utf8')) : {};
  const src = source(name), bytes = readFileSync(src);
  // a cover that was made again is a new picture: its fingerprint is part of the key
  const cover = src.href.includes('/journal/covers/'), key = cover ? `covers/${name}@${createHash('md5').update(bytes).digest('hex').slice(0, 8)}` : name;
  if (cache[key]) return cache[key];
  if (cover) name = 'cover-' + name;
  const st = check(gql(Q('staged_upload'), { input: [{ filename: 'journal-' + name, mimeType: 'image/webp', resource: 'IMAGE', httpMethod: 'POST', fileSize: String(bytes.length) }] }).stagedUploadsCreate, 'stage ' + name);
  const t = st.stagedTargets[0], form = new FormData();
  t.parameters.forEach(p => form.append(p.name, p.value));
  form.append('file', new Blob([bytes], { type: 'image/webp' }), 'journal-' + name);
  const res = await fetch(t.url, { method: 'POST', body: form });
  if (!res.ok) throw new Error('upload ' + name + ' HTTP ' + res.status);
  const f = check(gql(Q('image_file_create'), { files: [{ originalSource: t.resourceUrl, contentType: 'IMAGE', alt, filename: 'journal-' + name }] }).fileCreate, 'fileCreate ' + name).files[0];
  for (let i = 0; i < 30; i++) {
    const n = gql(Q('file_node'), { id: f.id }, { mutate: false }).node;
    if (n && n.fileStatus === 'FAILED') throw new Error('file processing failed: ' + name);
    if (n && n.image && n.image.url) { cache[key] = n.image.url; writeFileSync(CACHE, JSON.stringify(cache, null, 1)); return n.image.url; }
    await sleep(2000);
  }
  throw new Error('image not ready: ' + name);
}

for (const a of J('./articles.json')) {
  if (args.length && !args.includes(a.handle)) continue;
  const was = live[a.handle];
  if (was && was.isPublished) { console.log('left alone, already public:', a.handle); continue; }
  const url = await uploadImage(a.image, a.alt);
  const m = (namespace, key, type, value) => ({ namespace, key, type, value });
  const metafields = [
    m('lumiryaa', 'read_time', 'number_integer', String(a.read)), m('lumiryaa', 'reveal', 'single_line_text_field', a.group),
    m('global', 'title_tag', 'single_line_text_field', a.seo_title), m('global', 'description_tag', 'single_line_text_field', a.description)
  ];
  if (a.product) metafields.push(m('lumiryaa', 'product', 'product_reference', productId(a.product)));
  const article = {
    title: a.title, body: readFileSync(at(`./articles/${a.handle}.html`), 'utf8').trim(), summary: `<p>${esc(a.excerpt)}</p>`, tags: [a.tag],
    author: { name: 'The Lumiryaa team' }, isPublished: false, image: { url, altText: a.alt }, metafields
  };
  if (was) check(gql(Q('article_update'), { id: was.id, article }).articleUpdate, 'articleUpdate ' + a.handle);
  else check(gql(Q('article_create'), { article: { ...article, blogId: blog.id, handle: a.handle } }).articleCreate, 'articleCreate ' + a.handle);
  console.log(was ? 'updated' : 'created', 'hidden', a.handle, 'planned', a.publish_at);
}

// what the store holds now
const after = gql(`query { blogs(first: 1, query: "handle:journal") { nodes { articles(first: 100) { nodes { handle isPublished publishedAt } } } } }`, {}, { mutate: false }).blogs.nodes[0].articles.nodes;
const mine = new Set(J('./articles.json').map(a => a.handle)), got = after.filter(a => mine.has(a.handle));
console.log(`${got.length} of ${mine.size} in the store, ${got.filter(a => a.isPublished).length} public, ${got.filter(a => a.publishedAt).length} with a date set`);
