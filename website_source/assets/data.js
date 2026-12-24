/* Lumiryaa store data. Product copy is transcribed from the real pack artwork (back and side panels).
   CONFIG values marked "confirm" are store settings the client still has to confirm. */
window.LUM = window.LUM || {};
LUM.CONFIG = {
  currency: '₹',
  freeShipFrom: 999,          // confirm: free standard delivery threshold
  standardShip: 79,           // confirm: standard delivery below the threshold
  expressShip: 149,           // confirm: express delivery
  codFee: 0,                  // confirm: cash-on-delivery fee
  returnsDays: 7,             // confirm: unopened returns window
  care: { email: 'care@lumiryaa.com', phone: '+91 79764 25348', tel: '+917976425348' },
  company: 'TASV Cosmeceuticals Pvt. Ltd.',
  address: '629-B, 1st Floor, Shastri Nagar, Dadabari, Kota, Rajasthan 324009'
};

LUM.PRODUCTS = {
  cleanser: {
    id: 'cleanser', step: 1, verb: 'Cleanse', name: 'Velvet Melt Cleanser', short: 'Velvet Melt', size: '50 g', price: 499,
    actives: '5% Niacinamide + 2% Neem', withs: 'With Probiotics, Ceramide complex and Salicylic Acid',
    benefits: ['Purifies', 'Balances', 'Protects'], kind: 'Gel-to-milk cleanser',
    line: 'A gel that turns into a light milk with water, and rinses clean without the tight feeling.',
    world: { bg: '#0E2419', ink: '#F4ECE1', accent: '#E9A9B4', video: 'w_cleanser', tx: 'tx_cleanser' },
    pair: { a: ['2%', 'Neem'], b: ['5%', 'Niacinamide'], aNote: 'Purifies, calms and supports acne-prone skin.', bNote: 'Controls oil and brightens skin.' },
    spin: 'p_cleanser', shots: ['front', 'q', 'back', 'high'], cut: 'pp_cleanser',
    formulated: 'A multi-active gel-to-milk cleanser with ten actives in one. Neem and Niacinamide purify and give an even looking skin; Salicylic Acid and Zinc PCA clarify pores and balance oil; Vitamin C defends against daily stress; Ceramides, Panthenol, Squalane and Probiotic Ferment replenish the barrier. Ten actives, multiple results.',
    directions: 'Gently massage a small amount onto damp skin. Add water to activate into a light milk, then rinse thoroughly with lukewarm water. Use morning and night.',
    does: [['Neem', 'purifies, calms and supports acne-prone skin'], ['Niacinamide', 'controls oil and brightens skin'], ['Salicylic Acid', 'gently exfoliates and clears pores'], ['Ceramide complex', 'helps replenish the skin barrier'], ['Probiotics', 'help maintain a balanced skin microbiome']],
    badges: ['Dermatologically tested', 'Suitable for all skin types'],
    inci: 'Aqua, Sodium Lauroyl Sarcosinate, Cocamidopropyl Betaine, Decyl Glucoside, Niacinamide, Glycerin, Panthenol, Azadirachta Indica Leaf Extract, Polyquaternium-7, Cocamidopropyl Hydroxysultaine, Squalane, Bifida Ferment Lysate, Sodium Ascorbyl Phosphate, Phenoxyethanol, Ethylhexylglycerin, Salicylic Acid, Zinc PCA, Ceramide NP (and) Ceramide AP (and) Ceramide EOP (and) Phytosphingosine (and) Cholesterol (and) Sodium Lauroyl Lactylate (and) Carbomer (and) Xanthan Gum (and) Water (and) Phenoxyethanol (and) Ethylhexylglycerin, Xanthan Gum, Fragrance, Citric Acid, Sodium Gluconate, Gluconolactone.',
    precaution: 'For external use only. Avoid direct contact with eyes. Discontinue use if irritation occurs. Keep out of reach of children. Patch test before first use recommended.',
    storage: 'Store below 30°C in a cool and dry place. Protect from light.',
    concern: ['Oily or acne-prone skin', 'Clogged pores', 'Uneven tone'],
    faq: [['Will it dry my skin out?', 'It starts as a gel and turns into a light milk with water. Ceramides, Panthenol and Squalane are in the formula to replenish the barrier while it cleans.'], ['Can I use it twice a day?', 'Yes. The pack directions are morning and night.'], ['Is it suitable for acne-prone skin?', 'Neem, Salicylic Acid and Zinc PCA are in the formula to purify, clear pores and balance oil. Patch test before first use.']]
  },
  serum: {
    id: 'serum', step: 2, verb: 'Treat', name: 'Velvet Radiance Serum', short: 'Velvet Radiance', size: '30 ml', price: 1299,
    actives: '1% Cica Exosomes + 4% Kumkumadi', withs: 'With Tranexamic Acid, Alpha-Arbutin and Niacinamide',
    benefits: ['Fades spots', 'Evens tone', 'Radiates'], kind: 'Brightening face serum',
    line: 'Three drops, tapped in. Spots fade, tone evens and skin looks lit from within.',
    world: { bg: '#170C05', ink: '#F7EBDA', accent: '#E8B25C', video: 'w_serum', tx: 'tx_serum' },
    pair: { a: ['4%', 'Kumkumadi'], b: ['1%', 'Cica Exosomes'], aNote: 'Nourishes for a radiant glow.', bNote: 'Visibly calms redness and supports skin recovery.' },
    spin: 'p_serum', shots: ['front', 'q', 'back', 'high'], cut: 'pp_serum',
    formulated: 'A multi-mechanism brightening serum. Tranexamic Acid, Alpha-Arbutin and Niacinamide give an even looking skin through three pathways; Kumkumadi Oil carries the Ayurvedic radiance story; NAC, Vitamin E and Cica Exosomes calm and defend; Hyaluronic Acid and Squalane hydrate. One serum, multiple functions, morning and night.',
    directions: 'Apply 2-3 drops to clean, slightly damp skin using a gentle tapping motion until absorbed. Follow with your moisturiser or sunscreen. Use morning and night.',
    does: [['Cica Exosomes', 'visibly calm redness, soothe and support skin recovery'], ['Kumkumadi', 'nourishes for a radiant glow'], ['Tranexamic Acid', 'fades dark spots and marks'], ['N-Acetylcysteine', 'defends against daily environmental stress'], ['Hyaluronic Acid', 'hydrates and plumps skin']],
    badges: ['Dermatologically tested', 'Suitable for all skin types'],
    inci: 'Aqua, Niacinamide, Kumkumadi Oil (Sesamum indicum (Sesame) Seed Oil, Crocus sativus Flower Extract, Caesalpinia sappan Bark Extract, Glycyrrhiza glabra Root Extract, Rubia cordifolia Root Extract, Vetiveria zizanoides Root Extract), Caprylic/Capric Triglyceride, Tranexamic Acid, Alpha-Arbutin, Glycyrrhiza Glabra (Licorice) Root Extract, Dermawhite™ (Aqua (and) Psidium guajava Fruit Extract (and) Tartaric Acid (and) Disodium EDTA (and) Sodium Sulfite (and) Sodium Metabisulfite (and) Glycerin (and) Butylene Glycol (and) Saxifraga Sarmentosa Extract (and) Carica Papaya (Papaya) Fruit Extract), Puresil™ (Dimethicone (and) Dimethicone/Vinyl Dimethicone Crosspolymer (and) PEG-10 Dimethicone), Glycerin, Propanediol, Glyceryl Stearate Citrate, Cetearyl Alcohol, Squalane, Dimethicone, Sodium Hyaluronate, Acetyl Cysteine, Cica Exosomes (Centella Asiatica Leaf Vesicles (and) Water (and) Glycerin (and) Pentylene Glycol), Xanthan Gum, Phenoxyethanol, Tocopherol, Fragrance, Sodium Gluconate, Ethylhexylglycerin, Citric Acid.',
    precaution: 'For external use only. Avoid contact with eyes. Daily sunscreen is essential when using brightening actives. Keep out of reach of children. Patch test before first use recommended.',
    storage: 'Store at room temperature. Do not freeze. Protect from excessive heat and direct sunlight.',
    concern: ['Dark spots and marks', 'Dullness', 'Uneven tone'],
    faq: [['How many drops should I use?', 'Two to three drops on clean, slightly damp skin, tapped in until absorbed.'], ['Do I need sunscreen with it?', 'Yes. The pack is clear that daily sunscreen is essential when using brightening actives. Radiance Veil is step 3 of the ritual for that reason.'], ['Morning or night?', 'Both. Follow it with your moisturiser or sunscreen.']]
  },
  spf: {
    id: 'spf', step: 3, verb: 'Protect', name: 'Radiance Veil Moisturiser + Sunscreen SPF 50 PA+++', short: 'Radiance Veil', size: '50 g', price: 799,
    actives: '5% Niacinamide + 2% Amla', withs: 'With new-gen UV filters, Hibiscus and Beta Glucan',
    benefits: ['Shields', 'Hydrates', 'Illuminates'], kind: 'Moisturiser and SPF 50 PA+++ in one',
    line: 'Moisturiser and broad-spectrum SPF 50 PA+++ in one step, with a smooth, luminous finish.',
    world: { bg: '#0D0B09', ink: '#F5EEE3', accent: '#E3C79B', video: 'w_spf', tx: 'tx_spf' },
    pair: { a: ['2%', 'Amla'], b: ['5%', 'Niacinamide'], aNote: 'Rich in antioxidants; evens skin tone.', bNote: 'Supports the skin barrier and brightens skin tone.' },
    spin: 'p_sunscreen', shots: ['front', 'q', 'back', 'high'], cut: 'pp_sunscreen',
    formulated: 'Moisturiser and SPF 50 PA+++ sunscreen in one step. Broad-spectrum protection pairs with Amla and Niacinamide to give an even looking skin; Hyaluronic Acid and Beta-Glucan hydrate; Shea, Squalane and Murumuru Butter nourish; Ceramides and Panthenol support the barrier for a smooth, luminous finish.',
    directions: 'Apply an even layer over face and neck. Allow to settle into a luminous, protected finish. Reapply every 2-3 hours during extended outdoor exposure. Use every morning for best results.',
    does: [['Amla', 'rich in antioxidants; evens skin tone'], ['Niacinamide', 'supports the skin barrier and brightens skin tone'], ['Hibiscus', 'for smoother, supple-looking skin'], ['Beta Glucan', 'provides weightless hydration'], ['Panthenol', 'soothes and comforts skin']],
    badges: ['Dermatologically tested', 'Suitable for all skin types', 'In-vivo and in-vitro tested*', 'Daily sun protection'],
    badgeNote: '*In-vivo tested for SPF only.',
    inci: 'Aqua (Water), Diethylamino Hydroxybenzoyl Hexyl Benzoate (Uvinul A Plus), Bis-Ethylhexyloxyphenol Methoxyphenyl Triazine (Tinosorb S), Ethylhexyl Methoxycinnamate, Niacinamide, Propanediol, Squalane, Glycerin, Caprylic/Capric Triglyceride, C12-15 Alkyl Benzoate, Butyrospermum Parkii (Shea) Butter, Bifida Ferment Lysate, Panthenol, Sodium Hyaluronate/Hyaluronic Acid, Dimethicone, Emblica Officinalis Fruit Extract, Cetearyl Alcohol, Beta Glucan, Titanium Dioxide, Phenoxyethanol, Astrocaryum Murumuru Seed Butter, Hibiscus Sabdariffa Flower Extract, Morus Alba Root Extract, Ceramide NP (and) Ceramide AP (and) Ceramide EOP (and) Phytosphingosine (and) Cholesterol (and) Sodium Lauroyl Lactylate (and) Carbomer (and) Xanthan Gum (and) Water (and) Phenoxyethanol (and) Ethylhexylglycerin, Acetyl Hexapeptide-8, Glyceryl Stearate Citrate, Fragrance, Ethylhexylglycerin, Tocopherol, Xanthan Gum, Citric Acid, Glycerin (and) Water (and) Hedychium Coronarium Root Extract, Sodium Gluconate.',
    precaution: 'For external use only. Avoid direct contact with eyes. Discontinue use if irritation occurs. Do not rely solely on sunscreen for extended sun exposure. Keep out of reach of children. Patch test before first use recommended.',
    storage: 'Store below 30°C in a cool, dry place, away from direct sunlight and heat.',
    concern: ['Daily sun protection', 'Dehydration', 'Uneven tone'],
    faq: [['Do I still need a moisturiser?', 'No. Radiance Veil is a moisturiser and an SPF 50 PA+++ sunscreen in one step.'], ['How often should I reapply?', 'Every 2-3 hours during extended outdoor exposure, as the pack directs.'], ['Will it leave a white cast?', 'It is made to settle into a smooth, luminous finish. Apply an even layer over face and neck.']]
  },
  night: {
    id: 'night', step: 4, verb: 'Repair', name: 'Repair & Reset Night Cream', short: 'Repair & Reset', size: '50 g', price: 1599,
    actives: '0.3% Retinol + 2% Saffron', withs: 'With PDRN, Copper Peptide and Cica Exosomes',
    benefits: ['Renews', 'Brightens', 'Firms'], kind: 'Retinol night cream',
    line: 'Retinol renews overnight, buffered for comfort, with saffron for a brighter morning.',
    world: { bg: '#2A0707', ink: '#F7ECE2', accent: '#F0C98A', video: 'w_night', tx: 'tx_night' },
    pair: { a: ['2%', 'Saffron'], b: ['0.3%', 'Retinol'], aNote: 'Brightens for radiant skin.', bNote: 'Smooths fine lines and renews skin.' },
    spin: 'p_nightcream', wide: true, shots: ['front', 'q', 'back', 'high'], cut: 'pp_night',
    formulated: 'Ten results, one overnight formula. Retinol drives renewal, buffered by Aloe, Squalane and Niacinamide for comfort. Tranexamic Acid, Alpha-Arbutin and Saffron give an even looking skin; Copper Peptide and PDRN support firmness and recovery; Ginseng, Mushroom and Tocopherol defend against daily stress. Multi-active, engineered to compound.',
    directions: 'After your evening ritual of cleansing and serum, scoop a small amount and gently press it into your face and neck using warm palms. Use every alternate night for best results and build up gradually. Be sure to apply SPF the following morning.',
    does: [['Retinol', 'smooths fine lines and renews skin'], ['Saffron', 'brightens for radiant skin'], ['PDRN', 'supports overnight repair'], ['Copper Peptide', 'firms and restores bounce'], ['Cica Exosomes', 'calm and soothe, keeping retinol comfortable']],
    badges: ['Dermatologically tested', 'Suitable for most skin types'],
    inci: 'DM Water, Isopropyl Myristate, Squalane, Glycerin, Aloe Barbadensis Leaf (Aloe Vera) Extract, Butylene Glycol, Polyacrylate-13 (and) Polyisobutene (and) Polysorbate 20, Crocus Sativus Flower (Saffron) Extract, Panax Ginseng Root (Ginseng) Extract, Niacinamide, Ganoderma Atrum (Mushroom) Extract, Hydroxyethyl Acrylate/Sodium Acryloyldimethyl Taurate Copolymer, Copper Tripeptide-1, Glycerin, Aqua, Caprylyl Glycol & Ethylhexylglycerin, Phenoxyethanol (and) Ethylhexylglycerin, Sodium DNA, Centella Asiatica (Cica) Vesicles, Ceramide NP (and) Ceramide AP (and) Ceramide EOP (and) Phytosphingosine (and) Cholesterol (and) Sodium Lauroyl Lactylate (and) Carbomer (and) Xanthan Gum (and) Water (and) Phenoxyethanol (and) Ethylhexylglycerin, Tranexamic Acid, Alpha Arbutin, Perfume, Tocopherol, Retinol, Colour CI No. 15510, CI No. 47005.',
    precaution: 'Contains Retinol (Vitamin A): not recommended during pregnancy or breastfeeding; consult your doctor. PM use only. Discontinue if irritation persists. For external use only; avoid contact with eyes. Do not use on broken, inflamed or sunburned skin, or with other retinoid products. Keep out of reach of children. Patch test before first use recommended.',
    storage: 'Store in a cool, dark place. Close the lid firmly after use.',
    concern: ['Fine lines', 'Loss of firmness', 'Dullness'],
    faq: [['How often should I use it?', 'Every alternate night to start, building up gradually, as the pack directs.'], ['Can I use it during pregnancy?', 'No. It contains Retinol, which is not recommended during pregnancy or breastfeeding. Consult your doctor.'], ['Do I need SPF the next day?', 'Yes. Apply SPF the following morning; Radiance Veil is made for exactly that step.']]
  }
};
LUM.ORDER = ['cleanser', 'serum', 'spf', 'night'];
LUM.RITUAL = { id: 'ritual', name: 'The Ritual', short: 'The Ritual', size: 'All four steps', price: 3649 };
LUM.RITUAL.full = LUM.ORDER.reduce(function(s, k){ return s + LUM.PRODUCTS[k].price; }, 0);
