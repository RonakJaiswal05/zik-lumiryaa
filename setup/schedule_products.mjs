// Takes the products off the Online Store now and schedules each to appear at its social reveal (India time).
//   node setup/schedule_products.mjs           schedule (safe to run again: it re-schedules)
//   node setup/schedule_products.mjs --show    show what is scheduled
// To move a date (say the full launch to 17 January), change REVEAL below, run again, and change
// Theme settings > Launch in the pre-launch theme to match.
import { gql } from './lib.mjs';

const ONLINE_STORE = 'gid://shopify/Publication/332299174166';
const NIGHT = '2027-01-08T12:00:00+05:30', FULL = '2027-01-15T12:00:00+05:30';
const REVEAL = {
  'repair-reset-night-cream': NIGHT,
  'velvet-melt-cleanser': FULL,
  'velvet-radiance-serum': FULL,
  'radiance-veil-spf-50': FULL,
  'the-ritual': FULL,
};
const iso = s => new Date(s).toISOString();

function show(){
  const q = Object.keys(REVEAL).map(h => 'handle:' + h).join(' OR ');
  const r = gql(`query productSchedule($q: String!) { products(first: 10, query: $q) { nodes { id handle publishedAt resourcePublicationsV2(first: 5, onlyPublished: false) { nodes { isPublished publishDate publication { id name } } } } } }`, { q }, { mutate: false });
  for (const p of r.products.nodes) {
    const rp = p.resourcePublicationsV2.nodes.find(n => n.publication.id === ONLINE_STORE);
    console.log(p.handle.padEnd(26), rp ? `Online Store: ${rp.isPublished ? 'visible' : 'hidden'}, appears ${rp.publishDate}` : 'Online Store: not listed');
  }
  return r.products.nodes;
}

if (process.argv.includes('--show')) { show(); process.exit(0); }

const nodes = show();
for (const p of nodes) {
  const at = REVEAL[p.handle]; if (!at) continue;
  const input = [{ publicationId: ONLINE_STORE }];
  const u = gql(`mutation publishableUnpublish($id: ID!, $input: [PublicationInput!]!) { publishableUnpublish(id: $id, input: $input) { userErrors { field message } } }`, { id: p.id, input });
  if (u.publishableUnpublish.userErrors.length) { console.error(p.handle, JSON.stringify(u.publishableUnpublish.userErrors)); process.exit(1); }
  const s = gql(`mutation publishablePublish($id: ID!, $input: [PublicationInput!]!) { publishablePublish(id: $id, input: $input) { userErrors { field message } } }`, { id: p.id, input: [{ publicationId: ONLINE_STORE, publishDate: iso(at) }] });
  if (s.publishablePublish.userErrors.length) { console.error(p.handle, JSON.stringify(s.publishablePublish.userErrors)); process.exit(1); }
  console.log('scheduled', p.handle, 'for', at);
}
console.log('---- now');
show();
