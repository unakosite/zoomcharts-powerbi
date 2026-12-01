# Run 15 skill update review — 2026-12-01

## Scope

Applied the user's approved skill-update plan after the report experiment. Report/project files and historical experiment logs were not edited. Microsoft authoring/model skills and the separate Desktop lifecycle skill remain unmodified; lifecycle findings already have an applicable home there. No commit, push or publication is part of this update.

## Changes

- Explicit two-scenario card routing: proactive, one-decision planning cards; independent, user-requested capability galleries without a required dataset, selection or report mutation.
- Expanded existing catalog from 30 to 55 feature entries, preserving existing IDs and fourteen-product coverage. Added product-specific illustrative treatments, exact-product evidence routes, prerequisites and style/functionality distinctions. Gallery actions express interest; planning actions retain selection semantics.
- Covered Donut/Pie KPI exception, backgrounds/images/change indicators; series/cluster/reference/lollipop/category emphasis; line patterns; point regions/regression/images/groups; Graph directions/auras; custom Map shapes/formatting; and Waterfall sequence/subtotals/thresholds/comments/breakdowns. Existing overlap, mixed series, stacks, Graph layouts/focus and Map clustering/images/composition are retained.
- Kept a specific support limitation: Map `pieChartOnNodes` does not prove a Donut hole. Requested ring appearance requires its own exact-runtime evidence, not a relabelled pie thumbnail.
- Breadcrumbs move shown legends below the chart in preset resolution. Page review warns about breadcrumb/legend conflicts and inconsistent explicit legend positions. Added reference-led slicer and subtle/readable button-state checks.
- Extended grayscale planning with honest horizontal actual/reference overlap and optional rich KPI context/comparison/progress/sparkline inputs.
- Added scoped run-15 recipes for bookmark sorting, native KPI regressions and navigation fallback, plus source formula/units, timing/encoding/evidence logging guidance. Used existing bookmark-state and schema/lifecycle mechanisms rather than creating duplicate workflows.

## Validation

- 285 Python unit tests passed, including new gallery readiness, breadcrumb legend resolution, page consistency and rich sketch input tests. Initial new fixtures assumed a wrapper and KPI panel absent from existing fixtures; corrected those tests and reran successfully.
- Standard skill-creator validator passed using the existing isolated PyYAML dependency directory.
- `maintenance/test-run15-discovery.cjs` passed 56 gallery views: all fourteen products at 360/1024 widths in light/dark host schemes. Checked populated SVGs, document overflow, unknown readiness, gallery headings, unavailable host, successful interest submission and failed submission. Also checked rich KPI progress and common-baseline/proportional-width horizontal overlaps. Tests use synthetic inputs and mocked conversation submission, not live report changes.
- Internal render review exposed old generic bar thumbnails in Donut/Line galleries; adjusted the source-chart illustrations. Regression illustration uses a least-squares line over its illustrated points. Waterfall additions reconcile 80 + 30 - 15 + 25 = 120; subtotal is 110.
- Preserved original per-line endings in unchanged content. `git -c core.whitespace=cr-at-eol diff --check` passes; repository configuration was not changed.
- Generated validation HTML/PNGs/results remain outside repository/installed skill content in the task-owned visualization directory `skill-run15-validation-final2`.

## Evidence limits

Browser checks validate illustrative cards and sketches only. No Power BI runtime test, new AppSource version verification, license activation, actual customer geometry/image binding or exhaustive live interaction test was performed during this skill update. Visual-review observations from the earlier report remain experiment evidence with their original limits.

## Installation

Source and installed skill content matched before edits. Sync only changed/new skill-content files after checking installed predecessors against Git HEAD; preserve unrelated files and exclude repository/maintenance documentation and generated caches. Final byte-for-byte inventory comparison and installed quick validation are required before handoff. Leave all source changes uncommitted for GitHub Desktop review.

Completed: 23 changed/new skill-content files synced after predecessor checks; all 222 skill-content files compare byte-for-byte with zero mismatches or installed-only content files. Both repository and installed copies pass the standard validator. Repository-only maintenance files and generated validation artifacts were excluded. All changes remain uncommitted.
