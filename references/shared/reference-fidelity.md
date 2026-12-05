# Reference styling, rich KPIs and supporting controls

Use for reference-led planning, authoring and review. Read current Microsoft card/button metadata when implementing native controls; this recipe does not invent PBIR properties or replace the official authoring workflow.

## Separate the two contracts

Before layout, create the feature-by-feature inventory and palette-role mapping in [design safeguards](design-safeguards.md#reference-inventory-before-layout). Include navigation orientation and icon use; record preserved, adapted and omitted features with reasons for departures. Carry the inventory into separate saved whole-page reference and palette outcomes, plus independent icon/text button composition outcomes. A matching theme or approved wireframe alone cannot close those reviews. Reference proportions never authorize changing the strict canvas size.

Extract a compact **style contract**: surfaces/palette, typography, spacing, navigation and control composition, gradients/mark rounding, label treatment and KPI detail. Separately record the **analytical contract** from the user's decisions and data: page questions, measures, chart families, configurations and interactions. A screenshot does not settle that second contract. Explicit requests for the same charts/setup do, within the stated scope. Proactively offer useful configuration alternatives under exploration planning before the wireframe.

Compare the approved structure and reference style at equal aspect ratio and whole-page scale. Preserve rich detail rather than matching only colors and rounded rectangles. Reuse the reference's arrangement where it serves the new content; do not copy irrelevant measures or page inventory. If a required detail cannot be implemented, resolve the specific limitation instead of silently substituting a basic component.

## Rich KPI composition recipe

For a reference card with context and comparison, plan a compact composition with these roles, including only data-supported elements:

| Region | Example content and behavior |
|---|---|
| Label and primary value | Net sales; 1.2M, formatted in verified reporting units |
| Supporting context | Reporting scope or definition when needed; no redundant date caption |
| Comparison row | Achievement 80.0%, with the actual target value available |
| Progress track | Actual/target fill, neutral remaining track; define over-target handling so a clipped track cannot imply exactly 100% |
| Bottom detail | Shortfall 300K and target 1.5M, with directional indicator and source-supported status treatment |

These are synthetic illustrative values, not reusable report facts. A margin card might instead show margin and gross profit; an order card can show orders and a relevant supporting rate. Adapt the information roles, not the exact measures. Undefined business thresholds stay neutral; positive/negative mathematical signs alone do not establish good/bad. Preserve missing targets distinctly from zero. Progress and all accompanying values must respond to the same filter context.

Implementation sequence: resolve the supported native card's value/reference-label/layout/conditional-formatting capabilities first; compose supported native card/text/progress elements only where a single card cannot express the needed treatment. Bind every quantitative sub-element to model results rather than hard-coded text. Keep them within one compact card region, aligned to a shared content edge; group/tab-order coherently where supported. Native supporting elements are appropriate here; do not replace requested ZoomCharts analytical charts. Show hierarchy and comparison detail in the grayscale proposal, then validate one real card before replicating it. A plain number plus decorative accent line does not satisfy a reference containing progress, variance and supporting detail.

For native rounded surfaces, explicit amount scaling, compact progress tracks and zero-qualifier coverage, use the [scoped supporting-KPI examples](../recipes/native-supporting-kpis.md). Re-resolve native properties against the current Microsoft metadata; these examples do not override the report's design or prescribe universal dimensions.

Review main value, context, track, target, variance and status as one composition at whole-page size, including representative filtered, missing-target and over-target states when authorized. Reconcile arithmetic independently. Neither a populated value nor valid conditional formatting proves reference fidelity. The planning sketch must communicate these roles before implementation; do not claim the current basic KPI renderer supports richer detail without inspecting/extending it and validating the result.

## Native Reset composition recipe

Use a reset-arrow icon left of **Reset Filters**, with one explicit visible gap. Budget the combined icon + gap + measured label width first, then balanced outer padding and vertical centering. Resolve container padding together with native text/icon alignment and margins from exact Microsoft button metadata. Inspect effective theme/default/hover/focus overrides. The SVG preview's balanced geometry is not a native Power BI recipe or proof of native acceptance.

Implement and inspect one native button before repeating it. If the icon and text are independently centered, or one appears crowded/displaced, diagnose the actual content boxes and effective properties. Avoid successive arbitrary left-margin increments; they can move text while leaving the icon unchanged. If the selected native mode cannot provide the intended composition, use another supported native arrangement preserving one coherent action and accessible label, then verify it. No universal pixel recipe is claimed.

Acceptance requires a visible icon-to-text gap and approximately balanced left/right clearance around the combined group, with no clipping, overlap, tiny icon or white container gutters. Check the final saved render; default, hover and keyboard focus require their own authorized observations. A repeated user-observed alignment defect remains failed even if schema checks pass. Define/test bookmark filter scope, page behavior and baseline sorting separately from appearance.

## Slicers and interactive button states

Extract slicer backgrounds, borders, labels, typography, control type, dimensions and spacing from the supplied reference/directions before applying generic defaults. Compare them explicitly in saved renders. For buttons, keep hover changes subtle; resolve text/icon/fill together for every applicable state, including theme/default overrides. A normal-state pass is not a hover pass.

A supported fallback for a crowded native Reset is a full-width text action plus a separately positioned icon action using the same bookmark, coordinated background/geometry, accessible label and navigation order. Validate coherent behavior and all applicable states; do not prescribe this composition or pixel values for every button.
