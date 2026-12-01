# Native supporting KPI examples

Use only for native supporting cards, surfaces and tracks. Requested analytical charts stay ZoomCharts. These patterns came from Desktop 2.160.1151.0; inspect the current Microsoft visual metadata, saved selectors and effective theme before using them. Validate one real composite, then review the whole page and authorized filtered states before replication. No example is an importable report or proof of a later host's behavior.

## Rounded surfaces use shape-specific controls

`roundEdge` did not set the intended pixel radius for a native `rectangleRounded` in the observed host. The supported pixel-based alternative was `shape.tileShape = "rectangleRoundedByPixel"` with `shape.rectangleRoundedCurve = 16`. Here is an illustrative `visual.objects.shape` entry:

```json
{"properties": {
  "tileShape": {"expr": {"Literal": {"Value": "'rectangleRoundedByPixel'"}}},
  "rectangleRoundedCurve": {"expr": {"Literal": {"Value": "16L"}}}
}}
```

Sixteen is an example, not a standard radius. Keep the report's intended corner treatment and use the selector/state structure returned by the host. Diagnose outline, fill, shape and container-border settings separately; do not write every corner control in the hope that one works.

## Scale numbers before formatting text

Keep numeric measures unchanged for charts and arithmetic. For a supporting text measure, an explicit divisor makes the suffix unambiguous:

```dax
Sales label =
VAR Amount = [Net Sales]
RETURN IF(ISBLANK(Amount), BLANK(),
          FORMAT(DIVIDE(Amount, 1000000), "0.00") & "M")
```

For example, the synthetic amount 1,234,567.89 becomes 1.23M. A thousands label uses divisor 1000 and suffix K. Choose the scale for the actual data and viewing purpose; reconcile negative, small, zero and blank values. Do not rely on a trailing-comma FORMAT pattern without checking its result in the actual model, or append M/K to an unscaled value. Native display-unit enums are a separate mechanism: resolve them from current metadata rather than copying text-measure syntax.

## Compact progress tracks

In the observed host, a 16-canvas-unit-high native stacked bar rendered a tiny responsive chart icon. A 24-unit container with `visual.objects.general` settings `responsive=false` and `responsiveLegacy=false` rendered a usable track. This supported setting fragment was used:

```json
{"properties": {
  "responsive": {"expr": {"Literal": {"Value": "false"}}},
  "responsiveLegacy": {"expr": {"Literal": {"Value": "false"}}}
}}
```

These flags and dimensions are a scoped troubleshooting example. Re-resolve the selected native bar's current metadata; do not transfer the property names to ZoomCharts or force every track to 24 units. Bind actual progress and remaining portions to the same context, use one honest baseline, and remove unnecessary axes, labels, legends and padding through supported controls. Define over-target and no-target behavior; clamping a track must not conceal the true attainment shown alongside it. Inspect the final apparent thickness at whole-page scale and keep the track clear of context/target/variance text and neighboring controls.

## Zero qualifiers versus no eligible targets

Illustrative names below represent a person-grain dimension and measures whose target meaning has already been established:

```dax
People meeting target share =
VAR Eligible = COALESCE(
    COUNTROWS(FILTER(VALUES(Staff[StaffID]), [Target] > 0)), 0)
VAR Qualifying = COALESCE(
    COUNTROWS(FILTER(VALUES(Staff[StaffID]),
        [Target] > 0 && [Sales] >= [Target])), 0)
RETURN IF(Eligible > 0, DIVIDE(Qualifying, Eligible), BLANK())
```

With one eligible person below target, the result is 0%, with context such as “0 of 1”; with no eligible people, the share remains undefined. Format that no-target state intentionally rather than claiming 0% performance. Keep identity on stable keys, not names, and adjust eligibility to the source policy instead of assuming every report excludes nonpositive targets. Validate baseline, one under-target member, equality at target, all qualifying, and no eligible targets through the semantic-model workflow. A rendered zero and its supporting count must agree; a static DAX example is not a live calculation test.

## Later formatting can regress a working composite

In run 15, sparklines and a progress track disappeared after a container-formatting batch. Removing the newly added container `general` entry and returning padding to an unscoped zero entry, while retaining visual-level `responsive=false` / `responsiveLegacy=false`, restored them. Several settings changed together; the individual causal property is not isolated. Diagnose the affected visual's saved objects, selectors and theme instead of globally stripping container accessibility settings. Recheck every quantitative sub-element after shared formatting changes and in filtered/no-target/over-target states.
