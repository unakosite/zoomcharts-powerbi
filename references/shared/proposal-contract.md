# Proposal inputs and selected-feature fidelity

Use the existing task-owned plan/brief, not a second approval document. Keep actual selections and their defining features from options through wireframe and build. The latest explicit user choice/correction is authoritative. Selection does not replace Microsoft's build approval.

## Compact mapping

Give relevant panels stable `id` values. `selected_configurations` entries carry `id`, `choice`, `panel_ids` and `required_features`. A panel's `configuration` and `features` describe the actual sketch treatment, not a wish list. For example:

```json
{
  "selected_configurations": [{
    "id": "location-treatment",
    "choice": "Nodes with source distance contours",
    "panel_ids": ["locations"],
    "required_features": ["reach"],
    "runtime_checks": [{
      "visual_id": "REPLACE_WITH_REAL_VISUAL_ID",
      "roles": ["latitude", "longitude", "nodeReachRadius"],
      "settings": [
        {"object": "shapeLayer1", "property": "show", "literal": "true"},
        {"object": "shapeLayer1", "property": "layerType", "literal": "'nodeReach'"}
      ]
    }]
  }]
}
```

The example illustrates the mapping structure, not universal role/layer names. Resolve the actual product's field contract, real visual ID, enabled reach layer, distance unit and expected literal values. Check these alongside independent business totals. Before build, omit `runtime_checks`; after build, missing checks remain explicitly unverified. Never declare a feature present solely to satisfy this helper. If the user selected icons, a comparison treatment or a hierarchy, track that feature just as deliberately.

## Structured sketches

