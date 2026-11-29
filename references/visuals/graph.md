# Graph — Filter

Read [shared authoring](../shared/authoring.md) and [current defaults](../shared/preferred-defaults.md). Use this product's [standard preset](../../assets/presets/graph-standard.json) through the [preset application rules](../shared/presets.md).

Apply [shared feature checks](../shared/feature-review.md) to supported optional features, using this product's own roles and controls.

For data-shape preparation and independent reconciliation, read [data preparation](../shared/data-preparation.md). For feature discovery, use [preview cards](../shared/feature-cards.md); illustrations do not establish runtime acceptance.

## Data and hierarchy

Required **display fields**: Source Nodes; Target Nodes; Value.

Use explicit source/target node relationships and a numeric Value, with stable node IDs. Validate repeated IDs and intended edge direction.

## Organizational and hierarchical views

For large organizational or other hierarchical views, use focus nodes by default. Show the whole hierarchy only when all nodes and labels fit legibly in the intended viewport or the user requests it. Choose the initial expansion from rendered readability, not a fixed node-count cutoff. This is a hierarchy rule, not a default for every large graph.

Organizational charts default to **Card** nodes (`nodes.nodeType='verticalrecttext'`), with supplied images and a generic silhouette for missing employee images. Rectangle Text (`recttext`) is a different node type. Adjust image size as needed. For organizational charts only, default labels to employee name and role/title; keep additional values accessible in tooltips or detail unless requested on nodes. Open with enough connected reporting lines to explain the main structure and make repeated identities or unresolved roles clear. Keep this treatment specific to organizational charts; do not replace the general Graph preset.

Follow the [organizational hierarchy recipe](../recipes/graph/organizational-hierarchy.md) for assignment identity, endpoint lookups, missing managers, structural rows, blank-safe focus measures, native legends and the synthetic regression example.

## Formatting

For general category/group distinctions, default to different colors with a common node shape. Different shapes and node images are deliberate alternatives, not automatic additions. Offer unresolved full-network/focus scope and group color/shape/image choices as illustrated cards. Preserve organizational Card-node guidance above and explicit user/reference choices. See [relationship-report safeguards](../shared/relationship-report-safeguards.md) for dense graphs, blank-safe filtering, radius units and an independent selected-link regression.

Follow [formatting and lookup](../shared/authoring.md#formatting-and-lookup) with visual slug `graph` and this product's [schema](../capabilities/graph.json).

## Package-verified binding contract

Read [full capabilities](../capabilities/graph.json) for this product's GUID, package version/hash, exact mappings, descriptions and property types. See [metadata and registration](../shared/authoring.md#metadata-and-registration) for source and package-handling rules.

Source Nodes is Grouping role `fromNodes`; Target Nodes is Grouping role `toNodes`; numeric Value is Measure role `Size`. Matrix rows use `fromNodes`, while `toNodes` appears in the values selection despite its Grouping kind. The package describes target IDs as comma-separated and node IDs as containing no spaces; use separate label roles for human-readable labels. Optional `linkId` differentiates links. Many source/target/link appearance and tooltip fields are GroupingOrMeasure; do not force them all into numeric measures.

| Display field | Internal role | Kind | Package condition range |
|---|---|---|---|
| Source Nodes | `fromNodes` | Grouping | 0–1 |
| Target Nodes | `toNodes` | Grouping | 0–1 |
| Value | `Size` | Measure | 0–1 |
| Source Node Image | `sourceNodeImageField` | GroupingOrMeasure | 0–1 |
| Source Node Color | `sourceNodeColorField` | GroupingOrMeasure | 0–1 |
| Source Node Outline Color | `sourceNodeOutlineColor` | GroupingOrMeasure | 0–1 |
| Source Node Label | `sourceNodeLabelField` | GroupingOrMeasure | 0–9 |
| Source Node Shape | `nodeShapeField` | GroupingOrMeasure | 0–1 |
| Source Category Class | `categoryClassField` | GroupingOrMeasure | 0–1 |
| Source Node Radius | `sourceNodeRadius` | GroupingOrMeasure | 0–1 |
| Source Focus Nodes | `sourceFocusNodes` | GroupingOrMeasure | 0–1 |
| Source Node Auras | `sourceNodeAuras` | GroupingOrMeasure | 0–1 |
| Target Node Image | `targetNodeImageField` | GroupingOrMeasure | 0–1 |
| Target Node Color | `targetNodeColorField` | GroupingOrMeasure | 0–1 |
| Target Node Outline Color | `targetNodeOutlineColor` | GroupingOrMeasure | 0–1 |
| Target Node Label | `targetNodeLabelField` | GroupingOrMeasure | 0–9 |
| Target Node Shape | `targetNodeShapeField` | GroupingOrMeasure | 0–1 |
| Target Category Class | `targetCategoryClassField` | GroupingOrMeasure | 0–1 |
| Target Node Radius | `targetNodeRadius` | GroupingOrMeasure | 0–1 |
| Target Focus Nodes | `targetFocusNodes` | GroupingOrMeasure | 0–1 |
| Target Node Auras | `targetNodeAuras` | GroupingOrMeasure | 0–1 |
| Link Color | `linkColorField` | GroupingOrMeasure | 0–1 |
| Link Label Field (numeric) | `linkLabelField` | Measure | 0–1 |
| Link Label Field (textual) | `linkLabelTextField` | GroupingOrMeasure | 0–1 |
| Link Category Class | `linkCategoryClassField` | GroupingOrMeasure | 0–1 |
| Link Width | `linkWidthField` | GroupingOrMeasure | 0–1 |
| Link Defines Layout | `linkDefinesLayout` | GroupingOrMeasure | 0–1 |
| Link Id | `linkId` | GroupingOrMeasure | 0–1 |
| Source Tooltip Field | `nodePopupContentFields` | GroupingOrMeasure | 0–9 |
| Target Tooltip Field | `targetNodePopupContentFields` | GroupingOrMeasure | 0–9 |
| Link Tooltip Content | `linkPopupContentFields` | GroupingOrMeasure | 0–9 |

Required initial bindings: `fromNodes` AND `toNodes` AND `Size`.

[Minimal binding template](../../assets/examples/graph/binding-template.json) uses illustrative model names; apply the [shared binding contract](../shared/authoring.md#bind-and-format) to the actual model.

## Acceptance

Check identity collisions, repeated relationships, isolated nodes, edge direction, layout readability and actual filtering. Graph relationships are not a list of Donut Category levels.

Apply the [shared acceptance and correction gate](../shared/authoring.md#design-and-formatting-correction-gate) to the configuration and checks in this guide.
