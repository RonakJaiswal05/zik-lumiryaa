// What the product page and The Ritual page say (23 Dec 2026): benefits with the actives behind them, every active with its
// percentage, how the blend works together, how to use it, what to expect, cautions and questions.
// Source: LUMIRYAA_Ingredients_Benefits_Synergy_Website_v1 (23 Dec), worded to the Claims Register v1.0 and Bible v5.0.
//   node setup/lum-pdp-data.mjs            creates what is missing (definitions, metaobject types) and writes the copy
//   node setup/lum-pdp-data.mjs --dry      prints what it would write
// It never touches prices, media, status or publishing. No line here names another product, so a page can go live on its own.
// `faq` existed before: the old values are kept in setup/backups/lum-pdp-faq-before.json.
import { existsSync, writeFileSync } from 'node:fs';
import { gql, check } from './lib.mjs';

const DRY = process.argv.includes('--dry');
const T = { s: 'single_line_text_field', m: 'multi_line_text_field', l: 'list.single_line_text_field', j: 'json' };
const DEFS = [
  ['benefit_line', 'Benefit line', T.s, 'One line under the name: what it does for her day.'],
  ['actives_table', 'Every active', T.j, 'List of {n: name, p: percentage, i: INCI name, d: what it does, h: true for the two on the front}. Order is the order on the page.'],
  ['benefits_powered', 'Benefits, powered by', T.j, 'List of {t: benefit, d: what it means for skin, by: [actives]}. The first three also show beside the price.'],
  ['synergy', 'Why the actives work together', T.j, 'List of {t: title, a: [actives], d: how they work together}.'],
  ['synergy_note', 'Why the whole formula works', T.m, 'Closing paragraph of the blend section.'],
  ['why_percent', 'Why these percentages', T.m, 'Short note beside the list of actives.'],
  ['percent_note', 'Percentage footnote', T.s, 'For example: Percentages as supplied.'],
  ['texture', 'Texture and feel', T.s, 'What it looks and feels like. Only what anyone can see.'],
  ['when', 'Used in', T.l, 'am, pm or both. Places the product in the morning and night ritual.'],
  ['place', 'Place in the ritual', T.s, 'For example: The last step of the night.'],
  ['use_steps', 'How to use, step by step', T.l, 'One direction per line, as the pack directs.'],
  ['expect', 'What to expect', T.j, 'List of [title, text]. No weeks or days unless a study shows them.'],
  ['care_points', 'Before you start', T.l, 'The cautions that matter most, one per line.'],
  ['moments', 'Morning and night', T.j, 'The Ritual only: {am: text, pm: text}.'],
  ['made_by', 'Manufactured by', T.m, 'Manufacturer, address and licence number, as printed on the pack. Hidden while empty.']
];

const FIELD = (key, name, type, description, extra = {}) => ({ key, name, type, description, ...extra });
const METAOBJECTS = [
  {
    type: 'lumiryaa_review', name: 'Product review', displayNameKey: 'title',
    description: 'Real customer reviews. Nothing shows until the entry is Active and its status is approved. Reviews are published as written: never edit the meaning, never remove one for being negative.',
    capabilities: { publishable: { enabled: true } }, access: { storefront: 'PUBLIC_READ' },
    fieldDefinitions: [
      FIELD('product', 'Product', 'product_reference', 'The product reviewed.', { required: true }),
      FIELD('first_name', 'First name', T.s, 'First name only.', { required: true }),
      FIELD('city', 'City', T.s, ''),
      FIELD('rating', 'Rating, 1 to 5', 'number_integer', '', { required: true, validations: [{ name: 'min', value: '1' }, { name: 'max', value: '5' }] }),
      FIELD('title', 'Title', T.s, ''),
      FIELD('text', 'Review', T.m, 'Exactly as the customer wrote it.', { required: true }),
      FIELD('date', 'Date', 'date', 'The day it was written.', { required: true }),
      FIELD('verified', 'Verified buyer', 'boolean', 'Only when the order has been found in the store.'),
      FIELD('gifted', 'Received free', 'boolean', 'Tick if the product was a gift or sample. The page then says so (CCPA and ASCI).'),
      FIELD('photo', 'Photo', 'file_reference', 'Only with the customer\'s written permission.', { validations: [{ name: 'file_type_options', value: '["Image"]' }] }),
      FIELD('status', 'Status', T.s, 'Only approved reviews show.', { validations: [{ name: 'choices', value: '["waiting","approved","hidden"]' }] })
    ]
  },
  {
    type: 'lumiryaa_test_report', name: 'Test report', displayNameKey: 'name',
    description: 'A finished test with its report on file. It shows on the product page once the entry is Active. Quote the result exactly as the report states it.',
    capabilities: { publishable: { enabled: true } }, access: { storefront: 'PUBLIC_READ' },
    fieldDefinitions: [
      FIELD('products', 'Products', 'list.product_reference', 'The products this report covers.', { required: true }),
      FIELD('name', 'Test', T.s, 'For example: In vivo SPF test, ISO 24444.', { required: true }),
      FIELD('lab', 'Laboratory', T.s, '', { required: true }),
      FIELD('date', 'Date of the report', 'date', '', { required: true }),
      FIELD('result', 'Result, as stated', T.m, 'Word for word from the report.', { required: true }),
      FIELD('sample', 'Who was tested', T.s, 'For example: 30 volunteers, 4 weeks.'),
      FIELD('report', 'Report (PDF)', 'file_reference', '')
    ]
  }
];

