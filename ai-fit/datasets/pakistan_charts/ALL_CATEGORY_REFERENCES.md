# Men/women category reference library — 3 December 2026

The historical folder name is retained. The library now includes international
references as well as the existing Pakistani EshalPreet womenswear reference.

## Added source

[LC Waikiki official body size guide](https://www.lcwaikiki.rs/en/static/sizechart)
was checked on 3 December 2026. Its men's and women's body tables explicitly
provide body chest/bust, waist and hip circumferences in centimetres with
numeric/letter size mappings. The selected XS–XXL facts are retained in
`lcwaikiki_source_facts.json`. These are numerical facts with attribution, not
a copy of the page text or images; no open dataset licence or endorsement is
claimed.

The application converts cm to inches by dividing by exactly 2.54 and stores
four decimal places. Women's source `2XL` is normalized to application `XXL`;
men's source already uses `XXL`. No ranges were averaged and no missing body
measurements were inferred. Source height, neck and inseam columns were not
imported into this circumference-only reference. Inseam measuring endpoints
vary between sources and are not silently combined.

Each added reference covers:

- Upper: chest/bust, waist.
- Lower: waist, hips.
- Overall: chest/bust, waist, hips, combined from the same body's source row.

Overall coverage means a basic body-target comparison, not validation of a
particular dress, suit, sherwani, multi-piece set, dupatta or complete outfit.
Separate pieces can need different sizes; fabrics, cuts and lengths matter.
The source is international and is not a Pakistani population standard or a
physically fitting-labelled ML training dataset.

## Application use

Inventory → Edit/Add garment → Sizing reference:

- Use this store's chart (existing/default behavior).
- LC Waikiki men body reference.
- LC Waikiki women body reference.
- Existing EshalPreet reference for its supported upper/lower categories.

The retailer explicitly selects a reference per garment. A store can therefore
carry both men's and women's clothing without one global chart replacing the
other. The shopper's form and API use the same selected category chart and show
source/scope. Reference-based requests remain chart-only; no trained-model
confidence is enabled.

Existing stores and products retain their previous charts unless edited.
Unrelated CSV edits preserve an assigned reference. An explicit empty reference
selection returns the product to the store chart. Invalid/incompatible profile
IDs are rejected. Full charts are served as derived catalog data, not copied
into every stored product.

## Other guides reviewed

- [H&M men's guide](https://www.hm.com/nz/customer-service/sizeguide/men/):
  useful body references, but letter/range and numeric-size tables are not a
  direct six-point chart import; not flattened into invented point targets.
- [Next Pakistan guide](https://www.nextdirect.com/pk/en/sizeguides): men's
  chest ranges and numeric trouser waists do not provide the complete mapping
  needed by the current model. No hip targets inferred.
- [Breakout guide](https://www.breakout.com.pk/pages/sizing-guide): conflicting
  measurement instructions/units and missing men's hip facts require retailer
  clarification before body-chart integration.
- [EshalPreet](https://eshalpreet.com/pages/size-guide): existing women's
  reference rechecked; men's finished sizing is individually confirmed, so it
  was not repurposed into a men's chart.

## Verification and remaining work

65 app/sizing/analytics Python tests passed, including source-value conversion,
both profiles across three categories, profile validation, catalog metadata,
CSV preservation and clearing to the store chart. Browser checks exercise the
actual retailer assignment and shopper results with a disposable database.

These checks establish implementation behavior. They do not establish better
physical-fitting accuracy. Improvement requires matching the chart to the
actual retailer/product and independent fitting outcomes.
