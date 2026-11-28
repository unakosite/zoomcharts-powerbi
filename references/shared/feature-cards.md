# Feature discovery and preview cards

Use when planning a broad report, recommending enhancements, or answering “show me what chart X can do.” Relevant chart configuration options are a required part of new-report planning; these cards are an optional presentation mechanism. Static options alongside the [lightweight wireframe](exploration-planning.md#lightweight-wireframe-and-build-contract) are sufficient. Do not build a functional gallery by default, insert a gallery into every small edit or require users to select cards before delegated work can continue. Honor the planning sequence and base report approval boundaries.

## Select and explain

During planning choose 3–5 opportunities from the real question/data; do not always choose the first catalog entries. For an explicit chart-capability request show broader coverage grouped by comparisons, context, exploration and presentation, with more on request. Keep missing-data opportunities distinct from ready ones. Never claim the gallery exhausts the product's features.

Each card includes a simplified visual, a business-facing feature title, what it does, contextual benefit, prerequisites/readiness, a tradeoff and support source. A static preview is an illustration; an interactive preview simulates the concept, not the ZoomCharts runtime. Neither verifies version compatibility, licensing, accessibility or actual report behavior. Do not invent documentation or change unsupported features into asserted capabilities.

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

Omitted `available_data` means unknown; an empty list means no listed prerequisites confirmed. Tokens are semantic claims supplied after model inspection, not inferred from column names. Use `--list` to inspect valid IDs/tokens. The helper ranks ready features and matching opportunity tags; it cannot infer business grain, usefulness or compatibility. Review its choices, and pass explicit `features` for deliberate selection. Missing tokens become “Needs data”; unknown readiness becomes “Check data.” Real field names, units and question-specific benefits can be adapted in the generated task-owned fragment without editing shared catalog assets. Do not insert credentials or sensitive row data.

When an in-conversation visualization capability/skill is available, follow its current display contract and emit the generated fragment through that surface. Do not require its presence as a dependency of report authoring. If unavailable, show concise cards in text with existing preview assets where supported, or provide a requested local preview file; disclose the display limitation and continue planning. Never claim a gallery was shown merely because a file was generated.

The shortlist is a preference aid. It does not authorize model changes, publishing or licensing. Host state delivery is best-effort; confirm the selected IDs from actual context before relying on them. A no-response is not approval, but existing delegated authority still permits design choices. Renderer output is for conversation/task artifacts, not a report screenshot or native custom visual.

## Extend safely

For an unlisted feature, look up the selected product's full relevant documentation and exact metadata, then adapt an appropriate preview. An existing preview kind can illustrate several verified mechanisms, but a similar-looking thumbnail does not establish support. Add reusable catalog entries only during authorized skill maintenance. Preserve evidence level: documentation/schema coverage, independently observed runtime behavior and illustrative rendering are distinct. Pins require their own contract; bundled cards cover Filter products.

Validate generated output at narrow/normal widths, feature/basic actions, shortlist state, text/labels and numerical/geometry consistency. Respect reduced motion and keyboard controls; essential content must not depend on hover. Do not submit follow-up messages or make external changes when a card is shortlisted.
