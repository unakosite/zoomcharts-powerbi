# Run 10 skill improvement review — 2026-11-29

Current status: repository changes validated and installed skill synced. All 214 installable files match byte for byte; 29 files were copied. Changes remain uncommitted. Microsoft authoring/model skills and the experiment report are outside this change.

## Feedback and implementation coverage

The numbers below track the planned improvement backlog. Existing safeguards were reinforced where they already covered a finding; this is not a claim that every workflow was exercised live.

| # | Improvement | Implemented or reinforced in |
|---|---|---|
| 1 | Reset arrow left of text, visible gap, vertical centering, balanced padding; verbal directions only | `required-behavior.md`, wireframe template, rendered preview checks |
| 2 | Review Reset appearance across native states | Required behavior and saved-render acceptance; actual native states remain a report-time check |
| 3 | Inline Donut legend in a horizontal band | Preset resolver and conditional profiles use top/auto sizing; semantic validator rejects explicit side/non-inline settings |
| 4 | Slice category names or legend; retain values and percentages | Both preset alternatives and semantic regression tests |
| 5 | Explicit shown legend must not bypass label reconciliation | `preset_styling.py`, Donut/Pie conditional profiles, selector conflict checks |
| 6 | Cards at every new configuration decision | Planning contract, renderer stage selection and regressions |
| 7 | Separate setup, interactions and Graph layout | Three decision stages; new arrangement cards; mixed-stage planning rejected |
| 8 | Remove ambiguous prohibition on later cards | Planning and feature-card guidance distinguish new decisions from replaying settled choices |
| 9 | One clear route to critical requirements | New `references/shared/required-behavior.md`, loaded from `SKILL.md` and linked by related guides |
| 10 | Convenience is not an implicit user exception | Required behavior and selected-decision preservation |
| 11 | Semantic checks and regressions | Donut checks, required-behavior tests, preview harness |
| 12 | Failed observed requirements block acceptance | Optional evidence-aware review input; failures stay errors and unverified stays explicit |
| 13 | Map approved features to actual implementation | Proposal/binding guidance and acceptance evidence |
| 14 | Bounded, reusable source profiling including focus attributes | Authoring and data preparation guides |
| 15 | Domain-aware Graph cards and category images | Escaped preview labels and embedded-raster preview inputs; synthetic domain tests |
| 16 | Preview typography and image readability | Wireframe font/image floors and rendered geometry assertions |
| 17 | Distinguish preview/mock selection from actual submission | Existing preview contract plus staged mock-submission regressions; live selection remains separate |
| 18 | Image readiness in the real host | Graph and binding/readiness guidance |
| 19 | Review effective category label overrides | Graph guidance covers category and global label settings |
| 20 | Distinguish radius field inputs from percentage settings | Graph guidance; no experiment-specific values promoted as defaults |
| 21 | Controlled diagnosis | One coherent sizing change, observe, distinguish evidence from hypothesis |
| 22 | Dense Graph overview/detail without losing entities or links | Graph safeguards; radial is not an automatic density fix |
| 23 | Blank-safe helper measures across complete grouped-query grain | Data preparation and binding safeguards |
| 24 | Separate fact grain, reference population and display sizing | Data preparation and Graph guidance |
| 25 | Native field-parameter serialization | Binding/readiness guidance; preserve actual parameter semantics |
| 26 | Demonstrate drill before claiming it works | Interaction evidence and acceptance rules |
| 27 | Faithful cross-page focus transfer or disclosed fallback | Binding/readiness guidance for disconnected focus |
| 28 | Separate report-data Reset from Graph-local Reset | Explicit reset-scope definitions and checks |
| 29 | Complete small top-N bars | Compact-bar recipe and saved-render review |
| 30 | Minimal native navigator fallback | Existing native navigator safeguard retained and routed |
| 31 | Validate the task-owned theme without editing Microsoft files | Existing authoring/schema workflow retained; Microsoft files excluded |
| 32 | Verify refresh table counts and single-reference API semantics | Authoring/model handoff guidance |
| 33 | Correct model bootstrap and actual export tree | Authoring/model handoff guidance |
| 34 | Bounded Desktop readiness without duplicate launches | Lifecycle handoff in authoring guide |
| 35 | Use verified provider inputs and verify their result | Authoring guide; no new interaction permission inferred |
| 36 | Short UI bursts and lifecycle-owned capture cleanup | Existing separate lifecycle protocol retained and routed |
| 37 | Exact schema versions and preserved warnings | Existing schema validator retained; 28 schema regressions passed |
| 38 | Separate acquisition, runtime and licensing evidence | Existing readiness/licensing guidance retained; no new runtime claim |
| 39 | UTF-8, actual installed paths, bounded reads and exit guards | Authoring preparation guidance |
| 40 | Generators must preserve saved corrections | Existing correction gate and required behavior after profile/selector merges |
| 41 | Current experiment status versus superseded historical passes | Authoring log guidance; later user observations override earlier acceptance |
| 42 | Delivery dependencies and cleanup | Authoring delivery checks for bindings, paths, images and lifecycle cleanup |

## Validation

- Standard skill validation: maintained repository passed before sync; repository and installed copy both passed after sync.
- Python regression discovery: 268 tests passed.
- Legacy visual validator regressions: 24 tests passed.
- Preset validation: 14 products, 40 scenarios, no findings.
- Schema regressions: 28 passed, zero skipped. The first sandboxed run could not see the CLI/Desktop registration and denied Node realpath access to AppData; the unchanged suite passed with read-only access outside that sandbox.
- Headless preview regressions: 20 cases passed across setup/interactions/layout cards, narrow/full widths, light/dark themes and Graph/report wireframes. Includes Reset gap/centering, font/image floors, stage isolation, domain labels/images and mocked submission. Representative PNGs visually inspected.
- The new read-only checks on the original report reject its two duplicate Donut name/legend combinations. This supersedes any earlier claim that those combinations passed appearance review; the report itself was not changed.
- Scoped whitespace check passed with `cr-at-eol`, respecting the repository's existing mixed line endings and `* -text` policy.

The preview harness needed a settled-layout wait before measuring bounding boxes and host color-scheme emulation. These were test-harness issues, corrected before acceptance. Generated HTML, screenshots and test output stay outside the repository in the temporary validation folder.

## Scope and remaining evidence

No live report was rebuilt or changed. Headless templates, static validation and declared evidence cannot establish live Power BI appearance, interaction, accessibility, image runtime behavior or licensing. Those remain explicit report-time checks. The user's example images were not added to skill content.

Only installable skill content is eligible for sync: `SKILL.md`, `agents/`, `assets/`, `references/`, `scripts/`. Maintenance files, repository metadata, documentation, caches and generated evidence are excluded. No commit, push, tag or release is authorized.

## Sync verification

The pre-copy comparison found no conflicting installed edits and no installed-only skill files. The copy operation rechecked each source and destination hash immediately before copying. Only 29 changed/new installable files were copied; no files were deleted. All 214 installable files now match byte for byte. Repository-only maintenance files were excluded.

The installed copy passed standard skill validation, all six focused required-behavior tests and all 40 preset scenarios. Hash comparison confirms all 101 Microsoft skill files are unchanged. Git HEAD is unchanged, and baseline/instruction files were not modified. Changes are left uncommitted for review.
