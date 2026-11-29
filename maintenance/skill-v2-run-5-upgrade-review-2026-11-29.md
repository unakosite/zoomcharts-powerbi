# Approved ZoomCharts skill upgrade review — 29 November 2026

Scope: implement the user-approved upgrade list from skill_v2_run_5, including the corrections that meaningful choices apply to every chart and top/side navigation is existing guidance to enforce. The user's correction that service-radius nodes were selected supersedes the earlier inferred selection in the experiment record. This maintenance update changes the skill, not the delivered report.

## Changes

- Compact configuration cards omit Compare/Shortlist and Explore/Preparation sections. One Choose button requests a conversation follow-up containing the option ID, title and question; unavailable or rejected calls do not claim success. Missing supporting-data notes explain AI preparation and applicable disclosure permission. No automatic message on render or resize.
- Choice discovery remains general across all chart types. Added category-color and type-icon Map examples as examples, not a mandatory map menu or universal chart quota.
- The proposal contract tracks selected features through panel IDs and actual PBIR role/property checks. A new read-only design helper detects omissions and flags navigation/proportion candidates. It reproduces the existing report's wide ranking and title-above-navigation problems without modifying that report.
- Enforced existing top/vertical-side navigation guidance and clarified title hierarchy. Horizontal bar panels normally stay within 40% of page width, with a content-based exception reason.
- Authoring presets set derived-gradient modes only where declared. Conditional single-series Line/Timeline/TimeSeries resolution uses area with consistent direct/default/slot types and optional matching chosen boundary/fill color. Explicit columns/reference treatments, splits, multiple series and requested stack intent remain separate.
- Structured preview inputs cover units, representative categorical/location values, geography scope and aligned table columns/rows. Sourced geometry identities and the bundled contour distance cannot be relabeled. Narrow wireframes preserve reach/area treatment.
- Added concise guidance for persisted profiling, resumable enrichment with fallbacks/precision, connector-specific date conversion and pending-query versus saved-source verification. Existing Microsoft model/lifecycle ownership is retained.
- Added fidelity/design regression examples and strengthened current-versus-historical experiment evidence. Runtime versions/licensing, render checks and authorized interactions retain separate acceptance status.

## Validation

- Maintained and installed copies matched across 197 skill files before edits; repository initially clean. No unrelated differences required reconciliation.
- All 235 Python regression tests passed; updated fidelity tests also cover missing report paths, removed reach, missing roles, wide-bar exceptions and horizontal-versus-side navigation.
- All 28 JavaScript schema regression tests passed on the host. Restricted execution initially hid CLI/package/registry resources and caused three failures; the host rerun resolved all without changing the schema helper.
- Twelve headless preview cases passed: options and wireframe at 320/736/1024 pixels, light/dark. Choose used mocked success/rejection/unavailable-host cases. Normal/narrow screenshots were visually reviewed; no native Desktop capture was used.
- Standard skill validation and Git whitespace checks passed. The compliant example plan passes the design helper with zero errors/warnings.
- The first new color test found raw rather than expression-valued PBIR colors; fixed and schema-validated. A browser-test selector initially used `.15` instead of the DOM's `0.15`; corrected the test. Existing byte-preserving Git attributes were honored by preserving untouched baseline line endings.

## Limits and sync

Headless simulations do not prove real conversation-message delivery or actual Power BI gradient/area rendering, saved persistence, licensing or chart interactions. Those remain runtime acceptance items for the next authorized report experiment. The helpers do not claim otherwise.

Sync only `SKILL.md`, `agents/`, `assets/`, `references/` and `scripts/`, excluding caches. Repository maintenance files, Git metadata, baseline records and generated test artifacts stay outside the installed copy. Compare installed files against the original baseline again immediately before copying, verify byte-for-byte equality afterward, and run standard validation on both copies. Leave all changes uncommitted; do not publish. Microsoft plugin content remains separate and must match its before/after fingerprint.

## Completed sync verification

- Copied 40 changed/new skill-content files after rechecking installed files against the original Git baseline; all 200 skill-content files now match byte-for-byte. No installed extras or conflicts.
- Standard skill validation passed for both maintained and installed copies; Git diff whitespace check passed.
- Skill-content SHA-256: `1911f8cab146a3c9b72b2fa932d6d6dcae81b0703e825638654313666d7ff01f`.
- Microsoft plugin skills: 101 files unchanged; before/after fingerprint `ba332fc293ca594f2dd84053f7f9736faf71b9f66522f5f3b0b9e68e2e5007cd`. Baseline records and Git attributes were unchanged.
- Repository maintenance files and generated preview/test artifacts were not installed. All source changes remain uncommitted; no push, tag, release or publishing.
