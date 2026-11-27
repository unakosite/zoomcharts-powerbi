# Network — Filter

Read [shared authoring](../shared/authoring.md) and [current defaults](../shared/preferred-defaults.md). Use this product's [standard preset](../../assets/presets/network-standard.json) through the [preset application rules](../shared/presets.md).

Apply [shared feature checks](../shared/feature-review.md) to supported optional features, using this product's own roles and controls.

For data-shape preparation and independent reconciliation, read [data preparation](../shared/data-preparation.md). For feature discovery, use [preview cards](../shared/feature-cards.md); illustrations do not establish runtime acceptance.

## Data and hierarchy

Required **display fields**: Nodes; Measure.

Use categorical node data and one numeric Measure. Inspect actual node-role cardinality/mapping before constructing the relationship path.

## Formatting

Follow [formatting and lookup](../shared/authoring.md#formatting-and-lookup) with visual slug `network` and this product's [schema](../capabilities/network.json).

## Package-verified binding contract

Read [full capabilities](../capabilities/network.json) for this product's GUID, package version/hash, exact mappings, descriptions and property types. See [metadata and registration](../shared/authoring.md#metadata-and-registration) for source and package-handling rules.

Nodes is Grouping role `Nodes` (up to nine fields); numeric Measure is `Size` (maximum one). This package uses **categorical**, not matrix, mappings. It selects Nodes plus the optional grouping fields as categories and binds them in values as well. Do not replace this contract with Graph's source/target roles. `linkLabelNumericField` is GroupingOrMeasure; most image/color/text fields are Grouping.

| Display field | Internal role | Kind | Package condition range |
|---|---|---|---|
| Nodes | `Nodes` | Grouping | 0–9 |
| Measure | `Size` | Measure | 0–1 |
| Image Field | `imageField` | Grouping | 0–1 |
| Node Color Field | `nodeColorField` | Grouping | 0–1 |
| Link Color Field | `linkColorField` | Grouping | 0–1 |
| Link Label Field (numeric) | `linkLabelNumericField` | GroupingOrMeasure | 0–1 |
| Link Label Field (textual) | `linkLabelField` | Grouping | 0–1 |

Required initial bindings: `Nodes` AND `Size`.

[Minimal binding template](../../assets/examples/network/binding-template.json) uses illustrative model names; apply the [shared binding contract](../shared/authoring.md#bind-and-format) to the actual model.

## Acceptance

Check categorical paths, repeated node names, node size aggregation, expand/collapse, reset and enabled report targets. Do not reuse Graph source/target bindings.

Apply the [shared acceptance and correction gate](../shared/authoring.md#design-and-formatting-correction-gate) to the configuration and checks in this guide.