The initial sketch follows the [wireframe precedence rule](required-behavior.md#skill-compliant-wireframes-and-user-overrides). Record deliberate user overrides with their affected panel/rule in the existing brief; do not invent an override from ordinary approval. For organizational Graph sketches use `kind:"graph", node_type:"card"`, stable node IDs, name in `label`, optional `role` and embedded raster `image`, normalized `x`/`y`, and explicit `links`. Badges derive distinct direct children in the illustrative links; optional nonnegative `child_count` depicts a source-supported full count when the sketch is only a subset. These are illustrations, not runtime badges or interaction tests. See [the fictional organizational example](../../assets/wireframes/example-organizational-plan.json).

Donut sketches accept `category_identification:"legend"` for an identifying top-inline legend with values/percentages beside slices and no repeated category names there. `"slices"` retains slice-led identification; use `label_layout:"outside"` where appropriate. Legacy data rows may retain an RGB `color` as intent metadata; the complete wireframe is displayed in grayscale, including images. Do not treat those RGB values as approved report colors. Assign and verify the actual mark/legend mapping during report creation. These sketch options do not establish actual runtime selectors. Plan suitable container proportions before rendering; inspect ring, legend and label balance rather than stretching panels to fit a template.

Map panels accept `preview_data` with `unit`, `scope`, optional `category_labels` and three representative `locations` (`name`, `value`) matching the bundled sourced geography. They remain illustrative. Other geography needs sourced projected geometry, never fabricated paths or renamed unrelated cities. Reach uses `configuration: "reach"`; categories can use `category-colors` or `category-icons`, with identities explained. The bundled contours are 80 km; do not relabel them as another distance.

Table panels can use aligned columns and rows directly:

```json
{"kind":"table","columns":["Center","Requests","Rating /5"],
 "rows":[["Example A",120,4.1],["Example B",95,3.9]]}
```

Include ordinary panel geometry/title/product/unit fields. Time sketches default to area unless `treatment: "line"` or `"columns"` expresses the approved alternative. Keep values and units representative and explicit. Bar panels wider than 40% of the page need a short `width_reason` based on content or simultaneous comparison.

The template's navigation **inside the canvas** switches pages by pointer or keyboard; there is no duplicate navigation above it. A single-page report has no page-switch controls. Top navigation precedes the title and filters; `navigation.placement: "side"` uses a separate rail. Reset includes its icon at the top-right on the top navigation row (or content header with a side rail), not the slicer row. The preview Reset is illustrative; its report action must be authored and tested as a bookmark. Set `reset:false` only for explicit omission/preservation scope.

Optional `controls` at plan or page level contain `{ "label":"Period", "value":"All", "x":32, "y":132, "w":240, "h":64 }`. They depict slicers; reserve their space and keep panels below them. Panels may include `info` for necessary explanations; legacy `subtitle` is routed to the same keyboard-accessible info button, not printed between title and plot. The selected explanation appears in the bottom information region. Optional page/plan `footer_note` is shown below the canvas (`data_note` remains a legacy fallback). Omit redundant date-period commentary when the slicer supplies it. Do not imply preview slicers filter data.

Scatter panels accept `x_axis` and `y_axis`, each with `title`, `min`, `max`; bounds must include source points. These are sketch scales, not proof of equivalent runtime controls. Point labels default to accessible hover titles to avoid collisions; `show_point_labels:true` requests visible labels when legible. Bar value labels reserve a right-aligned column inside the panel.

For category-styled Map sketches, provide `legend` items with `label`, RGB `color` for color/shape encodings, optional `shape` (`circle`, `square`, `triangle`) or `image` (HTTPS or raster data URL). Image-only entries need no invented color. The bundled three representative locations use these symbols in order, cycling if needed; use the same explicit mapping for the sketch marks and legend. This is illustrative geography, not a source join. Images replace swatches. For the actual report follow [Map legend generation](../visuals/map.md#generated-category-legend), using real category identities and observed formatting.

## Review checks

For candidate repetitive panels, optionally record `analysis.measure_ids` and `analysis.category_ids` using qualified model identities. The design helper flags the same measures across different categories or the same categories across different measures. Combine them with a field/measure parameter and use the space for another insight. A deliberate `parameter_group` or `simultaneous_comparison_reason` records an intentional exception; titles alone do not establish identical semantics. These checks supplement the [relationship safeguards](relationship-report-safeguards.md), including required Donut values/percentages, inline legends, group-color defaults and Reset spacing/sorts.

```text
python <skill>/scripts/review-design.py --plan <task-owned-plan.json>
python <skill>/scripts/review-design.py --plan <task-owned-plan.json> --report <report.Report>
```

Errors identify missing selected panels/features and mismatched configured roles/settings. Warnings flag wide bars, possible title-above-navigation and missing runtime fidelity evidence. Geometry detection is a heuristic: review actual native/custom navigation and titles visually, preserve justified exceptions, and do not automatically move visuals. The helper never edits a report or claims rendered/interaction acceptance.

Before wireframe delivery inspect grayscale navigation, selected structure, bar allocation and annotation placement. During report creation and final review inspect actual colors, derived fills and single-series area treatment separately; grayscale planning does not waive these rules. Explicitly resolve missing selected features or material departures from the brief. Apply all normal schema, source/model, saved-render and authorized-interaction checks separately.

For selected styling, record intended rounding independently of gradient and other treatments; do not mark the whole style accepted because one property rendered. Check navigation labels and a visible Reset icon/glyph at the actual page size, not only container bounds or configured icon keys. For light layouts, show retained slicers integrated with the page surface unless contrast/reference needs a separate panel. Short labels may accompany fuller page titles. Keep configured bookmark scope separate from observed Reset behavior.

## Precision and composition inputs

The wireframe accepts optional `number_format` on a panel or data row: `decimals` (0–6), `scale` (positive divisor), `prefix` and `suffix`. Defaults remain compatible; set explicit precision for ratings, currency and rounded thousands. Scatter axes accept their own `number_format`; tables accept `column_formats` aligned with columns. Donuts accept `percentage_decimals` (default 1) and `label_layout: "outside"` for compact slices with connector labels; use the default list when long labels need it. Percentages derive from original values, never from rounded display strings; rounding can still affect totals, so retain exact values in report tooltips.

Optional page `purpose` (`overview` or `detail`) and `composition_reason` explain justified deviations from the overview default of 3–5 analytical charts. `review-design.py` warns on an unreasoned sparse overview, oversized sparse panel or dominant KPI/header allocation. Optional panel `space_reason` records content needs such as meaningful expansion. These geometry heuristics prompt review; they never prove visual usability or waive explicit compact KPI/reference requirements.

## Evidence-aware acceptance

Apply [required behavior](required-behavior.md#acceptance-and-enforcement) independently of selected-feature and geometry checks. The optional `--acceptance` argument consumes concise task-owned checks with passed/failed/unverified status and evidence; it does not manufacture rendered proof. Failed rendered or interaction requirements remain errors even when PBIR checks pass. Mark user feedback that invalidates an earlier appearance pass as superseding that pass, and update the current experiment status before reuse.

## Comparable series in grayscale sketches

For same-unit actual/reference time comparisons, use `kind:"time", treatment:"overlap"`, `comparison:{"actual_label":"Actual","label":"Forecast"}` and a nonnegative `reference_value` alongside each row's actual `value`. The renderer uses one maximum and zero baseline, draws the wide reference behind narrow actual, and keeps both original values. Do not sum the pair or imply statistical confidence. This illustration proves neither runtime roles nor stacking; carry the selected feature into real visual checks. Shared units and actual/reference business meaning must be established from the source. Use 2–4 representative periods at conversation size; detailed periods belong in the report.

## Reference contracts and experiment evidence

In the existing brief record style requirements separately from functional selections: what came from the reference, which options were offered, the user's actual decision, supported mechanism/dependency, affected panel/visual IDs and distinct configuration/model/render/interaction outcomes. A reason such as “reference supplied” does not establish functional selection. Planning KPI sketches must communicate intended supporting detail/progress/variance hierarchy rather than a basic card when richer composition is required. Use the reference-fidelity recipe as the implementation example; unsupported sketch detail is a renderer limitation to resolve, not a waiver.

Maintain one authoritative current status (human-readable and machine-readable when used) alongside chronological history. Update phase, approval, delivered project, latest verified outcomes and exact remaining limitations after meaningful work. Supersede stale planning/pending diagnoses explicitly rather than deleting provenance. Record observation, hypothesis, attempted setting and measured result separately; failed attempts do not become recommended defaults. Distinguish fresh saved evidence from a warm unsaved view. Retain original warnings and timestamps/wait separation; do not reconstruct missing timing.

When recording run 13 or summarizing it later, supersede the earlier “reference supplies treatments; options skipped” interpretation: styling alone did not settle chart configuration. Include later user observations about missing KPI detail, internal stack rounding and Reset imbalance. Do not modify an existing report or historical experiment log merely because this skill is updated; those artifacts need their own task authorization.

## Horizontal comparisons and rich KPI sketch inputs

`kind:"bar", treatment:"overlap"` accepts the same comparison labels and per-row `reference_value` as time overlaps. It uses a common maximum and zero baseline, with the wider reference behind narrower actual bars. Reserve category/value label widths before allocating marks.

A single-value KPI panel accepts optional `context` and `comparison_text`, plus either `sparkline` (at least two finite numbers) or `progress` (a finite fraction 0–1). Retain true attainment in comparison text if the track is clamped, including over-target states. Units and all illustrative text must agree with the source or be explicitly illustrative. These are grayscale planning cues, not native Power BI bindings or live runtime proof.
