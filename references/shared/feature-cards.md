# Feature discovery and preview cards

Use to compare meaningful unresolved chart configurations during report planning, recommend enhancements, or answer “show me what chart X can do.” For a new report, deliver an options-only preview before generating layout, receive the user's selection or custom approach, then show the full wireframe in a separate reply. Never combine the cards with the wireframe or repeat them afterward. Preserve [planning sequencing and skips](exploration-planning.md#configuration-choices-before-layout) and Microsoft's build approval boundary.

## Select and explain

Offer only genuine alternatives where user input would change the approach. Usually two or three coherent approaches suffice, without a fixed card count or one-card-per-chart requirement. Compare configurations such as clustered versus stacked contributions, or individual map nodes versus source reach contours versus density-justified cluster composition. Do not show charts with only one sensible treatment, or decisions already made. Make those choices silently; the user will see and can revise them in the wireframe. If no meaningful choice remains, skip cards and proceed to layout. Explicit selections, skips and delegated design authority remain authoritative.

Invite the user to choose an approach or describe their own. Wait for selection when it is needed; local shortlist state or elapsed time alone is not a user reply. For an explicit chart-capability request, broader grouped coverage is appropriate; the planning shortlist limit does not constrain it. Keep missing-data opportunities distinct from ready ones and never claim catalog completeness.

Each card includes a simplified visual showing its distinguishing treatment, a business-facing title, exact product, benefit, exploration path, prerequisites/readiness, tradeoff and support source. Identify the recommended choice and why when justified. For example, compare individual Map nodes, real-distance contours and density-justified cluster composition rather than presenting Map, Donut and Timeline as if those were Map configuration choices. Missing coordinates mean “requires geocoding,” not a blank illustration or an unavailable Map. A static preview is an illustration; an interactive preview simulates the concept, not the ZoomCharts runtime. Neither verifies version compatibility, licensing, accessibility or actual report behavior.

Preview the defining difference: actual/reference overlap, conditional color rule, threshold, stacked components, selected source plus responding target, graph focus or map cluster expansion. For geographic previews use published geometry and projected coordinates; no invented country outlines. Reach circles must represent distance, not drive-time or guaranteed service coverage. Map category pies are cluster features and need category contributions. Native chart capability is not sufficient evidence of ZoomCharts support.

## Reusable renderer

The [catalog](../../assets/feature-cards/catalog.json) seeds discovery across all fourteen bundled Filter products. It records product scope, prerequisites, benefit, tradeoff, preview kind and local evidence paths. The helper outputs a self-contained HTML fragment with feature/basic toggles and a local shortlist, using illustrative data. It requires Python's standard library; no network, visual package, license or report is needed.

```text
python <skill>/scripts/render-feature-cards.py --visual combo --mode gallery --output <task-owned>/combo-cards.html
python <skill>/scripts/render-feature-cards.py --visual map --context <context.json> --output <task-owned>/map-cards.html
python <skill>/scripts/render-feature-cards.py --visual donut --list
```

Context JSON uses optional `question` (display text), `available_data` (verified concept tokens), `opportunities` (priority tags), and `features` (explicit catalog IDs). Example:

```json
{"question":"Where are stores missing their targets?","available_data":["categories","actual","target","coordinates","location_id"],"opportunities":["comparison","exceptions"]}
```

Omitted `available_data` means unknown; an empty list means no listed prerequisites confirmed. Tokens are semantic claims supplied after source/model inspection, not inferred from column names. Use `--list` to inspect IDs/tokens. The helper ranks inputs and tags, not business suitability. For report planning, pass explicit `features` for the actual unresolved alternatives; do not accept automatic catalog ranking as a reason to show options for every chart. Use `render-report-plan.py --stage options` with configuration groups when combining several decisions into one options-only preview; it does not need pages. A feature/basic toggle can illustrate two treatments within one card, but its actual difference must answer the pending decision. Optional `configurations` maps selected feature IDs to contextual `title`, `description`, `benefit`, `exploration`, `readiness_note`, `tradeoff` and boolean `recommended`; omitted fields retain catalog evidence. These overrides cannot change products, prerequisites or support sources. Missing tokens remain “Needs data”; a contextual note may explain enrichment. Do not include credentials or sensitive row data.

When an in-conversation visualization capability/skill is available, follow its current display contract and emit the generated fragment through that surface. Do not require its presence as a dependency of report authoring. If unavailable, show concise cards in text with existing preview assets where supported, or provide a requested local preview file; disclose the display limitation and continue planning. Never claim a gallery was shown merely because a file was generated.

The shortlist is a preference aid. It does not authorize model changes, publishing or licensing. Host state delivery is best-effort; confirm the selected IDs from actual context before relying on them. A no-response is not approval, but existing delegated authority still permits design choices. Renderer output is for conversation/task artifacts, not a report screenshot or native custom visual.

## Extend safely

For an unlisted feature, look up the selected product's full relevant documentation and exact metadata, then adapt an appropriate preview. An existing preview kind can illustrate several verified mechanisms, but a similar-looking thumbnail does not establish support. Add reusable catalog entries only during authorized skill maintenance. Preserve evidence level: documentation/schema coverage, independently observed runtime behavior and illustrative rendering are distinct. Pins require their own contract; bundled cards cover Filter products.

Validate generated output at narrow/normal widths, feature/basic actions, shortlist state, text/labels and numerical/geometry consistency. Respect reduced motion and keyboard controls; essential content must not depend on hover. Do not submit follow-up messages or make external changes when a card is shortlisted.
