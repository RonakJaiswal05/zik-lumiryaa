// Puts the finished pictures on a product. Without --go it only shows the product's pictures now and what would change.
//   node setup/product_images/attach.mjs night          (look)
//   node setup/product_images/attach.mjs night --go     (do it: the new pictures first; the old ones come off this product but stay in Files)
import { readFileSync, statSync, existsSync } from 'node:fs';
import { gql, check } from '../lib.mjs';

const SETS = {
  night: { handle: "repair-reset-night-cream", files: [
    ['1', "Repair & Reset Night Cream, a 50 g frosted red jar with a satin red lid, on red stone"],
    ['2', "A woman in evening light, with the jar of Repair & Reset Night Cream on a stone ledge in front of her"],
    ['3', "The jar among saffron flowers, ginseng root and black reishi: 2% saffron, 2% ginseng, 2% black reishi"],
    ['4', "The cream with saffron threads: 0.3% retinol, 4% squalane, 1% ceramides"],
    ['5', "A woman pressing a pea-sized amount of the cream onto her cheek at night"],
    ['6', "The jar on an open palm, to show its size. Smoother-looking texture, more even-looking tone and barrier support overnight, with consistent use"],
    ['7', "The jar on a bedside table under a brass lamp"],
  ] },
  cleanser: { handle: "velvet-melt-cleanser", files: [
    ['1', "Velvet Melt Cleanser, a 50 g red tube standing on wet stone"],
    ['2', "A woman with cleanser on her cheek, the tube of Velvet Melt Cleanser standing on a stone ledge beside her"],
    ['3', "The tube among fresh neem leaves, flowers and fruit: 2% neem leaf"],
    ['4', "The clear gel turning to a milky lather: 5% niacinamide, 2% panthenol, 0.5% salicylic acid"],
    ['5', "Clear water falling into soft white foam in a pale stone basin: rinse with lukewarm water"],
    ['6', "The tube in a wet hand, to show its size. Cleans without stripping, clearer-looking pores and less shine, with consistent use"],
    ['7', "The tube beside a stone basin and a brass tap"],
  ] },
  serum: { handle: "velvet-radiance-serum", files: [
    ['1', "Velvet Radiance Serum, a 30 ml red bottle with a white dropper, in golden light"],
    ['2', "A woman letting a drop of the milky white serum fall onto her cheek"],
    ['3', "The bottle with centella leaves, a bowl of oil and licorice root: 1% cica exosomes, 4% kumkumadi oil, 2% licorice root"],
    ['4', "Drops of the white, translucent serum: 5% niacinamide, 2% alpha arbutin, 1% hyaluronic acid"],
    ['5', "Two drops of the serum on two fingertips, with the dropper above"],
    ['6', "The bottle on warm stone beside a resting hand with a drop of serum on it, to show its size. Visible radiance, helps fade the look of dark spots and calm, comfortable skin, with consistent use"],
    ['7', "The bottle on a dark wooden dressing table in front of a round brass mirror"],
  ] },
  spf: { handle: "radiance-veil-spf-50", file: "radiance-veil-moisturiser-spf", files: [
    ['1', "Radiance Veil Moisturiser + Sunscreen, a 50 g red tube in bright sun"],
    ['2', "A woman with a stroke of Radiance Veil on her cheek, the tube standing on a sunlit ledge beside her"],
    ['3', "The tube among hibiscus flowers and amla fruit: 0.5% hibiscus, 2% amla"],
    ['4', "A stroke of the light white cream: 5% niacinamide, 2.5% squalane, 2% hyaluronic acid"],
    ['5', "Two finger-lengths of the cream on a raised hand"],
    ['6', "The tube in a hand, to show its size. Lasting hydration, more even-looking tone, moisturiser and sunscreen in one, with consistent use"],
    ['7', "The tube on a sunlit terrace wall beside a potted hibiscus"],
  ] },
  // the set: its own picture, then the first picture of each step
  ritual: { handle: "the-ritual", files: [
    ['1', "The Ritual: all four Lumiryaa products side by side"],
    ['2', "Step 1, Velvet Melt Cleanser, on wet stone", 'velvet-melt-cleanser-1'],
    ['3', "Step 2, Velvet Radiance Serum, in golden light", 'velvet-radiance-serum-1'],
    ['4', "Step 3, Radiance Veil Moisturiser + Sunscreen, in bright sun", 'radiance-veil-moisturiser-spf-1'],
    ['5', "Step 4, Repair & Reset Night Cream, on red stone", 'repair-reset-night-cream-1'],
  ] },
};
const [key, go] = process.argv.slice(2), set = SETS[key];
if (!set) { console.log('Which product? ' + Object.keys(SETS).join(', ')); process.exit(1); }
const at = n => new URL(`./out/aplus/${set.files.find(f => f[0] === n)[2] || `${set.file || set.handle}-${n}`}.jpg`, import.meta.url);
for (const [n] of set.files) if (!existsSync(at(n))) { console.log('Missing picture ' + n); process.exit(1); }

