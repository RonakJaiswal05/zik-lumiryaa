// Checks the Journal articles in setup/journal before they go to the store. Run: node setup/journal/check.mjs
//   fails on: banned words, a product named or linked before its reveal, SEO titles over 60 or descriptions over 150
//   characters, broken or too-early internal links, missing covers, thin or overlong text, and a badly formed FAQ.
//   node setup/journal/check.mjs --existing   reads the 7 older articles too (setup/articles.json) and lists what
//   breaks the same wording rules. Report only: those articles are not changed from here.
//   node setup/journal/check.mjs --links      also asks every outside source for its status (needs the internet).
import { readFileSync, existsSync } from 'node:fs';
const read = p => readFileSync(new URL(p, import.meta.url), 'utf8');
const LIST = JSON.parse(read('./articles.json')), OLD = JSON.parse(read('../articles.json')), PAGES = JSON.parse(read('../pages.json'));

// ---------- the launch ----------
export const NIGHT = Date.parse('2027-01-08T12:00:00+05:30'), FULL = Date.parse('2027-01-15T12:00:00+05:30');
const NAMES = [   // [what must not appear, from when it may]
  [/repair\s*(&|and)\s*reset/i, NIGHT], [/0\.3%\s*retinol/i, NIGHT], [/\bretinol\b/i, NIGHT], [/₹\s?1,?[45]99/, NIGHT],
  [/velvet\s*(melt|radiance)/i, FULL], [/radiance\s*veil/i, FULL], [/\bThe Ritual\b/, FULL], [/₹\s?(499|599|799|999|1,?299|3,?649)/, FULL],
  [/\b\d+(\.\d+)?%\s*(cica exosomes\s*\+|kumkumadi|neem|amla)/i, FULL], [/\b5%\s*niacinamide/i, FULL], [/SPF\s*50/i, FULL]
];
const PRODUCTS = { 'repair-reset-night-cream': NIGHT, 'velvet-melt-cleanser': FULL, 'velvet-radiance-serum': FULL, 'radiance-veil-spf-50': FULL, 'the-ritual': FULL };
// covers that show a pack, and when it may be seen. A cover that is not listed here has to be added by hand.
const COVERS = {
  'shelf.webp': 0, 'closeup_3.webp': 0, 'bg_ledger.webp': 0, 'skin_1.webp': 0, 'bg_derm_desk.webp': 0, 'bg_formulation.webp': 0, 'lab2_poster.webp': 0, 'closeup_2.webp': 0,
  'w_night2.webp': NIGHT, 'ps_cleanser_high.webp': FULL, 'ps_serum_high.webp': FULL, 'tx_serum.webp': FULL, 'ps_spf_high.webp': FULL, 'ritual_set.webp': FULL
};

