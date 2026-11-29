# Run 7 skill improvements

Updated the maintained ZoomCharts repository at the user's request, preserving the official Microsoft skills and the existing lifecycle skill. Source and installed allowlisted content matched before editing (203 files); the repository initially had no uncommitted changes. No report files, Git history, publishing, credentials or manufacturer metadata were changed.

## Decisions and scope

The 35 proposed improvements were reconciled against existing guidance rather than copied into a second checklist. The run's source data, addresses, responses and report artifacts remain outside this repository.

| Proposed items | Disposition |
|---|---|
| 1–3: introduction, natural dialogue, first-attempt option delivery | Strengthened SKILL.md and planning/card references: connected report paragraph, contextual chart alternatives and preference question; current host display contract before first delivery, separate master/presentation paths when needed, observed delivery versus local rendering. Existing fallback and build-approval rules retained. |
| 4: selected-feature trace | Existing proposal contract already maps actual visual IDs, roles/settings and selected features. Reinforced independent styling and rendered navigation/Reset checks. |
| 5–6,11: individual style checks, rounded bars, migrated overrides | Retained the existing 8px default. The experiment's later square-corner adjustment is not evidence to replace it. Added normalized bound-slot radius to the resolver where declared, alongside direct slot radius; TimeSeries retains its own direct-only contract. Added a precedence/migration regression, plus separate gradient/rounding acceptance and contradictory-evidence diagnosis. No claim that a static fix proves live rendering. |
| 7: integrated slicers | Preferred canvas/header integration in light layouts, retaining readable boundaries/focus and reference/contrast exceptions. Wireframe slicer rectangles now have no separate fill; browser regression checks this. |
| 8–10: complete small sets, map labels, navigation/Reset | Existing compact-sizing and readability checks retained. Added concrete opening-map/contour occlusion distinctions and saved-size control review; no run-specific bar sizes or category thresholds promoted. |
| 12,22: native/theme properties and exact schemas | Require exact declared-schema coverage before first Desktop load; retain publication-gap warnings. Native/theme property lookup stays in Microsoft CLI/reference ownership. No Microsoft files or schemas modified. |
| 13–14,17,23–24: parsing, populated enrichment, naming, pending state, refresh readback | Added format-specific explicit numeric/date parsing examples, nonempty-coordinate checks, reserved-name fallback, pending-query backup/reconciliation and changed-source readback. Existing modeling ownership, type inspection and state preservation retained; examples are not universal parsers or permission to discard state. |
| 15–16: workbook dimensions and grain | Existing streaming/dimension recovery, source-summary reconciliation, weighted ratios and denominator semantics retained. They already address the observed cases. |
| 18–21: enrichment authorization, provenance, nulls, tile dependency | Existing specific disclosure authorization, cache/fallback provenance, uncertainty and geographic semantics retained. Added populated-coordinate/null-map filtering and stopping unchanged refused tile requests. No new provider authorization or fabricated coordinates. |
| 25–28: settled renders, evidence levels, versions, licensing | Existing separate structural/model/render/interaction gates and bounded readiness retained. Added per-instance version discrepancies and limits of GUIDs/last-version markers. Local rendering does not establish distribution entitlement. |
| 29–32: UTF-8, JSON case, host visibility, lifecycle/capture | Existing UTF-8 and case-preserving JSON rules retained. Explicitly route scoped host discovery, exact-report recovery and completion/reset/noncapturing verification to the user's lifecycle workflow. No duplicated Desktop implementation or new permission gates. |
| 33–35: current status, historical generators, maintenance scope | Existing stable events/current status and evidence distinctions retained; added historical-versus-repeatable generator guidance. Maintained-source-first edits and content-only conflict-checked sync follow the standing maintenance workflow. |

Added nine behavioral maintenance scenarios covering the new decisions. These are instruction-review cases, not claims of an independent agent run or new live report tests.

## Validation

- Official skill-creator validation passed with the existing isolated PyYAML dependency; no dependency install or validator modification.
- The first full Python pass exposed an overly broad new test assumption: TimeSeries does not declare seriesDefault. Corrected the fixture to cover normalized products and explicitly verify the TimeSeries direct-only contract; the resolver already guards unsupported normalized groups. The affected styling suite then passed all 36 tests.
- All 14 presets and 40 conditional styling scenarios passed. Separate mixed-validator suite: 24 tests passed. Node exact-schema suite: 28 tests passed.
- Headless Edge: 12 option/wireframe cases passed across 320/736/1024px and light/dark modes, including mocked selection success/failure/unavailable handling, navigation, Reset and integrated slicer surfaces. Updated slicer appearance visually inspected at 1024px light and 736px dark. These checks do not verify actual conversational message delivery or ZoomCharts/Power BI rendering.
- Changed Markdown relative file links resolved; Git whitespace checks passed. Generated test artifacts stay outside installable skill content.
- Final full Python suite: 246 tests passed. Official skill-creator validation passed on both maintained and installed copies. No new live Power BI or actual conversation-delivery test was performed in this skill-only update.

## Sync scope

Copy only changed SKILL.md, agents/, assets/, references/ and scripts/ content. Exclude .git, repository documentation, AGENTS.md, BASELINE.json, maintenance helpers/review notes and caches. Compare installed hashes against the captured pre-sync baseline immediately before copying; stop on conflicting edits, then compare the complete allowlisted copies afterward. Leave everything uncommitted for user review.

Completed: 13 changed skill files copied, with zero pre-sync conflicts. All 203 allowlisted source/installed files match by SHA-256. Repository-only review notes and the preview test runner were excluded. The 101 official Microsoft plugin skill files checked around validation/sync retained identical hashes; no Microsoft file was edited. Git changes remain uncommitted; no commit, push, tag or release command was run.
