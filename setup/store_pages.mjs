// The store's own pages: ritual guide, promise, reviews, waitlist. Their words live in the theme sections (page-*.liquid), so each
// Shopify page is only a title, an address, a template and what search engines read. No product is named here: these pages are open
// before the first reveal.
//   node setup/store_pages.mjs            creates the pages that are missing, HIDDEN, and brings the search text up to date
// A page that already exists keeps its visibility: this script never publishes and never hides.
// The theme adds the shop's name after each title, so it is left out here.
// To open one: Shopify admin > Online Store > Pages > Visibility. Open "waitlist" first, the others link to it.
import { readFileSync } from 'node:fs';
import { gql, check } from './lib.mjs';

const Q = n => readFileSync(new URL(`./gql/${n}.graphql`, import.meta.url), 'utf8');

const PAGES = [
  {
    handle: 'about-us', template: 'about', title: 'About us',
    seo: 'About Lumiryaa: who we are and how a formula is decided',
    desc: 'Lumiryaa is an Indian skincare brand from Kota, Rajasthan. What it is, what is inside, how each formula is decided, and what we never claim.'
  },
  {
    handle: 'ritual-guide', title: 'The ritual guide',
    seo: 'How to layer your skincare, morning and night',
    desc: 'A plain guide to the four-step ritual: what goes on first, how much to use in the morning and at night, and how to begin the night step gently.'
  },
  {
    handle: 'promise', title: 'Our promise',
    seo: 'How to read a skincare label, and what we never claim',
    desc: 'What every Lumiryaa pack prints: both doses on the front, the full ingredients list, batch and dates. And the claims we leave out until they are tested.'
  },
  {
    handle: 'reviews', title: 'Reviews',
    seo: 'Customer reviews, published as written',
    desc: 'Reviews from people who have used Lumiryaa, good or bad, as they wrote them. How we check them, and how to write yours.'
  },
  {
    handle: 'waitlist', title: 'The waitlist',
    seo: 'Join the Lumiryaa waitlist for first access at launch',
    desc: 'Leave your email for first access and priority shipping when the four-step Lumiryaa skincare ritual goes on sale. We write only about the launch.'
  }
];

for (const p of PAGES) {
  if (p.seo.length > 70 || p.desc.length > 160) throw new Error(`${p.handle}: search text too long (${p.seo.length}, ${p.desc.length})`);
  const page = {
    title: p.title, templateSuffix: p.template || p.handle,
    metafields: [
      { namespace: 'global', key: 'title_tag', type: 'single_line_text_field', value: p.seo },
      { namespace: 'global', key: 'description_tag', type: 'single_line_text_field', value: p.desc }
    ]
  };
  const found = gql(Q('page_find'), { q: `handle:${p.handle}` }, { mutate: false }).pages.nodes.find(n => n.handle === p.handle);
  if (found) {
    check(gql(Q('page_update'), { id: found.id, page }).pageUpdate, 'pageUpdate ' + p.handle);
    console.log('updated', p.handle);
  } else {
    const r = check(gql(Q('page_create'), { page: { ...page, body: '', handle: p.handle, isPublished: false } }).pageCreate, 'pageCreate ' + p.handle);
    console.log('created, hidden', p.handle, r.page.id);
  }
}

const now = gql('query storePages { pages(first: 50) { nodes { handle isPublished templateSuffix } } }', {}, { mutate: false }).pages.nodes;
for (const p of PAGES) { const n = now.find(x => x.handle === p.handle); console.log(p.handle, '| template', n?.templateSuffix, '| visible', n?.isPublished); }
