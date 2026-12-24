# The store pages' share of build_prelaunch_theme.py: until a product is revealed, the bag, the search, the ritual guide, the
# promise, the reviews and the waitlist must not name it, picture it or price it.
# In build_prelaunch_theme.py, just before the block for sections/page-ingredients.liquid:
#   from prelaunch_store_pages import store_pages
#   store_pages(rd, wr, head, skip_tag, skip_liquid)
# (a script's own folder is on the import path, so nothing else is needed)
TAG = '{%- for p in collections.all.products -%}'
LOOP = '  for p in collections.all.products'


def store_pages(rd, wr, head, skip_tag, skip_liquid):
    f = 'sections/main-cart.liquid'
    wr(f, skip_tag(head(rd(f)), TAG, 1, f))

    f = 'sections/main-search.liquid'          # already has the phase at its top
    wr(f, skip_liquid(rd(f), LOOP, 4, 1, f))

    for f in ('sections/page-ritual-guide.liquid', 'sections/page-promise.liquid', 'sections/page-waitlist.liquid'):
        wr(f, skip_liquid(head(rd(f)), LOOP, 4, 1, f))

    f = 'sections/page-reviews.liquid'
    s = skip_tag(head(rd(f)), TAG, 2, f)
    wr(f, skip_liquid(s, LOOP, 4, 1, f))
