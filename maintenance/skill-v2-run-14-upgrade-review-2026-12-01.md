# Run 14 priority improvements — 2026-12-01

## Scope

Updated the maintained ZoomCharts skill first, validated it, then synced skill content to the installed copy. No report, semantic model, experiment log, Microsoft plugin, Git history or published artifact was changed. Changes remain uncommitted.

## Implemented priorities and examples

- Ask one chart configuration decision at a time, including separate charts within the same planning stage. Example: decide Combo configuration, wait for the answer, then ask about Map. Multiple alternatives to the same decision are allowed; explicit requests for a broad gallery remain supported.
- Calculate conditional preview colors from actual versus reference values, rather than row positions. Actual below target receives the accent; equality counts as meeting target. Custom conditional rows require reference values. Include actual/target descriptions and a visible rule legend.
- Review external breathing space between Reset, slicer containers and KPI surfaces. Added a targeted geometry warning with an optional clearance override. Container bounds cannot prove rendered clearance around labels, dropdowns or slider handles; rendered review is still required.
- Document scoped native supporting-card examples for pixel-based rounded corners, divide-before-FORMAT display units, compact responsive progress tracks, and distinguishing zero qualifying entities from an undefined eligible population.
- Extend regression scenarios and tests without adding blanket per-report approval gates.

The native recipes describe observed Desktop 2.160.1151.0 behavior and require current metadata and rendered validation for other hosts. They are not universal dimensions or ZoomCharts property recipes. No new native Desktop test was performed during this skill update.

## Validation

- Maintained source: all 280 Python tests passed.
- Browser previews: 36 cases passed across columns and horizontal bars, three row permutations, three viewport widths and two themes. Checked below-target, above-target, equal and zero/zero values, rule descriptions, legend, horizontal overflow and browser errors. Inspected two synthetic screenshots.
- Installed copy: all 43 focused feature-card, report-plan and design-fidelity tests passed after sync.
- Standard skill validation passed for both copies; changed documentation links and Git whitespace checks passed.
- Before editing, all 219 existing skill-content files matched. Before copying, verified changed targets against the clean source baseline and unchanged files against source. After sync, all 220 permitted skill-content files were byte-identical.
- Synced only 15 changed skill-content files. Repository-only maintenance files, Git data, caches and root documentation were excluded.
- Read-only report review detected Reset/slicer crowding on all three pages. It did not establish rendered clearance around all native control chrome. No report fix was attempted.
- Protected report/model source aggregate SHA-256 remained unchanged: `B6CD6A878E351682FF8CE2068F39B7C813634CB8D263E5E905FDA30B001556DA`. The comparison excludes `.pbi` caches.

Browser evidence was generated from synthetic fixtures under the local temporary directory `zoomcharts-run14-priorities-c7502df8-ee8f-420d-a120-a262a9f16fd8`. The browser regression runner is `maintenance/test-run14-priorities.cjs`; it is not installed with the skill.
