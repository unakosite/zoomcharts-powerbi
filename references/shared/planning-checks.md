# Decision and sketch preflight

Use the existing task-owned plan, not a second user questionnaire. Before generating a wireframe, run:

```text
python -B <skill>/scripts/render-report-plan.py --plan <task-owned>/plan.json --check
python -B <skill>/scripts/review-design.py --plan <task-owned>/plan.json
```

Both helpers check the declared decision reviews and sketch requirements. The renderer also validates data and geometry. Errors block generation; fallback warnings name exactly what the preview cannot show. These checks do not prove thoughtful consideration, actual conversation evidence, rendered readability or successful presentation. Continue the existing visual inspection and delivery workflow.

Also apply [design decisions and outcome review](design-decisions.md). The design
helper flags candidate comparisons, sparse analytical pages across labels, and
disproportionate tables/plots. Inspect and disposition those concerns before
presenting the layout; a successful command or a reason string does not close
them. Optional comparison and coverage records document the actual decision and
scope without claiming to render a feature or verify its evidence.

## Review each ZoomCharts visual

Add a compact `configuration_review` to each proposed ZoomCharts panel. Analytical panels are treated as ZoomCharts unless `product` begins with `Native`; `visual` explicitly identifies a ZoomCharts product when using a supporting sketch such as a table fallback. Keep real selections separate from optional enhancements.

```json
{
  "id": "team-mix",
  "configuration_review": {
    "status": "supplied",
    "settled": ["Team to salesperson Donut drill"],
    "considered": ["Target indicators could add attainment context; no target comparison treatment has been chosen yet"],
    "evidence": "User explicitly requested the team-to-salesperson drill",
    "pending": ["Whether to add target indicators"]
  }
}
```

This example deliberately fails preflight because a meaningful choice remains. Present the relevant illustrated alternatives and wait for direction before layout. After the answer, record the actual selection and conversation reference, set `status` to `selected`, and clear `pending`. Do not fill these fields with fictional approvals to pass a check.

Statuses are `supplied`, `selected`, `no_choice`, `delegated`, `skipped` and `unresolved`. Every review needs specific `evidence`. Except for an explicit skip, include relevant alternatives in `considered`, explaining their benefit or why they add no useful distinction. `no_choice` needs an inspected data/capability reason; a detailed prompt alone is insufficient. Supplied/selected statuses also need nonempty `settled` selections. Any pending decision or `unresolved` status blocks layout.

Honor explicit user instructions without reopening decisions. A panel-level `skipped` status records a scoped planning skip. For a report-wide instruction, `planning_override:{"mode":"skip","evidence":"actual explicit user instruction or conversation reference"}` bypasses decision reviews, but never sketch/data checks. `mode:"delegated"` records design authority while retaining per-visual internal reviews; make and document useful decisions without asking unnecessary questions. Neither override waives Microsoft's separate build-approval boundary. Sample plans contain illustrative reviews, not evidence of approval for a real task.

## Represent the selected design

Use supported sketch inputs, not invented switches. Unrecognized panel settings and unsupported `treatment` values are errors with a page/panel identity. Put runtime-only descriptions in `description`; do not imply those descriptions are drawn. A product name or feature declaration alone does not establish a faithful sketch.

Declare defining mechanisms in `sketch_requirements`. The checker currently recognizes:

| Requirement | Supported sketch mechanism |
|---|---|
| `multiple-series` | `kind:"cartesian"` with at least two explicit series |
| `secondary-axis` | A cartesian series assigned to the labeled secondary axis |
| `hierarchy-cue` | Ordered nonempty `hierarchy` level names, drawn as a breadcrumb cue |
| `signed-values` | Cartesian series or `kind:"bar", treatment:"diverging"` |
| `reference-overlap` | Time/bar overlap with explicit comparison and reference values |

Other requirements are not automatically supported. Name their unrepresented parts in an explicit fallback or use an appropriate supported presentation outside this renderer. Hierarchy cues do not simulate drilling; a static sketch does not establish runtime capability. Preserve genuine dates/order and the existing sourced-geography rules.

For a general multi-series comparison use labeled `data` rows, explicit series fields, and axes with units:

```json
{
  "kind": "cartesian",
  "sketch_requirements": ["multiple-series", "secondary-axis", "hierarchy-cue"],
  "hierarchy": ["Category", "Subcategory", "Product"],
  "series": [
    {"name":"Actual", "field":"actual", "type":"column", "axis":"primary"},
    {"name":"Plan", "field":"plan", "type":"column", "axis":"primary"},
    {"name":"Rate", "field":"rate", "type":"line", "axis":"secondary"}
  ],
  "axes": {
    "primary":{"title":"Amount", "number_format":{"scale":1000,"suffix":"k"}},
    "secondary":{"title":"Rate %", "number_format":{"scale":0.01,"suffix":"%"}}
  },
  "data":[{"label":"Example category", "actual":1200, "plan":1400, "rate":0.24}]
}
```

Add normal panel identity, title/product/unit, geometry and decision-review fields. Series support `line`, `column` and `area`, each assigned to `primary` or `secondary`. Every field must exist as a finite number in every row. At least one series uses the primary axis; each used axis has a title with units and an optional number format. Same-axis series must have comparable units. No stacking, arbitrary series switches or automatic missing-value interpolation is implied. See the [complete comparison example](../../assets/wireframes/example-comparison-plan.json).

## Disclose limitations and fallbacks

If the renderer cannot depict a defining requirement, choose a useful supported sketch, retain the original product identity, and declare the exact omission:

```json
{
  "sketch_requirements":["map-boundary-drill"],
  "fallback":{
    "reason":"The bundled sketch cannot depict this geographic interaction",
    "description":"Table summarizes the intended levels; boundary drilling is not shown",
    "unrepresented":["map-boundary-drill"]
  }
}
```

The preview visibly labels the panel as a fallback and states its reason and omissions below the canvas; the command emits a warning. A fallback does not authorize changing the real report or prove that its requested feature is available. Resolve material changes with the user under the existing approval workflow. Do not retain unsupported drawing settings and suppress their errors with a fallback declaration.

Wrapped text uses measured widths. If the supplied panel cannot fit its rows, axes, KPI text or category labels, the preview marks `data-layout-error` and names the limitation. Inspect the render at the intended size, enlarge/recompose the affected panel, or explicitly disclose a suitable fallback. Do not shrink essential text, silently remove data, replace source values with generic marks, or treat a preflight pass as visual acceptance. Narrow displays preserve the chart structure; use an expandable view with readable supporting detail when the full canvas cannot be read.