// ---------- wording ----------
const BANNED = [
  /anti[\s-]?age?ing/i, /\bwhiten(s|ing|ed)?\b/i, /\blighten(s|ing|ed)?\b/i, /\bfair(er|ness)\b/i, /\bglass skin\b/i,
  /\bcure[sd]?\b/i, /\bheal(s|ed|ing)?\s+(your\s+)?(skin|acne|scars|marks)\b/i, /\brepair(s|ing|ed)?\s+(your\s+|the\s+)?(skin|barrier|damage)\b/i,
  /\btreat(s|ing|ed)?\s+(your\s+)?(skin|acne|melasma|pigmentation|breakouts|dark spots|scars)\b/i, /\brenews? (your )?skin\b/i,
  /clinically[\s-](proven|tested)/i, /clinical[\s-]grade/i, /medical[\s-]grade/i, /derm(atologist|atologically)?[\s-](approved|recommended|tested)/i,
  /all skin types/i, /every skin type/i, /\bvegan\b/i, /\w+[\s-]free\b(?!\s+(radicals|delivery))/i, /\bfree from\b/i, /cruelty/i, /non[\s-]?toxic/i, /toxin/i, /\bdetox/i,
  /\bnatural(ly)?\b/i, /non[\s-]?comedogenic/i, /hypoallergenic/i, /water[\s-]?(proof|resistant)/i, /sun\s?block/i, /100%/, /white cast/i,
  /\bremed(y|ies)\b/i, /\bmiracle/i, /overnight (transformation|results|miracle|glow|radiance)/i, /\bby morning\b/i, /wake up to/i,
  /\bbest\b/i, /\bNo\.?\s?1\b/i, /number one/i, /results in \d+/i, /in just \d+ (days|weeks|nights)/i, /dermawhite/i,
  /revolutionary/i, /breakthrough/i, /permanent/i, /prescription[\s-]strength/i, /\bprevents?\b/i, /ancient/i, /no more dark spots/i, /safe for everyone/i,
  /holy grail/i, /\bhurry\b/i, /last chance/i, /obsessed/i, /limited time/i, /\bdiscount/i, /% off\b/i, /ayurvedic (medicine|product)/i, /India['’]s first/i, /de-?tan/i,
  /removes? (pigmentation|marks|spots|dark)/i, /clears? (your )?(acne|skin|pores|spots)/i, /broad[\s-]spectrum/i, /game[\s-]?chang/i, /\bunlock/i, /\belevate/i,
  /!/, /…|\.\.\./, /—/, /\bdraft\b/i, /lorem|TODO|TK\b/
];
const text = h => h.replace(/<[^>]+>/g, ' ').replace(/&amp;/g, '&').replace(/&nbsp;/g, ' ').replace(/\s+/g, ' ').trim();
const words = t => t.split(/\s+/).filter(Boolean).length;
const around = (t, m) => t.slice(Math.max(0, m.index - 40), m.index + m[0].length + 40).trim();
function wording(t) { const out = []; for (const re of BANNED) { const m = t.match(re); if (m) out.push(`"${m[0]}" in "${around(t, m)}"`); } return out; }

// ---------- links ----------
const articleDate = Object.fromEntries(LIST.map(a => [a.handle, Date.parse(a.publish_at)]));
OLD.forEach(a => { articleDate[a.handle] = FULL; });   // all seven name products, so they count as open from 15 January
const pages = new Set(PAGES.map(p => p.handle).concat('founders', 'track-order', 'contact'));
const day = t => new Date(t + 19800000).toISOString().slice(0, 10);   // the day in India. Articles that go up on the same day may link to each other
function linkProblem(href, when) {
  if (/^https:\/\//.test(href)) return '';
  let m;
  if (href === '/collections/all' || href === '/blogs/journal') return '';
  if ((m = href.match(/^\/products\/([a-z0-9-]+)$/))) return !(m[1] in PRODUCTS) ? 'no such product' : PRODUCTS[m[1]] > when ? 'product not revealed yet' : '';
  if ((m = href.match(/^\/pages\/([a-z0-9-]+)$/))) return pages.has(m[1]) ? '' : 'no such page';
  if ((m = href.match(/^\/blogs\/journal\/([a-z0-9-]+)$/))) return !(m[1] in articleDate) ? 'no such article' : articleDate[m[1]] > when && day(articleDate[m[1]]) !== day(when) ? 'article is published later than this one' : '';
  return 'not an address on this site';
}

let bad = 0; const outside = new Map();
const seen = { handle: new Set(), title: new Set(), seo_title: new Set(), description: new Set(), image: new Set() };
for (const a of LIST) {
  const errs = [], when = Date.parse(a.publish_at), body = read(`./articles/${a.handle}.html`), t = text(body);
  const all = [a.title, a.seo_title, a.description, a.excerpt, a.alt, t].join(' \n ');
  for (const k in seen) { if (seen[k].has(a[k])) errs.push(`${k} is used twice`); seen[k].add(a[k]); }
  if (a.seo_title.length > 60) errs.push(`SEO title is ${a.seo_title.length} characters`);
  if (a.description.length > 150) errs.push(`description is ${a.description.length} characters`);
  if (!['Ritual', 'Ingredients', 'How to', 'Our way'].includes(a.tag)) errs.push(`unknown tag ${a.tag}`);
  if ({ brand: 0, night: NIGHT, full: FULL }[a.group] > when) errs.push('dated before its group opens');
  if (a.group === 'brand' && a.product || a.product && PRODUCTS[a.product] > when) errs.push('attached product is not revealed yet');
  errs.push(...wording(all));
  for (const [re, from] of NAMES) if (when < from) { const m = all.match(re); if (m) errs.push(`too early for "${m[0]}": "${around(all, m)}"`); }
  // cover: the ones made for the Journal (setup/journal/covers) show no pack and may be seen from the start
  const made = existsSync(new URL(`./covers/${a.image}`, import.meta.url));
  if (made) { if (a.image !== a.handle + '.webp') errs.push(`cover ${a.image} belongs to another article`); }
  else if (!(a.image in COVERS)) errs.push(`cover ${a.image} is not in the checked list`); else if (COVERS[a.image] > when) errs.push(`cover ${a.image} shows a pack before its reveal`);
  if (!made && !existsSync(new URL(`../../theme/assets/${a.image}`, import.meta.url)) && !existsSync(new URL(`../../website_source/img/${a.image}`, import.meta.url))) errs.push(`cover ${a.image} is missing`);
  if (!a.alt || a.alt.length > 140) errs.push('alt text missing or too long');
  // shape
  const n = words(t); if (n < 900 || n > 1400) errs.push(`${n} words`);
  const open = words(text((body.match(/^<p>([\s\S]*?)<\/p>/) || ['', ''])[1])); if (open < 40 || open > 60) errs.push(`opening answer is ${open} words`);
  if (!/<div class="box"><b>Key points<\/b><ul>/.test(body)) errs.push('no key points');
  if (/<h1/i.test(body)) errs.push('h1 in the body');
  const [main, faq = ''] = body.split('<div class="faq">');
  const h2 = [...main.matchAll(/<h2>([\s\S]*?)<\/h2>/g)].map(m => text(m[1])); if (h2.length < 5) errs.push(`only ${h2.length} sections`);
  h2.filter(h => !h.endsWith('?')).forEach(h => errs.push(`heading is not a question: ${h}`));
  const qa = [...faq.matchAll(/<h3>([\s\S]*?)<\/h3><p>([\s\S]*?)<\/p>/g)]; if (qa.length < 4 || qa.length > 5) errs.push(`${qa.length} FAQs`);
  for (const [, q, ans] of qa) { const w = words(text(ans)); if (w < 40 || w > 60) errs.push(`FAQ "${text(q)}" is ${w} words`); if (!text(q).endsWith('?')) errs.push(`FAQ is not a question: ${text(q)}`); }
  const stack = []; for (const [, close, tag] of body.matchAll(/<(\/?)([a-z0-9]+)\b[^>]*>/g)) { if (!close) stack.push(tag); else if (stack.pop() !== tag) { errs.push(`unbalanced <${tag}>`); break; } } if (stack.length) errs.push(`unclosed <${stack.join(', ')}>`);
  // retinol always travels with its cautions
  if (/retinol/i.test(t)) for (const re of [/night only|night use only|at night/i, /two or three nights/i, /sunscreen (the|in the|every) (next )?morning/i, /pregnan/i, /breastfeeding/i]) if (!re.test(t)) errs.push(`retinol without its caution ${re}`);
  // links
  const hrefs = [...body.matchAll(/href="([^"]+)"/g)].map(m => m[1]);
  for (const h of hrefs) { const p = linkProblem(h, when); if (p) errs.push(`${h}: ${p}`); if (/^https/.test(h)) outside.set(h, (outside.get(h) || []).concat(a.handle)); }
  const src = new Set(hrefs.filter(h => /^https/.test(h))).size; if (src < 2 || src > 4) errs.push(`${src} outside sources`);
  if (hrefs.filter(h => h.startsWith('/')).length < 2) errs.push('fewer than two internal links');
  console.log(`${errs.length ? 'FAIL' : 'ok  '} ${a.publish_at.slice(0, 10)} ${a.group.padEnd(5)} ${a.handle}  ${n} words, ${qa.length} FAQs, ${src} sources`);
  errs.forEach(e => console.log('       ' + e)); bad += errs.length;
}
// the questions written for the older articles, waiting in faq_existing.json
if (existsSync(new URL('./faq_existing.json', import.meta.url))) {
  const F = JSON.parse(read('./faq_existing.json')), errs = [], old = new Set(OLD.map(a => a.handle));
  for (const [h, faq] of Object.entries(F)) {
    if (!old.has(h)) errs.push(`${h}: no such article`); if (faq.length < 4 || faq.length > 5) errs.push(`${h}: ${faq.length} questions`);
    for (const [q, ans] of faq) { const w = words(ans); if (w < 40 || w > 60) errs.push(`${h}: "${q}" is ${w} words`); if (!q.endsWith('?')) errs.push(`${h}: not a question: ${q}`); wording(q + ' \n ' + ans).forEach(x => errs.push(`${h}: ${x}`)); }
  }
  console.log(`${errs.length ? 'FAIL' : 'ok  '} questions for the ${Object.keys(F).length} older articles`); errs.forEach(e => console.log('       ' + e)); bad += errs.length;
}
if (process.argv.includes('--links')) {
  console.log('\nOutside sources');
  for (const [u, by] of outside) {
    let s; try { const r = await fetch(u, { redirect: 'follow', signal: AbortSignal.timeout(20000), headers: { 'user-agent': 'Mozilla/5.0' } }); s = r.status; } catch (e) { s = e.name; }
    console.log(`  ${s}  ${u}  (${by.join(', ')})`); if (s === 404 || s === 410) bad++;
  }
}
if (process.argv.includes('--existing')) {
  console.log('\nOlder articles, wording only (report, not counted)');
  for (const a of OLD) { const w = wording([a.title, a.desc || '', a.dek, text(a.body)].join(' \n ')); console.log(`  ${a.handle}: ${w.length ? '' : 'ok'}`); w.forEach(x => console.log('     ' + x)); }
}
console.log(bad ? `\n${bad} problem(s)` : `\nAll ${LIST.length} articles pass`);
process.exit(bad ? 1 : 0);
