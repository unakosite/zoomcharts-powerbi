# Exploration planning and feature opportunities

Use for broad planning, builds and meaningful redesigns. A narrow formatting fix does not require a new brief. For a new report, use this sequence: inspect source and supporting-data needs → present wireframe plus useful ZoomCharts configurations → confirm wireframe → carry the confirmed design into the Microsoft report brief approval → build. An already approved plan satisfies the design stage; honor explicit instructions to skip it. Keep Microsoft lifecycle/approval requirements, without restarting discovery or adding approvals for individual cards.

Raw workbook/data entry is sufficient for conceptual planning: inspect grain, distributions and available facts; route subsequent model/DAX work to Microsoft's semantic-model skill. Do not build a model merely to make a first wireframe. Apply [proactive enrichment](data-preparation.md#proactive-visualization-enrichment) before treating absent supporting fields as unavailable features; external dependencies can remain clearly marked while the first proposal is prepared.

## Lightweight wireframe and build contract

Produce the first reviewable proposal promptly after the minimum source inspection needed to avoid misleading choices. Default to an in-conversation interactive preview whose interaction switches report pages; static chart representations are sufficient. Do not implement simulated filtering, full datasets, geocoding results, animations or a working dashboard merely to obtain layout feedback. Add those only when requested or necessary to resolve a design question. Use the current conversation-visualization display contract when available; an image or file link alone does not satisfy a requested in-chat wireframe. If that surface is unavailable, state the limitation and provide the best supported alternative.

Copy/adapt the [page-switching template](../../assets/wireframes/report-plan.html) into task-owned output. It is illustrative, has no external dependencies and accepts page/panel geometry and chart-option descriptions in its plan object. Replace its generic example content with the current plan. It is not a ZoomCharts runtime or a report screenshot.

Choose canvas width/height before laying out pages, using the requested dimensions or the current report defaults. Use that exact coordinate system for both wireframe and report. Scale the preview uniformly with its aspect ratio intact; narrow screens must not reflow the approved desktop layout into different panel proportions. Mobile layout is a separate design. A later canvas change requires layout/fidelity review.

Alongside the wireframe, present a small tailored set of chart configurations, normally 3–5 when supported by the data. Explain exact product, business benefit, planned drill/selection path, prerequisites/enrichment and tradeoff. They can be concise static previews; a functional feature gallery is not required. Distinguish ready, enrichable and genuinely blocked options. Do not force a quota where fewer relevant options exist.

Record the confirmed design in the existing brief: canvas; page order and opening question; navigation/reset location and icon; KPI/panel proportions; products and visual treatments; category labels/legends/colors/images; meaningful hierarchy and opening temporal state; enrichment; interaction/reset baseline; delivery folder. Map each defining mock behavior to a supported runtime configuration and its acceptance check. Include source cardinalities and displayed distributions so sparse charts and missing members are caught before allocating space. Do not mistake a chart's product name for a defined drill path.

Carry this contract directly into native brief approval. Compare a representative saved page with the confirmed wireframe at the same proportions before replicating the design, then review every page/family. Solve rendering constraints while preserving the approved treatment; material substitutions or departures need agreement. Technical success does not waive design fidelity.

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

Inspect fields and distributions before recommendations. Include contextual configurations in every new-report planning presentation; [feature cards](feature-cards.md) are one way to explain them. Skip unsolicited galleries for tiny edits. For “what can chart X do?”, offer broader grouped coverage. With unknown data, label possibilities/prerequisites. Delegated design authority lets the agent choose; cards are not mandatory approvals.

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
