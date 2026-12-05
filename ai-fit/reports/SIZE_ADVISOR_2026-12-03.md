# Module 2: explainable size advisor

Implemented 3 December 2026. Recommendation remains based on the selected
retailer's body chart. No newly trained ML model, physical-fitting accuracy,
confidence percentage or population-wide claim was introduced.

## What changed

- The result now compares each entered body dimension with the selected size's
  chart target and explains whether it is above, below or close to that target.
- Up to two other listed sizes are shown, prioritizing adjacent available sizes.
  Measurements exceeding a smaller size's targets are explicitly identified.
- A deterministic sensitivity check evaluates +/-0.5-inch changes separately
  for each dimension and all dimensions together. If these probes change the
  chart size, the UI asks the shopper to remeasure. This is a hypothetical probe,
  not an exhaustive uncertainty interval or calibrated confidence score.
- Optional sleeve/inseam discrepancies are flagged separately. Body-chart
  differences are not described as finished-garment ease.
- The UI replaces the prominent "Perfect" label with "Close chart match" and
  calls for retailer review when no close chart match is available. Existing
  API labels remain compatible with existing consumers.
- Editing measurements clears the previous result. Responses for old inputs
  cannot overwrite the current measurements, including responses after a form
  rerender or category change.

## Scope verified from current code

The current API and UI support upper, lower **and overall** chart-based sizing.
Overall requires chest/bust, waist and hips. Earlier Module 2 evaluation notes
describing upper/lower-only are historical and do not describe the current
code. Supporting a category is not evidence of independent physical-fit
validation. Charts may still be illustrative; retailers must verify their
product applicability. The saved EshalPreet reference is general womenswear,
not a menswear chart or validated full-set fitting dataset.

RF/KNN research training and compatibility loading still exist. No suitable
production-enabled fitting model was established by this change. The numerical
chart thresholds and length weighting remain heuristics, not learned fit
probabilities. Height/weight context is not used to invent missing dimensions.

## Verification

- `python -m unittest test_sizing test_app test_analytics -q`: **60 passed**.
  Includes five new advisor cases covering remeasurement boundaries, interior
  values, unavailable sizes, alternatives and lower/optional length behavior.
- `node test_size_advisor.cjs`: disposable database, all three categories,
  measurement comparisons, alternatives, stale-response rejection, mobile
  width 390 and zero browser JavaScript errors.
- `node --check static/app.js`: passed.
- Raw measurements/advice are returned only for the current request; the
  existing event logger continues storing coarse size/category events, not raw
  measurement values. No real store charts were overwritten by these tests.

Browser evidence: `tmp/evaluation/size-advisor/browser-results.json` and PNGs.
These are software checks, not measurements of model accuracy.

## Panel explanation

"The current module is an explainable retailer-chart decision system. It
compares the shopper's measurements, explains the suggested size, flags
measurement sensitivity and shows available alternatives. Physical-fit
validation requires independently collected fitting outcomes; RF/KNN research
code is not presented as a trained live model."
