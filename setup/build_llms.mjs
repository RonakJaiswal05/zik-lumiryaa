// Writes theme/templates/llms.txt.liquid and theme/templates/llms-full.txt.liquid: the brand's facts for AI answer
// engines, in plain Markdown (llmstxt.org). Shopify renders these templates with only `request` available, so the facts
// are written in here from the same sources as the store: website_source/assets/data.js (products, prices, doses,
// directions, INCI), setup/articles.json and setup/pages.json. Re-run after changing any of those, then push the theme.
// /agents.md is left as Shopify's managed default, which carries the checkout endpoints shopping agents use.
import { readFileSync, writeFileSync } from 'node:fs';
import vm from 'node:vm';

const R = p => new URL(p, import.meta.url);
const ctx = {}; ctx.window = ctx; vm.createContext(ctx);
vm.runInContext(readFileSync(R('../website_source/assets/data.js'), 'utf8'), ctx);
const { PRODUCTS: P, ORDER, RITUAL, CONFIG: C } = ctx.LUM;
const ARTS = JSON.parse(readFileSync(R('./articles.json'), 'utf8'));
const PAGES = Object.fromEntries(JSON.parse(readFileSync(R('./pages.json'), 'utf8')).map(p => [p.handle, p]));

const HANDLE = { cleanser: 'velvet-melt-cleanser', serum: 'velvet-radiance-serum', spf: 'radiance-veil-spf-50', night: 'repair-reset-night-cream', ritual: 'the-ritual' };
const U = path => '{{ request.origin }}' + path;
const inr = n => '₹' + Number(n).toLocaleString('en-IN');
const text = h => h.replace(/<li>/g, '\n- ').replace(/<\/(p|h2|h3|ol|ul|div)>/g, '\n\n').replace(/<h2>/g, '## ').replace(/<h3>/g, '### ')
  .replace(/<br\s*\/?>/g, '\n').replace(/<[^>]+>/g, '').replace(/&amp;/g, '&').replace(/&nbsp;/g, ' ').replace(/&#39;|&rsquo;/g, "'")
  .replace(/&quot;|&ldquo;|&rdquo;/g, '"').replace(/&mdash;/g, ', ').replace(/[ \t]+\n/g, '\n').replace(/\n{3,}/g, '\n\n').trim();
const WHEN = { cleanser: 'morning and night', serum: 'morning and night', spf: 'every morning, as the last step', night: 'at night, every alternate night to start' };

const facts = [
  `- Brand: Lumiryaa, made in India and sold across India. Company: ${C.company}, ${C.address}.`,
  `- The range: four products that make one ritual (cleanse, treat, protect, repair), plus The Ritual set of all four.`,
  `- Formula approach: every product pairs one Ayurvedic ingredient with one clinical active, and both doses are printed on the front of the pack.`,
  `- Prices are in Indian rupees and include GST.`,
  `- Delivery across India: free from ${inr(C.freeShipFrom)}; ${inr(C.standardShip)} standard below that; express ${inr(C.expressShip)}.`,
  `- Returns: unopened products within ${C.returnsDays} days of delivery, with a free pickup. Damaged or wrong items are replaced or refunded.`,
  `- Customer care: ${C.care.email}, ${C.care.phone}, Monday to Saturday, 10 am to 6 pm IST.`
];

function productLine(k) {
  const p = P[k];
  return `- [${p.name}](${U('/products/' + HANDLE[k])}): step ${p.step}, ${p.verb.toLowerCase()}. ${p.actives}. ${p.size}, ${inr(p.price)}. ${p.kind}. For ${p.concern.join(', ').toLowerCase()}.`;
}

// ---------- llms.txt ----------
const short = [
  '# Lumiryaa', '',
  '> Lumiryaa is an Indian skincare brand. Four products make one ritual: a cleanser, a serum, a moisturiser with SPF 50 PA+++ and a retinol night cream. Each pairs one Ayurvedic ingredient with one clinical active, with both doses printed on the front of the pack.', '',
  ...facts, '',
  '## Products', '',
  ...ORDER.map(productLine),
  `- [The Ritual](${U('/products/' + HANDLE.ritual)}): all four steps together for ${inr(RITUAL.price)} instead of ${inr(RITUAL.full)}.`,
  `- [Shop all](${U('/collections/all')}): the range, with a side-by-side comparison of actives, doses and concerns.`, '',
  '## How to use the ritual', '',
  ...ORDER.map(k => `- Step ${P[k].step}, ${P[k].short}: ${WHEN[k]}.`), '',
  '## Journal', '',
  ...ARTS.map(a => `- [${a.title}](${U('/blogs/journal/' + a.handle)}): ${a.dek}`), '',
  '## About', '',
  `- [Our story](${U('/pages/our-story')}): ${PAGES['our-story'].desc}`,
  `- [Founders](${U('/pages/founders')}): ${PAGES.founders.desc}`,
  `- [Ingredients](${U('/pages/ingredients')}): ${PAGES.ingredients.desc}`, '',
  '## Help and policies', '',
  `- [Help and FAQ](${U('/pages/help')}): orders, delivery, returns, payments and how to use each step.`,
  `- [Shipping policy](${U('/pages/shipping-policy')}): ${PAGES['shipping-policy'].desc}`,
  `- [Refund policy](${U('/pages/refund-policy')}): ${PAGES['refund-policy'].desc}`,
  `- [Contact](${U('/pages/contact')}): ${C.care.email}, ${C.care.phone}.`, '',
  '## Optional', '',
  `- [Full product facts](${U('/llms-full.txt')}): directions, full ingredient lists, precautions and questions for every product, and the Journal in full.`,
  `- [Shopping agents](${U('/agents.md')}): how agents can browse and buy from this store.`, ''
].join('\n');

// ---------- llms-full.txt ----------
const full = ['# Lumiryaa: full product facts', '',
  '> Everything printed on the Lumiryaa packs, in one place: what each product is for, the actives and their doses, directions, full ingredient lists (INCI), precautions and storage, and answers to common questions. Prices are in Indian rupees and include GST.', '',
  '## Brand facts', '', ...facts, ''];
for (const k of ORDER) {
  const p = P[k];
  full.push(`## ${p.name}`, '',
    `- URL: ${U('/products/' + HANDLE[k])}`,
    `- Ritual step: ${p.step} of 4, ${p.verb.toLowerCase()}. Use ${WHEN[k]}.`,
    `- Type: ${p.kind}. Size: ${p.size}. Price: ${inr(p.price)} (GST included).`,
    `- Key actives (on the front of the pack): ${p.actives}. ${p.withs}.`,
    `- Concerns: ${p.concern.join(', ')}.`,
    `- Claims on the pack: ${p.badges.join(', ')}.${p.badgeNote ? ' ' + p.badgeNote : ''}`, '',
    p.line, '',
    '### Formulated for', '', p.formulated, '',
    '### What each ingredient does', '', ...p.does.map(([i, d]) => `- ${i}: ${d}`), '',
    '### Directions', '', p.directions, '',
    '### Precautions', '', p.precaution, '',
    '### Storage', '', p.storage, '',
    '### Full ingredients (INCI)', '', p.inci, '',
    '### Questions', '', ...p.faq.flatMap(([q, a]) => [`**${q}**`, a, '']));
}
full.push('## The Ritual', '', `- URL: ${U('/products/' + HANDLE.ritual)}`,
  `- All four steps (${ORDER.map(k => P[k].short).join(', ')}) for ${inr(RITUAL.price)} instead of ${inr(RITUAL.full)}, a saving of ${inr(RITUAL.full - RITUAL.price)}.`, '',
  '## Journal', '');
for (const a of ARTS) full.push(`### ${a.title}`, '', `${U('/blogs/journal/' + a.handle)} (${a.tag}, ${a.date})`, '', a.dek, '', text(a.body).replace(/^## /gm, '#### '), '');

const header = n => `{%- comment -%}\n  ${n}: generated by setup/build_llms.mjs from the product data. Rebuild rather than editing by hand.\n  Only the request object is available in this template.\n{%- endcomment -%}\n`;
for (const [file, body] of [['llms.txt.liquid', short], ['llms-full.txt.liquid', full.join('\n')]]) {
  if (/\{%|\{\{(?! request\.origin \}\})/.test(body.replace(/\{\{ request\.origin \}\}/g, ''))) throw new Error('Liquid-like text in ' + file);
  writeFileSync(R('../theme/templates/' + file), header('/' + file.replace('.liquid', '')) + body, 'utf8');
  console.log(file, body.length, 'chars');
}