const CERAMIDE = 'Ceramide NP, Ceramide AP, Ceramide EOP, Phytosphingosine, Cholesterol';
const a = (n, p, i, d, h) => (h ? { n, p, i, d, h: true } : { n, p, i, d });
const b = (t, d, ...by) => ({ t, d, by });
const s = (t, act, d) => ({ t, a: act, d });

const COPY = {
  'velvet-melt-cleanser': {
    benefit_line: 'Clears the day while keeping the barrier calm.',
    when: ['am', 'pm'], place: 'The first step, morning and night.',
    texture: 'A soft gel that melts into a milky lather.',
    benefits_powered: [
      b('Clean, without the tight feeling', 'Lifts away oil, sunscreen and the day, and leaves skin soft.', 'Panthenol', 'Squalane'),
      b('Clearer-looking pores', 'Helps clear excess oil and refine the look of pores.', 'Salicylic acid', 'Niacinamide', 'Neem'),
      b('Balance, with less shine', 'Helps keep the look of oil in check without leaving skin dry.', 'Zinc PCA', 'Niacinamide', 'Neem'),
      b('Barrier support', 'Helps replace what cleansing takes away, so skin stays comfortable.', 'Ceramide complex', 'Squalane', 'Probiotic ferment'),
      b('Smoother texture', 'Two exfoliating acids, at low levels, help refine the surface of the skin.', 'Salicylic acid', 'Gluconolactone'),
      b('A fresher, brighter look', 'Antioxidant care and tone support from the first step.', 'Vitamin C', 'Niacinamide'),
      b('Soft, hydrated feel', 'Skin feels cushioned after rinsing.', 'Panthenol', 'Gluconolactone', 'Squalane')
    ],
    actives_table: [
      a('Niacinamide (vitamin B3)', '5%', 'Niacinamide', 'Helps control the look of excess oil, refine the look of pores and support the skin barrier.', 1),
      a('Neem leaf extract', '2%', 'Azadirachta Indica Leaf Extract', 'Valued in Ayurveda for clarifying skin. Helps purify and balance.', 1),
      a('Panthenol (pro-vitamin B5)', '2%', 'Panthenol', 'Draws in moisture, so skin feels soft and comfortable after rinsing.'),
      a('Squalane', '1%', 'Squalane', 'A light lipid that helps replace the oils cleansing can take away.'),
      a('Vitamin C', '1%', 'Sodium Ascorbyl Phosphate', 'A stable form of vitamin C. Antioxidant care for a fresher look.'),
      a('Probiotic ferment', '1%', 'Bifida Ferment Lysate', 'Helps support a balanced, comfortable skin barrier.'),
      a('Ceramide complex', '0.5%', CERAMIDE, 'Three ceramides with cholesterol and phytosphingosine, the lipids a skin barrier is made of. Helps support it while you cleanse.'),
      a('Salicylic acid (BHA)', '0.5%', 'Salicylic Acid', 'Gently exfoliates to help keep pores clear.'),
      a('Zinc PCA', '0.5%', 'Zinc PCA', 'Helps keep the look of oil and shine in balance.'),
      a('Gluconolactone (PHA)', '0.1%', 'Gluconolactone', 'A mild exfoliating acid that also helps skin hold moisture.')
    ],
    why_percent: 'Five per cent niacinamide and two per cent neem lead the work, so they are the two on the front. The other eight are not a secret blend. They are here, each with its own number.',
    percent_note: 'Percentages as supplied. Neem is a leaf extract.',
    synergy: [
      s('Clear, and still comfortable', ['Salicylic acid', 'Neem', 'Zinc PCA'], 'Salicylic acid helps keep pores clear, neem helps purify the surface and zinc PCA helps keep the look of oil in balance. Three ways to work on oil, so each can stay at a modest level.'),
      s('Cleanse and replenish at once', ['Ceramide complex', 'Squalane', 'Panthenol'], 'Cleansing takes some of the skin\'s own lipids with it. These three help put them back in the same step, so skin finishes clean and comfortable.'),
      s('Balance, every wash', ['Probiotic ferment', 'Gluconolactone', 'Niacinamide'], 'The ferment supports the skin\'s balance, gluconolactone smooths while it holds moisture, and niacinamide supports the barrier.'),
      s('Brightness from the first step', ['Vitamin C', 'Niacinamide'], 'Antioxidant care and tone support begin the ritual with skin that looks fresh.')
    ],
    synergy_note: 'Three actives look after oil and pores, three support the barrier, and four keep skin balanced, fresh and soft. What is left is clean skin that still feels like your skin.',
    use_steps: ['Massage a small amount onto damp skin for 30 to 60 seconds.', 'Add water and work the gel into a light milk.', 'Rinse well with lukewarm water. Use morning and night.'],
    expect: [
      ['The first wash', 'The gel loosens into a light milk as you add water, then rinses away. Skin feels soft rather than tight.'],
      ['With consistent use', 'Helps keep skin looking clear, balanced and comfortable, and gives every step after it a clean start.'],
      ['What it is not', 'It is a cosmetic cleanser, not a treatment. A skin condition is best discussed with a dermatologist.']
    ],
    care_points: ['Patch test before first use.', 'Avoid contact with the eyes.', 'Stop using it if irritation occurs.'],
    faq: [
      ['Will it leave my skin feeling tight?', 'It is made not to. Ceramides, panthenol and squalane are in the formula to help replace what cleansing takes away.'],
      ['Can I use it twice a day?', 'Yes. The pack directions are morning and night.'],
      ['Does it remove sunscreen and make-up?', 'It lifts away oil, sunscreen and make-up. Massage it in for 30 to 60 seconds before you rinse.'],
      ['Can I use it if my skin is oily or prone to breakouts?', 'Salicylic acid, neem and zinc PCA help keep pores clear and the look of oil in balance. It is a cosmetic, not a treatment for acne. Patch test first, and speak to a dermatologist about any skin condition.'],
      ['Does it contain fragrance?', 'Yes. The full ingredient list is on this page, as printed on the pack.'],
      ['What do I use after it?', 'A serum, then moisturiser and sunscreen in the morning, or a night cream at night.']
    ]
  },

  'velvet-radiance-serum': {
    benefit_line: 'Helps visibly fade the look of dark spots and bring back glow, with consistent use.',
    when: ['am', 'pm'], place: 'After cleansing, morning and night.',
    texture: 'A white, translucent serum with a silky finish.',
    benefits_powered: [
      b('A softer look to dark spots', 'Helps visibly fade the look of spots and patchiness with consistent use.', 'Tranexamic acid', 'Alpha arbutin', 'Niacinamide'),
      b('A more even-looking tone', 'Works on the look of uneven tone from several directions at once.', 'Niacinamide', 'Tranexamic acid', 'Licorice'),
      b('Visible glow', 'Helps dull skin look brighter and more luminous.', 'Kumkumadi', 'N-acetylcysteine', 'Licorice'),
      b('Calm, comfortable skin', 'Soothing plant actives sit beside the brightening ones.', 'Cica exosomes', 'Licorice'),
      b('A hydrated, plump look', 'Adds moisture for a fresher, smoother surface.', 'Hyaluronic acid', 'Squalane'),
      b('Antioxidant care', 'Helps protect skin from everyday environmental stress.', 'N-acetylcysteine', 'Vitamin E', 'Kumkumadi'),
      b('A silky finish', 'Sinks in and layers well under a moisturiser or night cream.', 'Silicone blend', 'Squalane')
    ],
    actives_table: [
      a('Cica exosomes', '1%', 'Centella Asiatica Leaf Vesicles', 'Plant-derived (Centella) exosomes that help calm and comfort skin.', 1),
      a('Kumkumadi oil', '4%', 'Sesame seed oil with saffron, sappanwood, licorice, manjistha and vetiver extracts', 'The classical Ayurvedic radiance blend, built around saffron. Traditionally used for a luminous complexion.', 1),
      a('Niacinamide (vitamin B3)', '5%', 'Niacinamide', 'Helps visibly even tone, refine the look of pores and support the barrier.'),
      a('Tranexamic acid', '2%', 'Tranexamic Acid', 'Helps reduce the look of dark spots and uneven tone.'),
      a('Alpha arbutin', '2%', 'Alpha-Arbutin', 'Helps fade the look of dark spots with consistent use.'),
      a('Licorice root extract', '2%', 'Glycyrrhiza Glabra (Licorice) Root Extract', 'Calms, and helps skin look brighter and more even.'),
      a('Fruit extract complex', '2%', 'Psidium Guajava Fruit Extract, Saxifraga Sarmentosa Extract, Carica Papaya Fruit Extract', 'Guava, papaya and saxifraga, for a more radiant-looking complexion.'),
      a('Silicone blend', '2%', 'Dimethicone, Dimethicone/Vinyl Dimethicone Crosspolymer, PEG-10 Dimethicone', 'Gives the serum its silky finish and leaves a smooth surface for the next step.'),
      a('Squalane', '2%', 'Squalane', 'Light, skin-friendly moisture that keeps the serum comfortable to wear.'),
      a('N-acetylcysteine (NAC)', '1%', 'Acetyl Cysteine', 'An antioxidant that helps protect skin\'s radiance.'),
      a('Hyaluronic acid', '1%', 'Sodium Hyaluronate', 'Draws in moisture for a plumper, hydrated look.'),
      a('Vitamin E', '0.5%', 'Tocopherol', 'An antioxidant that helps protect the formula, and skin, from everyday stress.')
    ],
    why_percent: 'The pair on the front is the idea of the serum: a modern active beside an Ayurvedic one. Niacinamide, at 5%, is the largest single active in it, so it is listed here too, with everything else.',
    percent_note: 'Percentages as supplied (Cica exosome complex; Kumkumadi oil blend).',
    synergy: [
      s('Brightness from several directions', ['Tranexamic acid', 'Alpha arbutin', 'Niacinamide'], 'Uneven tone has more than one cause. These three work on different stages of how it shows, so each can stay at a moderate level.'),
      s('Ayurveda beside modern science', ['Kumkumadi', 'Licorice'], 'Saffron and the botanicals in Kumkumadi, with licorice, add radiance to the work of the modern actives.'),
      s('Brighter, and still calm', ['Cica exosomes', 'Licorice'], 'Brightening sits best on calm skin. Both help soothe while the other actives work.'),
      s('Protect, hydrate, glow', ['N-acetylcysteine', 'Vitamin E', 'Hyaluronic acid'], 'Two antioxidants help protect the glow you build. Hyaluronic acid keeps skin looking plump, so light falls on it more evenly.')
    ],
    synergy_note: 'Buying one active at a time means choosing, layering and balancing several bottles. Here the brightening, calming, antioxidant and hydrating actives were proportioned together, so the whole of it fits into two or three drops.',
    use_steps: ['Start with clean, slightly damp skin.', 'Tap in two to three drops until absorbed.', 'Follow with moisturiser and sunscreen in the morning, or your night cream at night.'],
    expect: [
      ['The first drops', 'White and translucent in the palm, silky on skin, with no heavy film.'],
      ['With consistent use', 'Helps visibly fade the look of dark spots, even the look of tone and bring back glow. Tone is slow work, so give it a steady place in your day.'],
      ['What to keep up', 'Sunscreen, every day. The pack calls it essential with brightening actives.']
    ],
    care_points: ['Wear sunscreen every day while you use it.', 'Patch test before first use.', 'Avoid the eye area.'],
    faq: [
      ['How many drops should I use?', 'Two to three, on clean, slightly damp skin, tapped in until absorbed.'],
      ['Morning or night?', 'Both. In the morning, follow it with moisturiser and sunscreen. At night, follow it with your night cream.'],
      ['Do I need sunscreen with it?', 'Yes. Daily sunscreen is essential when using brightening actives, and the pack says so.'],
      ['Are the exosomes plant-derived?', 'Yes. They come from Centella, the plant often called cica.'],
      ['What is Kumkumadi?', 'A classical Ayurvedic blend of saffron and other botanicals in sesame oil, traditionally used for a luminous complexion.'],
      ['Does brighter mean a different skin tone?', 'No. Here it means glow and a more even look. Your own skin tone stays yours.']
    ]
  },

  'radiance-veil-spf-50': {
    benefit_line: 'Moisturiser and sunscreen in one, so the morning ends in a single step.',
    when: ['am'], place: 'The last step of the morning.',
    texture: 'An even layer that settles into a smooth, luminous finish.',
    benefits_powered: [
      b('Two steps in one', 'Moisturiser and sunscreen together, so the morning stays simple.', 'The whole formula'),
      b('Hydrated, supple skin', 'Helps skin hold on to moisture through the day.', 'Hyaluronic acid', 'Panthenol', 'Squalane', 'Shea butter'),
      b('A more even-looking tone', 'Helps skin look brighter and more uniform.', 'Niacinamide', 'Amla', 'Mulberry'),
      b('Sun care, built in', 'Three UV filters sit inside the moisturiser.', 'Tinosorb S', 'Uvinul A Plus', 'Octinoxate'),
      b('Barrier support', 'Helps support the barrier and keep moisture in.', 'Ceramide complex', 'Niacinamide', 'Beta glucan'),
      b('Antioxidant care', 'Helps protect skin from everyday environmental stress.', 'Amla', 'Vitamin E', 'Hibiscus'),
      b('A smoother, softer look', 'Helps soften the look of expression lines and refine texture.', 'Acetyl hexapeptide-8', 'Hibiscus', 'Squalane')
    ],
    actives_table: [
      a('Niacinamide (vitamin B3)', '5%', 'Niacinamide', 'Helps visibly even tone, refine the look of pores and support the skin barrier.', 1),
      a('Amla (Indian gooseberry)', '2%', 'Emblica Officinalis Fruit Extract', 'Ayurveda\'s vitamin C-rich fruit. Antioxidant support for a brighter look.', 1),
      a('Uvinul A Plus', '7%', 'Diethylamino Hydroxybenzoyl Hexyl Benzoate', 'A UVA filter that stays stable in light.'),
      a('Tinosorb S', '7%', 'Bis-Ethylhexyloxyphenol Methoxyphenyl Triazine', 'A UVA and UVB filter that also helps keep the other filters stable in light.'),
      a('Octinoxate', '5%', 'Ethylhexyl Methoxycinnamate', 'A long-established UVB filter.'),
      a('Squalane', '2.5%', 'Squalane', 'Light moisture that leaves skin soft and smooth.'),
      a('Shea butter', '2%', 'Butyrospermum Parkii (Shea) Butter', 'Nourishes and softens, and helps skin hold its moisture.'),
      a('Hyaluronic acid', '2%', 'Sodium Hyaluronate / Hyaluronic Acid', 'Draws in moisture for a plumper, smoother-looking surface.'),
      a('Probiotic ferment', '2%', 'Bifida Ferment Lysate', 'Helps support a balanced, comfortable skin barrier.'),
      a('Panthenol (pro-vitamin B5)', '2%', 'Panthenol', 'Hydrates and soothes, for comfort through the day.'),
      a('Beta glucan', '1%', 'Beta Glucan', 'Helps skin feel soft, hydrated and comfortable.'),
      a('Ceramide complex', '0.5%', CERAMIDE, 'Helps support the barrier and keep moisture in.'),
      a('Acetyl hexapeptide-8', '0.5%', 'Acetyl Hexapeptide-8', 'A peptide that helps soften the look of expression lines.'),
      a('Murumuru butter', '0.5%', 'Astrocaryum Murumuru Seed Butter', 'A rich seed butter that adds softness.'),
      a('Hibiscus extract', '0.5%', 'Hibiscus Sabdariffa Flower Extract', 'Helps skin feel soft and look fresh.'),
      a('Mulberry root extract', '0.5%', 'Morus Alba Root Extract', 'Supports a brighter, more even-looking complexion.'),
      a('Vitamin E', '0.2%', 'Tocopherol', 'An antioxidant that helps protect skin from everyday environmental stress.'),
      a('White ginger lily root extract', '0.1%', 'Hedychium Coronarium Root Extract', 'A botanical extract, in a small amount.')
    ],
    why_percent: 'Niacinamide and amla lead the skincare, so they are the two on the front. The three UV filters do the sunscreen\'s work, and their amounts are here as well: 7%, 7% and 5%.',
    percent_note: 'Percentages as supplied.',
    synergy: [
      s('Three filters, one layer', ['Tinosorb S', 'Uvinul A Plus', 'Octinoxate'], 'Each filter has its own job, and Tinosorb S helps keep the others stable in light. They sit in the moisturiser, so there is no separate layer to remember.'),
      s('Filters, then antioxidants', ['UV filters', 'Amla', 'Vitamin E'], 'The filters do the sunscreen\'s work. Amla and vitamin E add antioxidant care against everyday stress.'),
      s('Hydration that stays', ['Hyaluronic acid', 'Ceramide complex', 'Shea and murumuru butters'], 'Hyaluronic acid draws water in, ceramides help the barrier keep it, and the butters soften the surface.'),
      s('Tone care through the day', ['Niacinamide', 'Amla', 'Mulberry'], 'Three ingredients that support a more even look, worn in daylight with sunscreen in the same layer.')
    ],
    synergy_note: 'A sunscreen protects. A moisturiser cares. One layer that does both brings sun care, hydration, barrier support and tone care to every morning, and leaves nothing to put on after it.',
    use_steps: ['Apply an even layer over face and neck as the last step of the morning, about two finger-lengths.', 'Let it settle for 15 minutes before you go out.', 'Reapply every 2 to 3 hours during extended time outdoors, and after sweating, swimming or towelling.'],
    expect: [
      ['The first layer', 'It spreads evenly over face and neck and settles into a smooth, luminous finish.'],
      ['With consistent use', 'Helps skin look more even and feel hydrated and comfortable.'],
      ['What to keep up', 'Reapplying when you are outdoors. One morning layer is not made to last a long day in the sun.']
    ],
    care_points: ['Do not rely on sunscreen alone. Seek shade and cover up in strong sun.', 'Avoid contact with the eyes.', 'Patch test before first use.'],
    faq: [
      ['Do I still need a moisturiser?', 'No. It is a moisturiser and a sunscreen in one step.'],
      ['How much should I use?', 'About two finger-lengths for face and neck, spread in an even layer.'],
      ['How often should I reapply?', 'Every 2 to 3 hours during extended time outdoors, and after sweating, swimming or towelling.'],
      ['Is it water-resistant?', 'It has not been tested for water resistance, so please reapply after swimming, sweating or towelling.'],
      ['Can I wear it under make-up?', 'Yes. Let it settle first.'],
      ['Which UV filters does it use?', 'Uvinul A Plus at 7%, Tinosorb S at 7% and octinoxate at 5%. The full ingredient list is on this page.']
    ]
  },

  'repair-reset-night-cream': {
    benefit_line: 'Helps visibly smooth texture and bring a brighter look, with consistent use.',
    when: ['pm'], place: 'The last step of the night.',
    texture: 'A rich cream. A pea-sized amount covers face and neck.',
    benefits_powered: [
      b('Softer-looking fine lines', 'Lines look softer and skin looks smoother with consistent use.', 'Retinol', 'Copper peptide', 'Ginseng'),
      b('Smoother texture', 'Helps refine the surface for a more polished look.', 'Retinol', 'Niacinamide'),
      b('A firmer, bouncier look', 'Helps skin look plumper and feel more supple.', 'Copper peptide', 'PDRN', 'Ginseng'),
      b('Night-time renewal', 'Supports the skin\'s own renewal while you sleep.', 'Retinol', 'Copper peptide', 'PDRN'),
      b('A more even-looking tone', 'Helps reduce the look of dark spots and patchiness.', 'Tranexamic acid', 'Alpha arbutin', 'Niacinamide', 'Saffron'),
      b('Barrier support', 'Helps skin hold on to moisture through the night.', 'Ceramide complex', 'Squalane', 'Niacinamide'),
      b('Calm, comfortable skin', 'Soothing ingredients help skin stay comfortable with retinol.', 'Cica exosomes', 'Aloe vera', 'Black reishi'),
      b('A rested, radiant look', 'Helps skin look luminous with consistent use.', 'Saffron', 'Ginseng')
    ],
    actives_table: [
      a('Retinol (vitamin A)', '0.3%', 'Retinol', 'One of the most studied actives in skincare. Helps visibly smooth texture and the look of fine lines over time.', 1),
      a('Saffron', '2%', 'Crocus Sativus Flower Extract', 'Prized in Ayurveda for radiance. Helps skin look brighter.', 1),
      a('Squalane', '4%', 'Squalane', 'Rich, skin-friendly moisture that keeps skin soft and helps cushion the retinol.'),
      a('Aloe vera', '3%', 'Aloe Barbadensis Leaf Extract', 'Soothes and hydrates, for comfort through the night.'),
      a('Ginseng', '2%', 'Panax Ginseng Root Extract', 'A root extract that helps tired skin look energised and firmer.'),
      a('Black reishi mushroom', '2%', 'Ganoderma Atrum Extract', 'Antioxidant care that helps skin feel calm.'),
      a('Niacinamide (vitamin B3)', '2%', 'Niacinamide', 'Supports the barrier and a more even look, and helps skin settle in with retinol.'),
      a('Tranexamic acid', '1%', 'Tranexamic Acid', 'Helps reduce the look of dark spots and uneven tone.'),
      a('Alpha arbutin', '1%', 'Alpha Arbutin', 'Helps fade the look of dark spots with consistent use.'),
      a('Copper peptide', '1%', 'Copper Tripeptide-1', 'Helps skin look firmer and more supple.'),
      a('PDRN', '1%', 'Sodium DNA', 'Supports the look of smoother, more resilient skin. Derived from salmon.'),
      a('Cica exosomes', '1%', 'Centella Asiatica (Cica) Vesicles', 'Plant-derived (Centella). Help calm and comfort skin.'),
      a('Ceramide complex', '1%', CERAMIDE, 'Helps support the skin barrier overnight.'),
      a('Vitamin E', '0.4%', 'Tocopherol', 'An antioxidant that helps protect the formula and the skin.')
    ],
    why_percent: '0.3% is a meaningful, responsible level of retinol, and the EU limit for face products. Saffron, at 2%, is the Ayurvedic half of the pair. The other twelve are here with their own numbers.',
    percent_note: 'Percentages as supplied.',
    synergy: [
      s('Renewal, from three sides', ['Retinol', 'Copper peptide', 'PDRN'], 'Retinol supports the skin\'s own renewal, copper peptide supports a firmer look and PDRN a more resilient one. Texture, lines and bounce are looked after together.'),
      s('Retinol, cushioned', ['Retinol', 'Ceramides', 'Squalane', 'Cica exosomes', 'Aloe vera'], 'Retinol is easier to live with when skin is comfortable. Ceramides and squalane support the barrier while cica and aloe soothe. Start slowly all the same.'),
      s('Even-looking tone', ['Tranexamic acid', 'Alpha arbutin', 'Niacinamide', 'Saffron'], 'Three modern actives that support a more even look, at night-time levels, with saffron for radiance.'),
      s('Ayurveda beside modern science', ['Saffron', 'Ginseng', 'Black reishi', 'Retinol'], 'Botanicals with a long history add antioxidant care and a rested look to retinol\'s modern work.')
    ],
    synergy_note: 'Retinol on its own can be a lot for skin. A rich cream on its own does little for texture. This jar holds both: a responsible level of retinol, the actives that support it, and a comfortable base to carry them.',
    use_steps: ['At night, after cleansing and serum, take a pea-sized amount.', 'Press it into face and neck with warm palms, keeping away from the eyes.', 'Start with two or three nights a week, on alternate nights, and build up gradually.', 'Apply sunscreen the next morning, every time.'],
    expect: [
      ['As you start', 'Mild tingling or dryness can happen when skin meets retinol. Use it less often if that persists, and stop if irritation develops.'],
      ['With consistent use', 'Helps visibly smooth texture, soften the look of fine lines and bring a brighter look.'],
      ['What to keep up', 'Sunscreen every morning, for as long as you use retinol.']
    ],
    care_points: ['Night only.', 'Start with two or three nights a week.', 'Wear sunscreen the next morning.', 'Not recommended during pregnancy or breastfeeding. Ask your doctor.', 'Patch test before first use.'],
    faq: [
      ['How often should I use it?', 'Start with two or three nights a week, on alternate nights, and build up gradually as your skin gets used to it.'],
      ['Can I use it during pregnancy or while breastfeeding?', 'No. It contains retinol, which is not recommended during pregnancy or breastfeeding. Please ask your doctor.'],
      ['Do I need sunscreen the next day?', 'Yes, every morning after you use it.'],
      ['Can I use it with another retinol or retinoid?', 'No. Do not combine it with other retinoid products, or use it on broken, inflamed or sunburned skin.'],
      ['Which skin types is it for?', 'The pack says suitable for most skin types. Patch test first, and go slowly if you are new to retinol.'],
      ['Is it vegan?', 'No. It contains PDRN, which is derived from salmon. We would rather tell you plainly.'],
      ['Does it contain colour or fragrance?', 'Yes, both. The full ingredient list is on this page, as printed on the pack.']
    ]
  },

  'the-ritual': {
    benefit_line: 'A complete ritual, decided for you.',
    when: ['am', 'pm'],
    moments: {
      am: 'Clean, balanced skin first. Then the serum. Then moisture and sunscreen in one layer.',
      pm: 'The cleanser takes off the day. The serum goes on next. The night cream finishes, while you sleep.'
    },
    synergy: [
      s('Niacinamide at every step', ['Niacinamide'], 'It is in all four, at balanced levels, so support for tone, pores and barrier carries on from morning to night.'),
      s('Barrier care throughout', ['Ceramides', 'Squalane'], 'Ceramides in three of the four, and squalane in every one, help keep skin comfortable while the actives work.'),
      s('Brightness, day and night', ['Tranexamic acid', 'Alpha arbutin'], 'They begin in the serum and carry on in the night cream, with sunscreen in the morning to look after what they build.'),
      s('Ayurveda at every step', ['Neem', 'Kumkumadi', 'Amla', 'Saffron'], 'One in each, always beside a modern active, always with its percentage on the front.')
    ],
    synergy_note: 'We did the thinking. Your skin does the telling.',
    care_points: ['The night cream contains retinol: night only, two or three nights a week to begin.', 'Wear sunscreen every morning.', 'Retinol is not recommended during pregnancy or breastfeeding. Ask your doctor.', 'Patch test each product before first use.'],
    faq: [
      ['What order do I use them in?', 'Morning: cleanser, serum, then moisturiser and sunscreen. Night: cleanser, serum, then night cream.'],
      ['Should I start all four at once?', 'If your skin is new to actives, bring them in one at a time and patch test each. Begin the night cream at two or three nights a week.'],
      ['Can I use the set during pregnancy or while breastfeeding?', 'The night cream contains retinol, which is not recommended during pregnancy or breastfeeding. Please ask your doctor before using the other three.'],
      ['Do I need anything else?', 'No. The third step of the morning is already a moisturiser and a sunscreen in one.'],
      ['Is the set vegan?', 'No. The night cream contains PDRN, which is derived from salmon.'],
      ['Is delivery free?', 'Yes. The Ritual always ships free within India.']
    ]
  }
};

