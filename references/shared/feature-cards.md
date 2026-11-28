# Feature discovery and preview cards

Use when planning a broad report, recommending enhancements, or answering “show me what chart X can do.” Broad new-report proposals require illustrated configuration cards before brief lock unless the user explicitly skips them. Compare meaningful configurations within a product; a product inventory, prose-only alternatives or descriptions buried in the brief do not satisfy discovery. Include the cards in the same primary in-chat proposal as the wireframe, using the reusable renderer. Do not insert a gallery into every small edit or require individual card approvals. Preserve the [proposal readiness gates](exploration-planning.md#ready-for-approval) and Microsoft's build approval boundary.

## Select and explain

During planning choose 3–5 opportunities from the real question/data; do not always choose the first catalog entries. For an explicit chart-capability request show broader coverage grouped by comparisons, context, exploration and presentation, with more on request. Keep missing-data opportunities distinct from ready ones. Never claim the gallery exhausts the product's features.

Each card includes a simplified visual showing its distinguishing treatment, a business-facing title, exact product, benefit, exploration path, prerequisites/readiness, tradeoff and support source. Identify the recommended choice and why when justified. For example, compare individual Map nodes, real-distance contours and density-justified cluster composition rather than presenting Map, Donut and Timeline as if those were Map configuration choices. Missing coordinates mean “requires geocoding,” not a blank illustration or an unavailable Map. A static preview is an illustration; an interactive preview simulates the concept, not the ZoomCharts runtime. Neither verifies version compatibility, licensing, accessibility or actual report behavior.

Preview the defining difference: actual/reference overlap, conditional color rule, threshold, stacked components, selected source plus responding target, graph focus or map cluster expansion. For geographic previews use published geometry and projected coordinates; no invented country outlines. Reach circles must represent distance, not drive-time or guaranteed service coverage. Map category pies are cluster features and need category contributions. Native chart capability is not sufficient evidence of ZoomCharts support.

## Reusable renderer

The [catalog](../../assets/feature-cards/catalog.json) seeds discovery across all fourteen bundled Filter products. It records product scope, prerequisites, benefit, tradeoff, preview kind and local evidence paths. The helper outputs a self-contained HTML fragment with feature/basic toggles and a local shortlist, using illustrative data. It requires Python's standard library; no network, visual package, license or report is needed.

```text
python <skill>/scripts/render-feature-cards.py --visual combo --mode gallery --output <task-owned>/combo-cards.html
python <skill>/scripts/render-feature-cards.py --visual map --context <context.json> --limit 4 --output <task-owned>/map-cards.html
python <skill>/scripts/render-feature-cards.py --visual donut --list
```

Context JSON uses optional `question` (display text), `available_data` (verified concept tokens), `opportunities` (priority tags), and `features` (explicit catalog IDs). Example:

```json
{"question":"Where are stores missing their targets?","available_data":["categories","actual","target","coordinates","location_id"],"opportunities":["comparison","exceptions"]}
```

Omitted `available_data` means unknown; an empty list means no listed prerequisites confirmed. Tokens are semantic claims supplied after source/model inspection, not inferred from column names. Use `--list` to inspect IDs/tokens. The helper ranks inputs and tags, not business suitability. Pass explicit `features` for deliberate choices. Optional `configurations` maps selected feature IDs to contextual `title`, `description`, `benefit`, `exploration`, `readiness_note`, `tradeoff` and boolean `recommended`; omitted fields retain catalog evidence. These overrides cannot change products, prerequisites or support sources. Missing tokens remain “Needs data”; a contextual note may explain enrichment. Do not include credentials or sensitive row data.

When an in-conversation visualization capability/skill is available, follow its current display contract and emit the generated fragment through that surface. Do not require its presence as a dependency of report authoring. If unavailable, show concise cards in text with existing preview assets where supported, or provide a requested local preview file; disclose the display limitation and continue planning. Never claim a gallery was shown merely because a file was generated.

The shortlist is a preference aid. It does not authorize model changes, publishing or licensing. Host state delivery is best-effort; confirm the selected IDs from actual context before relying on them. A no-response is not approval, but existing delegated authority still permits design choices. Renderer output is for conversation/task artifacts, not a report screenshot or native custom visual.

## Extend safely

For an unlisted feature, look up the selected product's full relevant documentation and exact metadata, then adapt an appropriate preview. An existing preview kind can illustrate several verified mechanisms, but a similar-looking thumbnail does not establish support. Add reusable catalog entries only during authorized skill maintenance. Preserve evidence level: documentation/schema coverage, independently observed runtime behavior and illustrative rendering are distinct. Pins require their own contract; bundled cards cover Filter products.

Validate generated output at narrow/normal widths, feature/basic actions, shortlist state, text/labels and numerical/geometry consistency. Respect reduced motion and keyboard controls; essential content must not depend on hover. Do not submit follow-up messages or make external changes when a card is shortlisted.
