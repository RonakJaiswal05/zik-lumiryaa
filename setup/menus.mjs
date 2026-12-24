// The two header menus, as asked on 23 December: Ingredients comes off. Every other link stays as it is.
//   node setup/menus.mjs         shows what would change
//   node setup/menus.mjs --write saves the old menus to setup/backups/menus-2026-12-23 and changes them
import { writeFileSync } from 'node:fs';
import { gql, check } from './lib.mjs';
const write = process.argv.includes('--write');
const all = gql('query { menus(first: 20) { nodes { id handle title items { id title type url resourceId tags } } } }', {}, { mutate: false }).menus.nodes;
for (const h of ['main-menu', 'mobile-menu']) {
  const m = all.find(x => x.handle === h);
  const keep = m.items.filter(i => i.url !== '/pages/ingredients');
  console.log(h, m.items.map(i => i.title).join(', '), '=>', keep.map(i => i.title).join(', '));
  if (!write || keep.length === m.items.length) continue;
  writeFileSync(`setup/backups/menus-2026-12-23/${h}.json`, JSON.stringify(m, null, 1));
  const items = keep.map(({ id, title, type, url, resourceId, tags }) => ({ id, title, type, ...(resourceId ? { resourceId } : { url }), tags }));
  check(gql('mutation u($id: ID!, $title: String!, $handle: String!, $items: [MenuItemUpdateInput!]!) { menuUpdate(id: $id, title: $title, handle: $handle, items: $items) { menu { items { title url } } userErrors { field message } } }', { id: m.id, title: m.title, handle: m.handle, items }).menuUpdate, 'menuUpdate ' + h);
  console.log('  changed');
}
