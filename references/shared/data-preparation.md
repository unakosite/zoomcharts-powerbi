# Data preparation for ZoomCharts

Use before binding or when diagnosing totals, missing entities or filter propagation. Microsoft's semantic-model workflow owns model/DAX edits. This file specifies input semantics/reconciliation; selected guides own exact roles. Reuse correct fields rather than reshaping a shared model for cosmetic convenience.

## Route by data shape

| Family | Prepare and verify |
|---|---|
| Donut / Pie | Category levels, eligible numeric measure and meaningful whole; Others reconciliation and supported numeric domain. Donut reference/KPI inputs use their own recipe. |
| Combo / Combo Bar / Line | Category grain/order, distinct metrics or additive measure split by Legend. Comparisons and additive contributions differ. |
| Timeline | Numeric calendar components with documented recognized names, finest Date/DateTime and correct relationship. Read modeling preflight before creating columns. |
| TimeSeries | Date/DateTime plus series measures; do not copy Timeline hierarchy roles. Reconcile all enabled units. |
| Scatter / Bubble | Stable entity grouping, X/Y aggregation and Bubble size at that grain; labels do not establish point identity. |
| Graph | Source/target identities, real edges, endpoint attributes and edge measure; assignment-aware keys where necessary. |
| Network | Categorical paths and measure; repeated names must not accidentally merge identities. Do not impose Graph edge roles. |
| Map / Shape Map | Coordinates, location grain, units and node/shape allocation; image/layer contracts differ from each other and native Shape Map. |
| Waterfall | Ordered opening/contributions/closing and subtotal policy; signs/totals reconcile at each useful drill level. |

## Actual and target at different grains

Example sources: transactions `(Date, StoreID, ProductID, Amount)` and monthly store targets `(MonthStart, StoreID, Target)`. A target of 100 must not repeat per transaction/product.

Use shared date/month/store dimensions with unique keys and supported relationships. Keep targets at their real grain. Define whether partial dates/products preserve the month target, allocate by an agreed rule, or return blank below supported grain. Do not invent product targets. Actual product sales 30 and 50 produce store-month actual 80 and target 100, not target 200. Attainment is 80%, not an average of invented product percentages.

Carry the policy into model measures. Query store-month, multi-month, one product, partial month, missing target and zero target. Preserve BLANK versus zero and define denominator behavior. Bind original numeric measures only after reconciliation.

## Identities and relationships

Example employees `E17/Alex` and `E42/Alex` have edges `M1→E17` and `M2→E42`. Use IDs for identity and names for display. Multiple assignments may require assignment keys. Duplicate edges need a deliberate aggregation/de-duplication rule; self-links, cycles, disconnected entities and missing managers need intentional treatment, not automatic deletion.

Graph consumes edges; Network consumes categorical paths. For `Company→Department→Employee`, inspect whether matching department labels across companies should remain distinct. Verify actual key/label behavior before changing display labels. Query distinct nodes/edges/paths and filtered edge sets including all bound helpers. Apply Graph blank-safe helpers so nonblank focus/labels do not resurrect filtered relationships.

## Geographic locations and regions

Example orders `(S1,56.95,24.11,40)` and `(S1,56.95,24.11,60)` represent one store with sales 100. Preserve location identity and handle genuinely colocated stores deliberately. Validate latitude [-90,90], longitude [-180,180], swapped axes, nulls, impossible points and precision. Missing coordinates do not become `(0,0)`.

Verify geometry IDs/containment, border cases, unmatched points and allocation independently from boundary loading. Node/shape tooltips have separate grain. Cluster sales total 100; store count is 1. Reach requires finite distances and explicit km/mi, not pixel radius or implied travel time. Cluster category contributions reconcile to its measure.

## Time and snapshots

Example month-end balances Jan=100, Feb=120, Mar=110 give quarter-end 110 under a period-end rule, not 330. Flows sum appropriate events; ratios recompute numerator/denominator.

Choose a shared reporting date/cohort. Do not independently take each entity's last historical row unless required. Labels, sizes, statuses and tooltips use the same anchor. Query month/quarter/year expectations and verify visual aggregation at each enabled unit. Correct DAX at one grain does not prove zoom behavior. Follow Timeline component semantics and TimeSeries's distinct contract.

## Reconcile before replication

Start with a minimal valid visual; then add optional roles. Compare the full grouped query to independent controls for identities, totals, weighted ratios and propagation. Add tooltip/color/focus/reference roles individually when nonblank results alter category retention. Check duplicates, missing data, zeros, sparse children and filters. Propagate only after model and target visual agree; schema, rendering and interaction acceptance remain separate.
