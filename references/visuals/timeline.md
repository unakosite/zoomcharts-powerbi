# Timeline — Filter

Read [shared authoring](../shared/authoring.md) and [current defaults](../shared/preferred-defaults.md). Use this product's [standard preset](../../assets/presets/timeline-standard.json) through the [preset application rules](../shared/presets.md).

Apply [shared feature checks](../shared/feature-review.md) to supported optional features, using this product's own roles and controls.

## Data and hierarchy

Required **display fields**: Date Hierarchy; Date Value (X-Axis); at least one Series (1–25).

Date Hierarchy supplies time units; Date Value supplies one datetime column matching the finest level. Resolve supported hierarchy column names from official documentation.

## Formatting

Follow [formatting and lookup](../shared/authoring.md#formatting-and-lookup) with visual slug `timeline` and this product's [schema](../capabilities/timeline.json).

## Temporal configuration

Enable Display Period and Display Unit controls. Use a genuine date aligned to the finest required grain, chronological category order and correct year/month/day semantics. Inspect enabled units separately from initial-unit settings; a monthly root does not establish daily navigation. Do not install a monthly-only enabled-unit profile when days are required. Differently cased time-unit keys are distinct.

Prefer a categorical Legend split for stacks/clusters of one additive measure. Distinct measures require deliberate units/series semantics. Color a secondary axis to match its associated series, including title and relevant ticks/line controls; when several series share an axis, use an unambiguous readable mapping. For dark mode, inspect every used value-axis title explicitly; built-in mode may leave explicit dark overrides unchanged.

## Package-verified binding contract

Read [full capabilities](../capabilities/timeline.json) for this product's GUID, package version/hash, exact mappings, descriptions and property types. See [metadata and registration](../shared/authoring.md#metadata-and-registration) for source and package-handling rules.

Date Hierarchy maps to Grouping role `Category` (up to nine fields); Date Value (X-Axis) maps to Measure-kind role `DateValue` (maximum one), and Series 1–25 map to `Values1`–`Values25`. Matrix rows use Category and matrix columns use Legend. DateValue has a date/time semantic despite its Measure kind: resolve the actual column/aggregation and date semantics from the target model and saved PBIR. The package describes hierarchy-unit detection from field names, including units embedded in names and number/unit periods. This does not verify a particular fiscal calendar or date hierarchy at runtime.

| Display field | Internal role | Kind | Package condition range |
|---|---|---|---|
| Date Hierarchy | `Category` | Grouping | 0–9 |
| Date Value (X-Axis) | `DateValue` | Measure | 0–1 |
| Legend | `Legend` | Grouping | 0–1 |
| Series N, N = 1–25 | `ValuesN` | Measure | 0–1 per slot |
| Dynamic Threshold 1 | `fromThresholdValue` | Measure | 0–1 |
| Dynamic Threshold 2 | `toThresholdValue` | Measure | 0–1 |
| Tooltip Content | `tooltipContent` | Measure | 0–no declared max |

Required initial bindings: `Category` AND `DateValue` AND at least one Series role (`ValuesN`, N = 1–25).

Do not bind an unaggregated raw Column to DateValue merely because it is a datetime. In the all_viz_with_skill_8 Desktop run that configuration failed at runtime; an explicit Min aggregation of the matching Date[Date] column rendered successfully. Resolve a date-returning aggregate/measure appropriate to the target model and exact host contract, with matching field/queryRef/display names. Verify one minimal Timeline with real data before cloning it. This observed Min configuration is not proof that every date measure, calendar or host version behaves identically.

[Minimal binding template](../../assets/examples/timeline/binding-template.json) uses illustrative model names; apply the [shared binding contract](../shared/authoring.md#bind-and-format) to the actual model.

## Acceptance

Check chronological order across year boundaries, hierarchy-to-date alignment, aggregation at each level, range selection, reset and native target filtering.

Apply the [shared acceptance and correction gate](../shared/authoring.md#design-and-formatting-correction-gate) to the configuration and checks in this guide.

## Time navigation and readable labels

Apply [shared label selection and number formatting](../shared/preferred-defaults.md#shared-label-selection-and-number-formatting); do not require value labels on every series or shrink axes to fit them. Choose time units from the report's analysis and exploration needs. Verify aggregation and navigation at every enabled unit, and verify the saved opening unit separately. For snapshots, coordinate period-end aggregation with the model and validate rendered results at each enabled grain. Do not disable a required unit to hide an aggregation or navigation defect. Keep interaction checks configured versus exercised under current authorization.

## Opening-state and proportional-layout verification

Review the actual opening unit and range separately from enabled units, report-required unit availability, drill-up and aggregation. In this package `displayUnits2` is the selectable Display Units card; `displayUnits` is the Initial Display Unit card, including `initialDisplayUnitMode` and `lastSavedUnit`. Use case-preserving parsing for Month `1_M` versus minute `1_m`. A custom initial unit must not remove other report-required units from selectable units.

The PMO experiment initially rendered Year after bottom/custom Month configuration with remember-last-unit false. A later combined correction used documented Min display-unit preference (`advanced.unitSizePolicy`) and Remember Last Saved Unit, restored Month through the UI and verified Month after normal save/close/reopen. Both timelines also passed Year-to-month drilling, Zoom-out to Year and Reset to Month. The experiment did not isolate which setting was sufficient independently; this is a verified combined configuration, not a universal initial-unit recipe or proof that Month was unsupported. Inspect effective saved configuration and documented dependencies, use authorized save/reload and normal close/reopen to verify persistence, and continue supported diagnosis until corrected or concretely blocked. Do not populate internal saved-state/cache properties to force a result. An annual render matching independent period-end controls proves those values, not Month-to-Year interaction or the requested opening state.

Apply the shared typography and mark-proportion rules at the intended page scale. A full-width four-year column view can produce oversized columns even with correct totals; tune supported widths/initial framing or revise the panel allocation and chart treatment. Do not retain that layout merely to demonstrate Year availability. Compare axes and labels with neighboring charts and the page’s KPIs/navigation after every size correction; a larger or smaller Timeline font is not a standalone acceptance target. Select column widths separately for dense monthly single-series views and sparse yearly comparisons. Inspect both extremes before accepting an override; narrowing a four-year comparison must not leave a dense risk chart with unnecessarily thin columns. Preserve the identity of the selected supported comparison treatment for paired values while reviewing the whole-page composition.
