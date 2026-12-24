// Before a product is on sale the storefront does not know it, so the two unpublished themes would send every product link to an
// empty shop. This writes theme/snippets/lum-url.liquid: the product's own page once it is on sale, else (only on a theme that is
// not the published one) Shopify's preview of that page. The published theme never prints a preview link.
//   node setup/preview_links.mjs
import { writeFileSync } from 'node:fs';
import { gql } from './lib.mjs';
const r = gql('{ products(first: 30) { nodes { handle status onlineStorePreviewUrl metafield(namespace: "lumiryaa", key: "key") { value } } } }', {}, { mutate: false });
const rows = (r.products || r.data.products).nodes.filter((p) => p.metafield && p.onlineStorePreviewUrl);
const key = (u) => new URL(u).searchParams.get('preview_key');
let s = `{%- doc -%}
  Where a product link goes. On sale: the product's page. Not yet on sale, on an unpublished theme: Shopify's preview of the page, so
  the whole site can be walked through before launch. Not yet on sale, on the published theme: the shop. Written by setup/preview_links.mjs.
  @param {string} k - The product key: cleanser, serum, spf, night or ritual
  @example
  {% render 'lum-url', k: 'night' %}
{%- enddoc -%}
{%- liquid
  assign to = routes.all_products_collection_url
  assign found = false
  for p in collections.all.products
    if p.metafields.lumiryaa.key.value == k
      assign to = p.url
      assign found = true
      break
    endif
  endfor
  if found == false and theme.role != 'main'
    assign pk = ''
    case k
${rows.map((p) => `      when '${p.metafield.value}'\n        assign pk = '${key(p.onlineStorePreviewUrl)}'`).join('\n')}
    endcase
    if pk != ''
      assign to = '/products_preview?preview_key=' | append: pk | append: '&preview_theme_id=' | append: theme.id
      case template.suffix
        when 'brand', 'night', 'full'
          assign to = to | append: '&view=' | append: template.suffix
      endcase
    endif
  endif
  echo to
-%}
`;
writeFileSync('theme/snippets/lum-url.liquid', s);
console.log(rows.map((p) => p.metafield.value + ' ' + p.status + ' ' + (key(p.onlineStorePreviewUrl) ? 'ok' : 'NO KEY')).join('\n'));
