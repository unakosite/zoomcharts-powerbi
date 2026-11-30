# Run 13 skill update review — 2026-11-30

Scope: apply the approved 42-item update list to the maintained ZoomCharts skill, validate it, and sync installed skill content. Leave Git changes uncommitted. The sales report, its experiment log, the personal Desktop skill and Microsoft skills were not edited. Historical experiment interpretations are superseded in reusable guidance here rather than rewriting the report's records.

## Baseline and preservation

The repository already contained 15 modified tracked files plus four untracked maintenance/skill files from prior work. All 218 installable files matched the installed copy at the initial comparison; no installed-only content or divergent edits required reconciliation. Existing changes were retained. The initial snapshots and validation output are in the task-owned sibling `.skill-validation-run13` and temporary validation directory, outside installed content. Imported/mixed line endings were preserved for unchanged lines; Git whitespace validation used `cr-at-eol` because `.gitattributes` deliberately preserves bytes (`* -text`).

## Coverage of the approved update list

| Items | Change and ownership |
|---|---|
| 1–9: reference interpretation and functional choices | Entry point, required behavior, exploration planning and feature-card guidance explicitly separate styling from analytical selections. A screenshot is not an options-skip reason. Proactively evaluate useful actual/target, Map and Scatter enhancements, illustrate verified alternatives before wireframe, and retain explicit choices/skips/delegation. Feature catalog omissions do not establish lack of product support. |
| 10–12: richer KPI composition | New `references/shared/reference-fidelity.md` gives a fictional value/context/achievement/progress/target/variance example, supported native-component implementation sequence, coherent filter context and missing/over-target review. It rejects substituting a number-plus-underline. Planning must communicate the richer hierarchy; no unimplemented renderer field is promised. |
| 13–14: stack rounding | Combo, Combo Bar and Timeline stacked preset profiles now set `stacks.columnStackRadius=8`, global/direct series radius zero and bound normalized series radius zero. Resolver no longer overwrites stack radii with ordinary 8px series rounding. Standard unstacked behavior remains unchanged. Line/TimeSeries/Waterfall do not acquire unsupported stack controls. |
| 15–17: Reset and reference fidelity | Concrete native-control composition/diagnosis recipe, balanced combined-group acceptance and representative-before-replication review. Native acceptance remains separate from balanced SVG previews. No universal margin values or live Power BI fixes claimed. |
| 18–22: model/source preflight | Route existing collision preflight before first host load, quote percent-bearing M identifiers, reconcile key rows, target overlap/grain, denominators, profit/returns/shipping, units and all requested months independently. Keep reference/sketch figures separate and retain source negative values. No new M parser or business thresholds invented. |
| 23–29: authoring | Native table conversion reconciles roles/active state/sorts and visible detail. Input helper now reports inactive `tableEx` Values projections as a read-only warning. Navigation is checked early with a faithful supported fallback. Small-set sizing requires effective-host evidence; labels/totals are separate controls. Exact metadata, case-preserving units, no internal state generation and protection of Desktop-saved/stale-model corrections are explicit. |
| 30–36: runtime/lifecycle | Settled affected-page renders, separate evidence levels and authorized interaction checks remain mandatory. Exact-title mismatches stop unsafe input. New-launch UI readiness is established before a premature CLI check where possible; official terminal errors still stop that Desktop sequence. No polling/retry exception or Microsoft plugin alteration added. Warm unsaved review cannot satisfy saved/reopened authoring acceptance. Schema provenance/warnings and capture cleanup remain intact. |
| 37–39: experiment records | One current status, chronological history, explicit supersession of “reference supplied treatments/options skipped,” and observation/hypothesis/attempt/result separation. User “do not update yet” remains binding. No report log was modified by this maintenance task. |
| 40–42: regression/ownership/sync | Realistic reference/functionality, KPI, stack, Reset, table, small-category, loading and lifecycle benchmarks added. Focused executable regressions test resolved corner controls and malformed table projections without mutation. Provider/CLI/environment problems retain their actual owners. Only validated skill content is synced; no commit, tag, push or publication. |

## Validation

- Standard skill-creator validation passed for repository and installed copy using the existing PyYAML dependency; no installation required.
- Complete Python suite: **276 tests passed**. The schema-recovery negative case prints its expected argparse rejection for an existing output directory; the suite passes.
- Standalone visual validator suite: **24 tests passed**.
- Node schema suite: **28 tests passed**, zero skipped. It used official installed read-only CLI/schema dependencies under the authorized host surface.
- Preset validator: **passed** across all fourteen products and their resolved scenarios. New stack tests cover categorical splits and multiple measures, direct and normalized radius precedence, unchanged standard radius, schema validity and input immutability.
- Focused source suites: **37 preset-styling tests** and **five build-input tests** passed. The same **42 focused tests passed against the installed copy** after syncing.
- Relative Markdown links in changed references resolve. Git whitespace checks pass with CRLF recognized as line endings.
- Independent read-only planning evaluation correctly offered useful configurations for a styling-only reference, preserved explicit same-functionality selections, retained rich KPI obligations and kept model/render/interaction evidence separate. It identified two conflicting older passages: instructional subtitles and optional category images. Both were aligned with the authoritative annotation/category-option contracts. No synthetic evaluation built a report or exercised Power BI.

## Synchronization and limits

The guarded copy verified that the installed baseline had not changed concurrently, then copied **23 changed/new skill files**. All **219 installable source/installed file hashes match**. Root maintenance helpers/reviews, `.git`, repository README/AGENTS, baseline records and generated caches were excluded. No files were removed from the installed copy and no unrelated edits were overwritten.

Hash checks verified **319 protected report/Microsoft files unchanged**. Git changes remain unstaged/uncommitted, including prior work. No publishing or background watcher was introduced.

This validates skill structure, executable helpers and instruction behavior. It does not claim that the existing report's KPI cards, Reset, stacked marks or discount viewport are fixed: the user expressly excluded report edits. Native controls and stack marks still require saved-render/interaction verification when the report task is resumed. The compact-bar 30px attempt remains unresolved evidence rather than a promoted recipe; license entitlement and host visual versions remain separate checks.
