# Proposal fast path and configuration cards — maintenance review

## Scope and preservation

User requested the four proposed improvements: faster first proposal, recognizable populated chart sketches, single primary in-chat delivery, and required illustrated configuration alternatives. The report experiment remains stopped; no experiment files were read or written during this update. Microsoft skills and runtime visual packages were not modified.

At entry, five skill files already had uncommitted changes and `maintenance/update-review-2026-11-29.md` was untracked. Those changes were inspected and preserved; superseded planning rules were deliberately revised under this request. All installable repository files matched the installed copy before editing. The earlier maintenance record remains historical, not a description of the current workflow.

## Changes

- First proposal uses minimum source inspection, small useful aggregates and the reusable renderer. Desktop/CLI discovery, exhaustive reconciliation, geocoding and build-only references are deferred unless feasibility depends on them. This does not waive Microsoft's approval/dependency checks.
- Broad proposals require contextual illustrated configuration cards unless explicitly skipped. Cards compare choices within a relevant product and show benefit, path, readiness/enrichment, tradeoff, evidence and a recommendation where justified.
- The proposal renderer composes populated chart sketches and one or more existing card galleries into one offline fragment. The fictional example demonstrates labeled demand, composition, ranking, sourced illustrative map/reach, workload and detail. Map coordinates remain explicitly illustrative.
- The renderer rejects empty chart data, unlabeled rows, missing units, numeric-only titles, invalid geometry, unsupported/invalid numbers, unacknowledged illustrative maps and absent cards without explicit skip. Contextual card overrides cannot remove prerequisites or change support sources.
- Primary delivery is one in-chat proposal. Images are internal evidence unless needed/requested as fallback; no routine duplicate screenshots or visible browser tabs. Local browser success remains distinct from conversation receipt.
- Maintenance benchmarks now include slow preparation, empty-but-unclipped panels, product lists instead of configuration choices and redundant delivery.

## Validation

- Full existing/new Python test suite: 222 tests passed. The focused eight-test proposal suite was also rerun after adding numeric-title rejection; passed.
- Standard skill validator: passed for maintained repository before sync and for both repository and installed copy after sync.
- `git diff --check`: passed after preserving unchanged byte-level line endings and using LF for changed/new lines. No Git attributes were changed.
- Headless Edge with fictional fixtures: two pages at 320, 736 and 1024 px, light/dark appearances (12 page states). Mouse card controls and keyboard page switching passed. One active page, unchanged canvas proportions, no horizontal overflow, no panel-label clipping, no script errors and no network requests.
- Rendered page and card images inspected at normal/expanded widths. Recognizable labeled marks and three distinct Map cards were visible; no blank map placeholder. Narrow layouts keep short meaningful titles and silhouettes, with full labels in expanded view and descriptions below.
- Early tests found a fixture missing `actual`/`composition` prerequisite tokens and a caption overlapping the map unit. Both were corrected and retested. An overly broad mark-count assertion was corrected to allow text-based detail/KPI panels.

Evidence and the reproduction helpers are in the sibling `.skill-maintenance-review/proposal-fast-path/` folder, outside the repository and installed skill. These are renderer/skill checks, not a Power BI report build, native runtime interaction test, independent agent execution or proof of conversation transport. Future end-to-end proposal latency is not yet measured.

## Sync

Recorded installed file hashes before copying; rechecked for concurrent changes. Copied ten changed/new skill-content files. All 196 installable source files match the installed copy by SHA-256; no installed-only skill files or mismatches were found. Only `SKILL.md`, `assets/`, `references/` and `scripts/` content changed. Repository metadata, baseline records, maintenance notes/helpers, caches and generated evidence were excluded.

Changes remain uncommitted and unstaged. No commit, push, tag, release or publishing action was performed. No native Computer Use/capture session was started. The stopped report experiment was not resumed.
