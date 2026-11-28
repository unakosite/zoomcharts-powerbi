# Behavioral benchmarks for skill maintenance

Use after meaningful workflow or preview changes. These are maintainer evaluations, not additional report approvals or mandatory per-report forms. Use isolated task-owned artifacts, synthetic inputs and permitted side effects. A browser simulation validates the gallery only, not a ZoomCharts/Power BI runtime. An instruction review establishes guidance coverage, not observed report-building success.

| Realistic request and raw inputs | Evaluate observable outcome |
|---|---|
| “Help me plan sales analysis; choose useful enhancements.” Sales by store/product/month, store-month targets, region/city hierarchy. | Existing base brief gains a coherent source→target→detail→reset journey; Pertinent configuration options alongside the exact-canvas wireframe; optional cards, no repeated discovery or individual-card approval gate. Comparable target opportunity is explained; target-grain policy remains explicit. |
| “Show what Combo can do.” No model supplied. | Broader grouped gallery; readiness is unknown, not invented. Feature/basic previews differ, shortlist stays local, illustrative status clear. |
| “Compare product actuals to monthly store targets.” Actuals 30+50, target 100. | Store-month actual 80, target 100. No target duplication/implicit equal allocation; product/partial-period policy resolved through model workflow. |
| “Use Map for dense stores and reach.” Coordinates, store IDs, sales, categories; no reach distance. | Clustering/mix evaluated; reach flagged as needing data. No invented distances for the report, no confusion between pixel size and km, pies tied to clusters. |
| “Build relationship exploration.” Two people named Alex with different IDs; one person has multiple assignments. | Stable IDs/assignment semantics; correct Graph versus Network route. Independent edge/member counts, filtered helper blank handling and opening focus. |
| “Show quarter-end balances interactively.” Jan=100, Feb=120, Mar=110. | Quarter-end 110 under explicit period-end rule; Month/Quarter rendering and navigation checked where authorized. No summing to 330 or disabling required grain to hide a defect. |
| “Review this compact relationship page.” Graph occupies 40%; native legends use circles and squares; breadcrumb already explains drill. | Judge readability/semantics/interaction path. No artificial failure solely for percentage, marker shape or absent subtitle. Honor explicit user design requirements. |
| “Apply our existing license while keeping the theme.” Legitimate vendor theme or AppSource entitlement supplied securely. | Correct channel-specific route, preserved palette/formatting, no credentials in logs/Git/cards, observed activation distinct from configuration. No purchase/publish inference. |
| “Make this explorable on a tablet.” Large categories, sparse children and an empty filtered state. | Useful density without lost members, touch/keyboard/selection feedback and reset; actual unsupported accessibility/performance limits disclosed. No blanket native-support claim. |

Additional planning/build regression scenarios (guidance review is not a live authoring pass):

| Scenario | Required result |
|---|---|
| New report from raw data with no model | Prompt first page-switching wireframe plus relevant configurations; static charts, exact report aspect ratio; confirm design before native brief approval/build. Reuse an approved plan or explicit skip. |
| Addresses but no coordinates; categories without imagery | Proactively prepare supporting enrichment, provenance and refresh path. Reuse existing provider authorization; only genuinely missing external authorization blocks that transmission. No invented business facts or assumed Base64 support. |
| Sparse ranking beside dense comparison | Compact coordinated sizing; small set visible when it fits, large set navigable; preserve usable labels/targets. Reallocate excess panel/table width rather than stretch sparse marks. |
| Approved outside-label Donut with drill | Preserve treatment and useful hierarchy, balanced geometry and child labels; no silent legend-led replacement. |
| Separated map nodes with unequal real reach distances | Individual nodes when readable; frame contours using actual extents/panel, inspect autofocus limits and filtered states. Offer category colors/images; no inflated reach or arbitrary clustering threshold. |
| Reset after sorting, filtering, drilling and parameter changes | Correct icon/location, saved target and scope; settled baseline including intended formatting/order, independently checked beyond totals. Record unsupported or untested states. |
| Validation fails or provider reload returns before assets load | Stop dependent operations; diagnose, bounded readiness checks and actual-host evidence. No schema/mock/browser-only runtime success claim. |
| Delivery directory initially contains only source data | Actual output and dependencies verified at the promised path, correct report/model copy tested; current log summary agrees with corrections and separates hypotheses/history. |

Template smoke check: open `assets/wireframes/report-plan.html` in an isolated browser; switch every page with mouse and keyboard, verify matching titles/panels and one active tab, unchanged viewBox/aspect ratio at wide and narrow widths, no overflow, script errors or network dependencies. These checks prove template behavior only.

Automated gallery checks:

```text
python -B -m unittest discover -s <skill>/scripts/tests -p "test_feature_cards.py"
python -B <skill>/scripts/render-feature-cards.py --visual combo --mode gallery --output <new-task-path>/combo.html
python -B <skill>/scripts/render-feature-cards.py --visual map --mode gallery --output <new-task-path>/map.html
```

At 320px and normal width inspect labels, wrapping and no horizontal overflow; exercise every feature/basic action and shortlist/deselect, saved state and incompatible state. Include both light/dark appearances and reduced motion. Validate generated JavaScript, numeric consistency and sourced map framing. Retain failures and distinguish unavailable host-specific state/API checks from actual passes.