const Q = `query($h:String!){ productByIdentifier(identifier:{handle:$h}){ id title media(first:50){ nodes{ id alt mediaContentType } } } }`;
const p = gql(Q, { h: set.handle }).productByIdentifier, old = p.media.nodes;
console.log(`${p.title}: ${old.length} pictures now`); old.forEach((m, i) => console.log(`  ${i + 1}. ${m.alt || '(no description)'}`));
console.log(`New set, ${set.files.length} pictures:`); set.files.forEach(([n, alt]) => console.log(`  ${n}. ${alt}`));
if (go !== '--go') { console.log('Nothing changed. Add --go to do it.'); process.exit(0); }

const STAGE = `mutation($input:[StagedUploadInput!]!){ stagedUploadsCreate(input:$input){ stagedTargets{ url resourceUrl parameters{ name value } } userErrors{ field message } } }`;
const media = [];
for (const [n, alt] of set.files) {
  const u = at(n), name = `${set.handle}-${n}.jpg`;
  const t = check(gql(STAGE, { input: [{ filename: name, mimeType: 'image/jpeg', resource: 'IMAGE', httpMethod: 'POST', fileSize: String(statSync(u).size) }] }).stagedUploadsCreate, 'stagedUploadsCreate').stagedTargets[0];
  const form = new FormData(); t.parameters.forEach(x => form.append(x.name, x.value));
  form.append('file', new Blob([readFileSync(u)], { type: 'image/jpeg' }), name);
  const r = await fetch(t.url, { method: 'POST', body: form }); if (!r.ok) throw new Error(`upload ${name} HTTP ${r.status}`);
  media.push({ originalSource: t.resourceUrl, alt, mediaContentType: 'IMAGE' });
}
const ADD = `mutation($p:ProductUpdateInput!,$m:[CreateMediaInput!]){ productUpdate(product:$p, media:$m){ product{ media(first:50){ nodes{ id alt status } } } userErrors{ field message } } }`;
let now = check(gql(ADD, { p: { id: p.id }, m: media }).productUpdate, 'productUpdate').product.media.nodes;
const was = new Set(old.map(m => m.id)), LIST = `query($id:ID!){ product(id:$id){ media(first:50){ nodes{ id alt status } } } }`;
for (let i = 0; i < 20 && now.some(m => !was.has(m.id) && m.status !== 'READY'); i++) { await new Promise(r => setTimeout(r, 2000)); now = gql(LIST, { id: p.id }).product.media.nodes; }
const fresh = now.filter(m => !was.has(m.id));
if (fresh.length !== set.files.length || fresh.some(m => m.status !== 'READY')) { console.log('The new pictures are not all ready, so the old ones stay. Look at the product in Shopify.'); process.exit(1); }
if (old.length) {
  const OFF = `mutation($f:[FileUpdateInput!]!){ fileUpdate(files:$f){ files{ id } userErrors{ field message } } }`;
  check(gql(OFF, { f: old.map(m => ({ id: m.id, referencesToRemove: [p.id] })) }).fileUpdate, 'fileUpdate');
}
console.log(`Done: ${fresh.length} new pictures on ${p.title}, ${old.length} old ones taken off (still in Files).`);
