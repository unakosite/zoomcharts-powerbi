# Approved run 6 skill improvements

Applied the user's approved proposal and subsequent planning, wireframe navigation, Reset, Map legend and column/bar formatting observations to the maintained source first. Existing uncommitted work was preserved. No commits, pushes, tags, report edits or Microsoft plugin edits were made.

## Changes

- Concept/story and emphasized charts precede dataset-specific choices; no additional approval gate.
- Wireframe navigation inside the canvas switches pages by pointer/keyboard. Duplicate external navigation is removed; one-page previews omit switching.
- Reset icon plus label occupies the top-right navigation row, separate from slicers. Preview Reset and slicers remain explicitly illustrative. Added supported PBIR Reset-state helper/example and placement/icon review diagnostics.
- Controls/subtitles reserve space. Bar values use an internal right-aligned column. Scatter sketches have explicit numeric axes and optional visible labels, retaining point hover identities.
- Column/bar defaults in Combo, Combo Bar, Timeline, TimeSeries and Waterfall: radius8px; derived fill; opacity100; start30; lightness49; hue52; saturation50. Direction follows each product's UI label; Combo Bar's Horizontal maps to literal vertical in its snapshot. Direct/normalized slot radius inheritance is covered. Area fill remains a separate lighter treatment; manufacturer metadata was not changed.
- Scatter ID-only grain defaults to uniform color; group/color/manual treatments remain intact.
- Map has a scoped generated-legend exception for category colors/shapes/images, using the actual category mapping. Preview symbols and legend agree, including image-only entries. Other products retain native legends.
- Timeline starting template uses numeric calendar components and Min(calendar date) with distinct query identity. Guidance requires checking known-day target filtering, not just correct plotted dates.
- Capability promises, Map label contrast/density and provider-failure fallback checks are explicit. Source scale is distinct from fixed runtime axis support. Material basemap changes still need agreement.
- Existing compact-bar sizing, geocoding precision/occupancy, AppSource/runtime-version and exact-schema guidance is reinforced without imposing report-specific constants. Minimal inspection cache guidance and experiment event/status maintenance address repeated reads, duplicated events and stale hypotheses.

## Validation

- Maintained and installed allowlisted skill content matched before editing; no conflicting installed edits were found.
- Full Python suite:243 tests passed. Subsequent affected suites passed after final additions: design fidelity6, query identity4, report plan14. Preset styling35 passed after correcting direct-slot radius inheritance.
- All14 presets passed schema/intent checks and40 conditional styling scenarios. No manufacturer capability/default snapshots changed.
- Headless Edge:14 cases passed, including options/wireframes at320/736/1024 widths in light/dark modes, pointer/keyboard switching, Reset/header placement, slicers, generated Map symbols/images and single-page omission. Screenshots were visually reviewed; compact320px previews remain overview diagrams, not mobile report acceptance.
- Relative links in changed Markdown resolved. Git whitespace check passed with CRLF recognized as line endings.
- Official skill-creator quick_validate.py could not run: runtime lacks PyYAML. The current simple name/description frontmatter, naming/length restrictions and unfinished scaffold markers were checked independently. No package was installed or validator modified.
- Preview conversation calls were mocked. No new Power BI Desktop/runtime/distribution tests were performed in this skill-only change; static and preview passes do not claim real-host filtering, geometry or licensing acceptance. Benchmarks specify those future authorized checks.

## Sync scope

Sync only changed SKILL.md, agents/, assets/, references/ and scripts/ content, excluding generated Python caches. Recheck installed hashes against the pre-sync baseline before copying and compare all allowlisted file hashes afterward. Keep .git, AGENTS.md, repository documentation, this maintenance note, the repository-only preview runner and generated artifacts out of installation. Leave source changes uncommitted for review.

Completed:31 changed skill files copied; all203 allowlisted source/installed files matched by SHA-256. Installed content still matched the pre-edit baseline immediately before copying. No deletion or unrelated overwrite was needed. Repository-only maintenance content was excluded.