const BAD = /anti-?age?ing|whiten|lighten|fairness|\bcures?\b|\bheals?\b|clinically proven|clinical-grade|dermatologist-|all skin types|paraben|cruelty|chemical-free|comedogenic|waterproof|sunblock|100%|white cast|remedy|miracle|by morning|dermawhite|!|…|\.\.\./i;
// proper apostrophes in everything a shopper reads
const curl = v => (typeof v === 'string' ? v.replace(/(\p{L})'(\p{L})/gu, '$1’$2') : Array.isArray(v) ? v.map(curl) : v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, curl(x)])) : v);
for (const h in COPY) COPY[h] = curl(COPY[h]);
const text = JSON.stringify(COPY); const hit = text.match(BAD);
if (hit) throw new Error('Wording against the claims register: ' + hit[0] + ' near ' + text.slice(Math.max(0, hit.index - 40), hit.index + 40));

const type = Object.fromEntries([...DEFS.map(d => [d[0], d[2]]), ['faq', T.j]]);
if (DRY) { for (const [h, c] of Object.entries(COPY)) console.log(h, Object.keys(c).join(' '), JSON.stringify(c).length); process.exit(0); }

// 1. metafield definitions
const have = new Set(gql('query { metafieldDefinitions(first: 100, ownerType: PRODUCT, namespace: "lumiryaa") { nodes { key } } }', {}, { mutate: false }).metafieldDefinitions.nodes.map(d => d.key));
for (const [key, name, t, description] of DEFS) {
  if (have.has(key)) continue;
  check(gql('mutation c($d: MetafieldDefinitionInput!) { metafieldDefinitionCreate(definition: $d) { createdDefinition { id } userErrors { field message code } } }',
    { d: { name, namespace: 'lumiryaa', key, type: t, description, ownerType: 'PRODUCT', access: { storefront: 'PUBLIC_READ' } } }).metafieldDefinitionCreate, key);
  console.log('definition', key);
}

// 2. metaobject types, empty: reviews and test reports
const types = new Set(gql('query { metaobjectDefinitions(first: 50) { nodes { type } } }', {}, { mutate: false }).metaobjectDefinitions.nodes.map(d => d.type));
for (const m of METAOBJECTS) {
  if (types.has(m.type)) continue;
  check(gql('mutation c($d: MetaobjectDefinitionCreateInput!) { metaobjectDefinitionCreate(definition: $d) { metaobjectDefinition { id type } userErrors { field message code } } }', { d: m }).metaobjectDefinitionCreate, m.type);
  console.log('metaobject type', m.type);
}

// 3. the copy; the old questions are saved once, before anything is written
const keep = new URL('./backups/lum-pdp-faq-before.json', import.meta.url), found = {};
for (const handle of Object.keys(COPY)) {
  const p = gql('query p($h: String!) { productByIdentifier(identifier: { handle: $h }) { id metafield(namespace: "lumiryaa", key: "faq") { value } } }', { h: handle }, { mutate: false }).productByIdentifier;
  if (p) found[handle] = p; else console.log('no product', handle);
}
if (!existsSync(keep)) writeFileSync(keep, JSON.stringify(Object.fromEntries(Object.entries(found).map(([h, p]) => [h, p.metafield ? JSON.parse(p.metafield.value) : null])), null, 1));
for (const [handle, p] of Object.entries(found)) {
  const mf = Object.entries(COPY[handle]).map(([key, v]) => ({ ownerId: p.id, namespace: 'lumiryaa', key, type: type[key], value: typeof v === 'string' ? v : JSON.stringify(v) }));
  check(gql('mutation s($m: [MetafieldsSetInput!]!) { metafieldsSet(metafields: $m) { metafields { id } userErrors { field message code } } }', { m: mf }).metafieldsSet, handle);
  console.log('written', handle, mf.length);
}
