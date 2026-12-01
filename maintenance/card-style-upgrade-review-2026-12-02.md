# Feature-card design update — 2026-12-02

## Authorized scope

The user approved the seven reviewed Donut examples and requested the remaining feature cards use the same style and approach. Applied to the maintained ZoomCharts skill first. No report, model, source dataset or historical report experiment files were edited. Existing unrelated README/installation/maintainer/prerequisite documentation changes were preserved. No commit, push or publication is authorized or performed.

## Implemented

- Shared modern grayscale card styling: consistent opaque rounded surfaces, heading above the illustration, readable labels, concise business-purpose caption, subtle controls, and expandable prerequisites/tradeoffs/support sources. Preserved distinct planning and independent discovery-gallery workflows and their action semantics.
- Seven approved Donut treatments in the reviewed order: center KPI, Drill down, reference indicators, label backgrounds, slice icons, Half Donut, 3D Donut. Bold KPI and label fit inside the hole. Reference indicators are bold without backgrounds. Rounded backgrounds contain only category names. Icons are on slices with a matching legend. Half Donut has no KPI. 3D retains the approved very slight illustrative tilt, depth and shadow.
- Removed the generic chart-filter choice from every product gallery; filtering remains standard behavior and its configuration/testing guidance remains. Selectable geographic shape layers remain a distinct feature, named for their actual mechanism.
- Shared Donut/Pie geometry with product exceptions, source-aware values/references, icon rendering and drill root/child/reset demonstration preserved across resizing. Added native Donut gauge/theme3d metadata routes without inventing authored perspective/shadow settings.
- Applied the same spacing, grayscale, concise hierarchy and legend approach to all fourteen Filter families. Improved actual product depiction: horizontal Combo Bar drilling, month labels for temporal examples, meaningful Graph card node details, real symbolic icons for point/map image concepts, visible legends, reconciled Waterfall sketches and unclipped annotation space.
- Catalog now contains 56 entries: previous 55 minus the generic filtering option plus Half Donut and 3D Donut. Other existing feature IDs remain available; gallery ordering for round charts follows the approved sequence.

## Validation and limits

- Full Python suite: 286 tests passed. Focused feature-card suite: 19 passed.
- Standard skill validator passed for the repository; installed copy must pass after sync.
- Browser evaluation covers all fourteen product galleries at 320/736/1024 widths in light and dark host schemes: 84 views, zero JavaScript errors, zero document overflow and zero out-of-view SVG text findings. Checked populated illustrations, Donut fit/background/icon/half/3D invariants, drill state through resizing, contextual references, planning selection, gallery interest, missing-host and rejected-submission behavior.
- Reviewed rendered Donut, Pie, Combo Bar, Graph, Map, Scatter, Waterfall and Timeline examples internally; browser checks cover the remaining shared-family cases. Illustrative card validation is separate from Power BI runtime, package version, licensing, native interactions and accessibility verification.
- Synthetic browser outputs remain outside repository/installed content in the thread-owned `card-style-validation-20261202-delivery2` directory. No customer assets or report screenshots were added to skill content.
- Source/installed predecessors matched before editing; recorded hashes protect against concurrent installed edits during sync. Copy only the eight changed content files and two new card assets. Exclude repository documentation, this review, maintenance helpers and generated caches; preserve other files. Leave source changes uncommitted for review.

Completed: ten content files synced after predecessor-hash checks; all 224 source/installed skill-content files match byte for byte. Both copies pass the standard validator. Diff whitespace check passes. Report files and unrelated repository documentation were left unchanged; all source changes remain uncommitted.
