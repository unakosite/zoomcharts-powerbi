# Exploration planning and feature opportunities

Use for broad planning, builds and meaningful redesigns. A narrow formatting fix does not require a new brief. For a new report, use this sequence: inspect source and supporting-data needs → present contextual configuration choices and a draft wireframe → receive design direction → prepare the locked brief → request Microsoft's build approval → build after approval. Keep the proposal in draft until its readiness gates pass. An already approved plan satisfies the design stage; honor explicit instructions to skip it and existing delegated design authority. Keep Microsoft lifecycle/approval requirements, without restarting discovery or adding approvals for individual cards.

Raw workbook/data entry is sufficient for conceptual planning: inspect grain, distributions and available facts; route subsequent model/DAX work to Microsoft's semantic-model skill. Do not build a model merely to make a first wireframe. Apply [proactive enrichment](data-preparation.md#proactive-visualization-enrichment) before treating absent supporting fields as unavailable features; external dependencies can remain clearly marked while the first proposal is prepared.

## First-proposal fast path

Inspect schema, grain, essential cardinalities/distributions and missing supporting fields. Compute a few small aggregates when they clarify chart choice; do not run exhaustive reconciliation, discover Desktop/CLI/model hosts, load build-only references or geocode merely to propose a layout. Resolve an uncertainty early only when it changes feasibility or meaning. Use the bundled dependency loader before trying spreadsheet libraries. Record assumptions and defer remaining build checks explicitly; this does not waive Microsoft's required checks before implementation.

Read this planning reference and the feature-card guidance, then only the selected product sections needed to establish a proposed configuration. Reuse `scripts/render-report-plan.py` with a task-owned JSON plan and the supplied example; do not write a bespoke preview application, renderer or test harness per report. A scoped edit to the reusable output is appropriate when an actual design need requires it. Measure time to the first useful proposal in experiments and record avoidable preparation work; do not promise an untested universal time limit.

## Lightweight wireframe and build contract

Produce the first reviewable proposal promptly. Default to an in-conversation page-switching preview with recognizable chart sketches: category/time labels, units, a few representative values and the defining proposed treatment. Use small real aggregates when inexpensive; otherwise label illustrative data. Reject empty hero rectangles, generic unlabeled marks and number-only panel substitutes. Keep short meaningful titles inside the canvas at conversation width; supporting descriptions may sit below it. If a geographic panel needs enrichment, show a clearly illustrative sourced map/configuration sketch with its prerequisite, rather than an empty map box. Do not simulate filtering, load full datasets, geocode, animate or build a working dashboard merely to obtain feedback.

Use one primary in-chat preview, with page switching and relevant configuration cards together. Follow the current conversation display contract and supported task-owned location, retaining the master in the user's delivery folder. Keep screenshots internal as validation evidence; display static fallbacks only if interactive delivery fails, the surface is unavailable or the user requests images. Do not routinely append duplicate screenshots, open a visible browser tab or launch a standalone preview page. A headless renderer may be used for internal review. Host-mandated surfaces take precedence; report a real limitation rather than promising control of host UI. File creation/local rendering does not prove conversation delivery. A reported unavailable preview requires repair or usable fallback before another approval request.

Generate from the [page-switching template](../../assets/wireframes/report-plan.html) and [example plan](../../assets/wireframes/example-plan.json):

```text
python -B <skill>/scripts/render-report-plan.py --plan <task-owned>/plan.json --output <task-owned>/proposal.html
```

The renderer validates panel data/geometry and composes populated chart sketches with the existing feature-card renderer into one offline HTML fragment. Replace example questions, labels, values and card context with the current proposal. It is not a ZoomCharts runtime or report screenshot. Sourced geography remains illustrative until actual coordinates are validated.

Choose canvas width/height before laying out pages, using the requested dimensions or the current report defaults. Use that exact coordinate system for both wireframe and report. Scale the preview uniformly with its aspect ratio intact; narrow screens must not reflow the approved desktop layout into different panel proportions. Mobile layout is a separate design. A later canvas change requires layout/fidelity review.

Before locking the brief, show a small tailored set of illustrated configuration cards, normally 3–5 when useful choices exist, unless the user explicitly skips them. Each includes the defining visual difference, exact product, benefit, exploration path, readiness/enrichment, tradeoff and a recommendation where justified. Compare configurations within the relevant product: for Map, individual nodes, factual reach contours, or category contributions on clusters when density warrants them. A product list, prose-only comparison or page-count question does not replace these cards. Do not force unsupported alternatives or a quota when fewer choices are meaningful. Users may give direction on the whole proposal; cards do not create a separate approval gate.

Record the confirmed design in the existing brief: canvas; page order and opening question; navigation/reset location and icon; KPI/panel proportions; products and visual treatments; category labels/legends/colors/images; meaningful hierarchy and opening temporal state; enrichment; interaction/reset baseline; delivery folder. Map each defining mock behavior to a supported runtime configuration and its acceptance check. Include source cardinalities and displayed distributions so sparse charts and missing members are caught before allocating space. Do not mistake a chart's product name for a defined drill path.

Carry this contract directly into native brief approval. Compare a representative saved page with the confirmed wireframe at the same proportions before replicating the design, then review every page/family. Solve rendering constraints while preserving the approved treatment; material substitutions or departures need agreement. Technical success does not waive design fidelity.

## Ready for approval

Check the proposal, not just the files, before calling it approval-ready:

| Gate | Required evidence |
|---|---|
| Configuration choices precede the locked brief | Illustrated cards show meaningful alternatives and their benefits, paths, readiness and tradeoffs, unless explicitly skipped. Product names alone fail. Record design direction or existing delegated authority. |
| Every preview page communicates its analysis | Render and inspect every page at conversation and expanded widths. Can a reviewer recognize each chart, what it compares, units and the defining configuration without reading a separate specification? Empty panels, unlabeled marks or number-only titles fail even if there is no overflow. Check card illustrations as well as clipping/overlap. Reuse the renderer; correct and recheck affected output only. |
| The proposal can be reviewed without duplication | One supported in-chat proposal is primary. Keep local-render evidence separate from conversation delivery. Show images only as a needed/requested fallback; do not claim user-visible receipt from local checks. Known delivery failure remains unresolved until repaired or usable fallback is provided. |

Preserve report aspect ratio and panel proportions while checking narrower displays; simplify preview labels or use an expandable view plus readable detail outside the canvas rather than shrinking a full dashboard into illegibility. Mobile report layout remains separate. JavaScript parsing, DOM stubs, bounding-box calculations and file hashes are supporting checks, not substitutes for rendered inspection or delivery. A screenshot being produced is not proof that its contents are readable.

Keep a failed or unverified gate explicit and the proposal in draft; do not ask for blind approval. If the renderer or conversation surface is unavailable, name the exact limit, supply the best reviewable alternative, and distinguish an explicitly accepted fallback from a passed interactive-preview check. Once the gates pass, reuse this design in the existing Microsoft approval workflow; no additional approval for each gate or chart is required.

## Design the investigation

Infer audience, recurring decisions, viewing context and business definitions from prompt/model/report. Ask only for material unknowns. For each page describe a short journey:

| Decision | Record in the existing brief |
|---|---|
| Opening question | What should users notice first? Choose a useful default period, cohort and level. |
| Source action | Which mark, category, country, range or relationship starts investigation? |
| Responding views | Which charts, KPIs and details filter? Which retain a benchmark/full-population context, and how is that clear? |
| Next detail | Which child level, entity or tooltip answers the next question? Avoid meaningless hierarchies. |
| Selection feedback | Use native selection, breadcrumbs, context titles or concise labels. Do not imply filtered totals remain global. |
| Recovery | Define report Reset, chart reset, back/drill-up, parameter state and cross-page scope separately. |

Example: regional sales versus target → select an underperforming region → product mix/customer details update → drill to cities → reset to all regions. Decide whether the target changes with selections or remains a global reference. Implement that behavior through model context and actual interaction settings, not captions alone. Do not make every visual filter every other visual by habit.

Use charts as filters when distributions add context. Retain search for long entity lists and precise range/date controls. Preserve intentional disabled targets and distinguish filtering, highlighting, drill, zoom and graph expansion.

## Find useful opportunities

Inspect fields and distributions before recommendations. Broad new-report proposals require illustrated [configuration cards](feature-cards.md) unless explicitly skipped; tiny edits do not require a gallery. For “what can chart X do?”, offer broader grouped coverage. With unknown data, label possibilities/prerequisites. Delegated design authority lets the agent recommend a configuration; cards are not individual approvals.

| Evidence | Evaluate | Guardrail |
|---|---|---|
| Actual + target | Same-unit comparison, attainment or variance | Match grain/period/cohort; missing target is not zero. |
| Business boundary | Threshold/reference line, region or conditional style | Authorized benchmark, direction and units. |
| Useful hierarchy | Drill/path exploration | Stable identities, correct parents, useful children. |
| Dates | Temporal units, range selection and cross-filtering | Flow/stock/ratio semantics survive aggregation. |
| Category contributions | Stack, composition, pie-on-cluster | Additive values or recomputed ratios; no double counting. |
| Links/locations | Graph focus, Network paths, map reach/cluster/shapes | Actual product contract and geography. |
| Several useful views | Local measure/dimension selector | Check each binding, units, legend and reset state. |

For each opportunity explain benefit, readiness, tradeoff and exact product. Use [data recipes](data-preparation.md) for gaps. Resolve support from guide and target-version metadata; the [catalog](../../assets/feature-cards/catalog.json) is a discovery seed, not an exhaustive support matrix. Do not force features, chart diversity or density quotas.

## Validate the experience

Use shared correction and authorized lifecycle workflows. Check relevant states:

- Opening state answers the question; labels/controls work at intended viewing size.
- Representative selection updates intended targets and preserves deliberate reference views; reconcile totals independently.
- Meaningful drill/detail, required multi-selection, empty results, genuine zeros and missing references remain understandable.
- Current scope is apparent and users can return/reset. Reset does not silently change unrelated parameters/pages.
- Meaning is available beyond color/hover. Inspect alt text, tab order, native keyboard selection/focus, contrast and touch targets where supported. Do not infer custom-visual accessibility from native Power BI support. Provide a purposeful accessible detail alternative where needed and report tested limits.
- Observe initial load, selection, drill and reset on representative volume. Record material delays, data reduction/truncation and loading states. Optimize grain/queries/density without hiding members or changing semantics. Numeric performance targets come from the brief, not an invented universal SLA.
- Check requested delivery context: Desktop, service, mobile and static exports are distinct. Static delivery needs context for interactive-only cues.

Run only relevant authorized checks. Report configured, model-tested, rendered and interaction-tested outcomes separately. Missing UI permission does not authorize simulated passes. Handoff should explain a useful report journey, not implementation internals.
