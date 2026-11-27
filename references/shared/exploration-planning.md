# Exploration planning and feature opportunities

Use for broad planning, builds and meaningful redesigns. A narrow formatting fix does not require a new brief. Keep Microsoft's report lifecycle and existing approval requirements; add these decisions to its brief instead of creating another artifact or gate.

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

Inspect fields and distributions before recommendations. During broad planning normally show 3–5 [feature cards](feature-cards.md) tailored to the question. Skip unsolicited galleries for tiny edits. For “what can chart X do?”, offer broader grouped coverage. With unknown data, label possibilities/prerequisites. Delegated design authority lets the agent choose; cards are not mandatory approvals.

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
