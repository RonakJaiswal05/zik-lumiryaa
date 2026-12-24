// The prices the client gave on 24 December 2026 (the same as the MRP printed on the packs). Without --go it only shows the difference.
//   node setup/set_prices.mjs          (look)
//   node setup/set_prices.mjs --go     (do it)
import { gql, check } from './lib.mjs';
const PRICES = { 'velvet-melt-cleanser': 499, 'velvet-radiance-serum': 1299, 'radiance-veil-spf-50': 799, 'repair-reset-night-cream': 1599 };
const Q = `query($h:String!){ productByIdentifier(identifier:{handle:$h}){ id title variants(first:5){ nodes{ id price compareAtPrice } } } }`;
for (const [h, price] of Object.entries(PRICES)) {
  const p = gql(Q, { h }).productByIdentifier, v = p.variants.nodes;
  if (v.length !== 1) { console.log(`${p.title}: ${v.length} variants, left alone`); continue; }
  console.log(`${p.title}: ${v[0].price} -> ${price}${v[0].compareAtPrice ? ', crossed-out price ' + v[0].compareAtPrice : ''}`);
  if (process.argv[2] === '--go' && +v[0].price !== price) check(gql(`mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){ productVariantsBulkUpdate(productId:$p, variants:$v){ productVariants{ id price } userErrors{ field message } } }`, { p: p.id, v: [{ id: v[0].id, price: String(price) }] }).productVariantsBulkUpdate, 'productVariantsBulkUpdate');
}
const SET = gql(Q, { h: 'the-ritual' }).productByIdentifier, set = SET.variants.nodes[0];
// the set keeps its price until the client says otherwise; a crossed-out price is never shown (brand rule) and the old one was the sum of the old prices
if (process.argv[2] === '--go' && set.compareAtPrice) { check(gql(`mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){ productVariantsBulkUpdate(productId:$p, variants:$v){ productVariants{ id } userErrors{ field message } } }`, { p: SET.id, v: [{ id: set.id, compareAtPrice: null }] }).productVariantsBulkUpdate, 'productVariantsBulkUpdate'); console.log('Took off the crossed-out ' + set.compareAtPrice); set.compareAtPrice = null; }
console.log(`The Ritual: ${set.price}${set.compareAtPrice ? ', crossed-out price ' + set.compareAtPrice : ''}. One by one: ${Object.values(PRICES).reduce((a, b) => a + b, 0)}`);
