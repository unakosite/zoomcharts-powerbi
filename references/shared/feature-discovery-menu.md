# Product feature-discovery menu

Read with [feature cards](feature-cards.md) when planning meaningful choices or answering a user-requested capability question. Use planning mode for one unresolved decision and gallery mode for independent discovery. Every card shows the defining feature, business benefit, exact product, essential prerequisites and tradeoff. Distinguish analytical functionality from presentation choices. A gallery may combine compatible features; it is not an exclusive choice between incompatible report designs.

| Product | Functionality and configuration cards; purpose |
|---|---|
| Donut | Bold center KPI with a fitting label; drill down with per-slice radial cues; rounded backgrounds on category names only; icons/logos on slices; bold reference-change indicators without backgrounds; Half Donut without a center KPI; 3D Donut with subtle illustrative depth, tilt and shadow. Native controls include `donut.gauge` and `donut.theme3d`; illustrated perspective is not an extra authored property contract. |
| Pie | Label backgrounds; category icons/logos; reference-value change indicators. No center KPI or hole controls. |
| Combo / Combo Bar | Multiple series; mixed line/column-or-bar/area treatments where supported; stacked contributions; clustered comparisons; thresholds; conditional formatting; actual/reference variants (reference line, lollipop, lipstick/overlap and supported alternatives); selected-category color emphasis. |
| Line | Multiple series; solid/dotted/dashed lines; thresholds; conditional formatting. Keep category order meaningful; genuine time axes belong to Timeline/TimeSeries. |
| Scatter / Bubble | Thresholds; shaded decision regions; regression lines; image nodes; category styling. Regression describes association, not causation. Bubble size is a separate optional metric unavailable as a Scatter size role. |
| Graph | Supported dynamic/radial/hierarchical layouts; full-network versus focus exploration; images; category styling; multiple links and directions; group auras. Preserve actual edge multiplicity and direction; a hierarchy layout needs suitable relationships. |
| Map | Custom geographic shapes for boundaries/selection; density-driven node clustering; category composition on nodes/clusters; images; category customization; shape conditional formatting. Donut-on-node appearance needs separately verified ring/hole support: bundled Map declares `nodes.pieChartOnNodes`, proving pie composition, not a Donut hole. Show the supported pie treatment honestly and explain the ring dependency; never relabel it Donut. |
| Waterfall | Data-driven column sequence; subtotal modes; reference thresholds; first-to-last change threshold; data-driven comments; stacked contribution breakdown; clustered change breakdown. Reconcile endpoints and signed contributions. |
| Timeline | Multiple series; mixed line/column/area treatments; stacked contributions; clustered comparisons; thresholds; conditional formatting; actual/reference alternatives including reference lines, lollipop and lipstick/overlap where supported. Preserve genuine dates and enabled-unit aggregation semantics. |

## Evidence and prerequisites

Catalog `sources` route to product guides and exact capability snapshots. Read relevant documentation sections, not only feature names or another product's API. Donut/Pie image and reference roles, point-chart regression/regions, Graph aura/link contracts and Waterfall sequence/comment/breakdown controls need their own bindings. Retain image provenance; generated or placeholder illustrations are not customer assets or host proof.

Filtering is standard behavior, not a separate feature-choice card. All families use the [approved card presentation approach](feature-cards.md#approved-presentation-approach); preserve product-specific functionality and readable legends while using coordinated grayscale illustrations.

Actual/reference cards need comparable units, grain and reference semantics. A scalar threshold differs from a per-category target series. Define missing/zero targets and favorable direction before conditional color/change indicators. Stacking explains additive contribution to a total; clustering compares components side by side. Mixed axes need explicit units and a reason; do not copy the example's secondary axis automatically.

Use category styling for identity emphasis rather than a threshold rule. Line styles retain series identities and a readable legend. Shape formatting needs real geographic IDs and aggregates; loaded boundaries do not prove assignment or selection. Shape Map and Map image/geometry contracts differ.

If exact runtime metadata cannot establish a requested mechanism, mark that particular option as requiring verification or explain the supported alternative. Do not silently drop it, fabricate properties or claim the entire product is unsupported. Cards are illustrations, never proof of current version, license entitlement, runtime filtering or accessibility.
