# Run 12 skill update — 30 November 2026

Scope: apply the user's review and experiment findings to the maintained ZoomCharts skill, validate affected behavior and sync installable content. Preserve the report, Microsoft skills, Git history and unrelated edits. Leave changes uncommitted. No Power BI or native Computer Use session is needed for this maintenance.

## Changes

1. Full wireframes are grayscale, including images and supplied member colors. They settle layout, structure and exploration; semantic color intent remains in the brief. Actual colors are assigned/refined during report creation and checked in saved renders. Explicit brand requirements and user exceptions remain authoritative. Feature option cards can illustrate color mechanisms without locking the report palette.
2. Necessary explanations use accessible info buttons or a consistent footer. Redundant date notes and scattered canvas commentary are excluded; essential labels, units, legends and native breadcrumbs remain beside their visuals. The renderer routes legacy subtitles into keyboard-accessible info controls and displays selected explanations below the canvas. Page-specific footer notes take precedence without losing applicable Map attribution.
3. Creation-stage color checks distinguish semantic consistency, category/series identity, gradients, rank shades, contrast and actual legend agreement. DAX hex values and grayscale approval do not establish rendered acceptance.
4. New read-only `date_filter.inclusive_date_range` builds `>= start AND < next_day(end)` with validated ISO calendar dates. Boundary tests cover a leap day, year rollover, invalid/reversed dates, upper overflow and independent results. Actual slicer/bookmark wrappers, source timezone semantics, populated marks and independent totals remain separate checks.
5. Authoring guidance establishes filters after model readiness and checks boundaries, populated marks and totals together; save/reopen is required when persistence is at issue. The observed initial-range reset remains a hypothesis, not a universal Desktop defect.
6. Native control guidance reinforces full navigator labels, inherited Reset geometry, exact/intentional card units and percent axes. Recorded control examples are scoped to observed host/metadata; no universal pixel recipe or native-property blacklist is introduced.
7. Donut diagnosis separates field colors, base-fill settings, label-size/unit warnings, shade ranking and exact pixel evidence. Thin white slice borders remain unresolved; no unsupported switch, warning suppression or automatic preset change is claimed.
8. Wireframes now support same-unit overlapping actual/reference time series with original values, one zero baseline and one maximum, wide reference behind narrow actual, and accessible descriptions of both values. Actual runtime binding/stacking still needs separate evidence.
9. Comparison option cards accept actual series names, units, reference/secondary values and shared versus secondary scales. Supplied ticket/forecast contexts no longer inherit Sales/Margin labels or a percentage axis. Default illustrative examples remain compatible.
10. Runtime manifests keep registration, acquisition, observed loaded version, metadata coverage, rendering, interactions and licensing independent. Exact model-name/format/baseline manifests support context recovery without guessing measure names.
11. Existing single-pass bounded source profiling, bounded diagnostics, UTF-8, current-versus-historical status and nonreplayable builders are retained. Corrections now explicitly prefer targeted repeatable edits with preconditions and preservation of Desktop migrations.
12. Behavioral scenarios were added to the maintenance reference; no report-specific totals, data or screenshots were installed as skill assets.

## Validation and observations

- Initial repository was clean. All 216 installable source files matched the installed copy, excluding generated caches; there were no conflicting edits to reconcile.
- Standard skill-creator validation passed with existing PyYAML 6.0.4; no dependencies installed. The complete Python suite passed 274 tests. The affected report-plan suite passed 17 tests again after final template edits.
- Existing headless preview suite passed 20 cases; new browser evaluation passed four viewport/theme cases plus contextual comparison-card assertions. Checked shared zero/scale geometry, original values, wider references, keyboard info activation/Escape, page switching, footer precedence, no horizontal overflow and no browser script errors. These are synthetic template tests, not Power BI runtime/interaction acceptance.
- Twelve generated wireframe images were checked pixel by pixel: maximum RGB channel difference was zero. Light and dark output was visually reviewed. A final explicit root background preserves text contrast even on a host with a mismatched surrounding surface; the final four browser cases passed again.
- Tests found and corrected a cross-page Map-attribution/footer precedence defect and an initial-resize callback closing an opened info region. Preserve the info region during same-page redraws; reset it on page changes. Final keyboard checks passed.
- Node could not create the first temporary output directory (EPERM); isolated output under the authorized workspace succeeded. One patch attempt used the Windows default decoder and failed before mutation; corrected to UTF-8. These are execution issues, not ZoomCharts defects. No native capture was acquired.
- Existing expected negative schema-recovery tests emit a CLI rejection for reusing an output directory; the test suite completed successfully. Warnings and unresolved real-report findings were not relabelled passed.
- Existing line endings were preserved for unchanged lines; Git whitespace checks passed. Maintenance evaluators/review notes and generated outputs are excluded from installation.

## Synchronization

Completed: immediately before copying, the installed baseline still matched the original comparison. Copied 17 changed/new skill files; all 218 installable file hashes match between source and installed copies. Installed only SKILL.md, agents/, assets/, references/ and scripts/, excluding caches. Repository maintenance evaluators/review notes, Git files, README, AGENTS and baseline records were not copied.

Both copies passed standard skill validation. The installed date-filter, report-plan and feature-card suites passed all 35 affected tests. Report-folder and both official Microsoft skill-tree hashes remained unchanged. Git whitespace checks passed and no files were staged or committed; no push, tag or publication was performed.

The first guarded copy attempt could not read a sandbox-created temporary baseline from the host execution surface and stopped before copying. The exact original baseline was transferred to the shared authorized validation workspace, then the guard checks and copy succeeded. No baseline was reconstructed to bypass a mismatch. Generated internal images/HTML stay outside installable content and are removed after review; this audit retains the results, not report data or screenshots.
