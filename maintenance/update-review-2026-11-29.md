# Planning proposal readiness — maintenance review

## Scope

Address the stopped geography experiment's three observations: initial conversation preview unavailable, cropped preview content, and configuration choices not presented before the locked brief. The report experiment remains stopped. No Microsoft plugin files, business data, runtime visual packages or report artifacts were modified by this skill update.

Before editing, repository Git status was clean and all 193 installable skill files matched the installed copy. No conflicting edits required reconciliation. Five skill files changed: the entrypoint, exploration planning, feature discovery, behavior benchmarks and the wireframe template. This maintenance record is repository-only.

## Decisions

- Establish three readiness gates: configuration choices before brief lock, actual rendered review of every page, and reviewable conversation delivery with static fallbacks.
- Separate local file/render checks from conversation delivery; a reported display failure keeps the proposal in draft. A usable fallback can support review without falsely passing the interactive-delivery check.
- Preserve explicit planning skips, existing approvals, delegated design authority and Microsoft's build approval boundary. No per-chart or per-gate approval added.
- Keep wireframes lightweight, with exact report aspect ratio. Use readable numbered panel references and external descriptions at narrow widths rather than shrinking all labels or reflowing the desktop report.
- Make the reusable template a root-scoped HTML fragment; example configuration choices name the product, benefit, exploration path, readiness, prerequisite and tradeoff. No network or chart runtime dependency added.

## Validation

- Standard skill validator: passed for both repository and installed skill.
- Feature discovery regression suite: 11 tests passed.
- Git whitespace check: passed; unchanged source line endings preserved.
- Headless Edge: both template pages tested at 320, 736, 1024 and 1280 px; unchanged 16:9 geometry, one active tab, panel-description counts, no panel-label clipping or horizontal page overflow; visible chart-label floor >=11 px.
- Mouse and keyboard page switching passed; no script errors or network requests. Saved 1024 px screenshots of both pages were visually inspected.
- First narrow-width run detected a clipped numeric panel label; centered its baseline and reran successfully.
- Deliberately overlong-title fixture was detected as clipped. Missing-local-file fixture was detected as absent; this is not a simulation of the conversation service.
- Instruction walkthrough: the 50-center geography case now requires configurations in the draft before brief lock; a reported unavailable preview requires repair/fallback before another approval request; cropped content requires rendered correction and recapture. This is guidance review, not independent agent execution or a live Power BI build.

Reproduction helper, JSON outcomes and screenshots are task evidence in the sibling `skill-planning-validation-20261129/` directory, outside the skill repository and installed copy. The existing feature-card suite remains under `scripts/tests/test_feature_cards.py`.

## Limits and synchronization

Browser tests establish local template behavior, not conversation transport, custom-visual runtime support or future agent compliance. No report building experiment was resumed. No native Computer Use or capture session was used.

Completed sync of only the five changed skill-content files after rechecking the installed originals against repository HEAD. All 193 installable files match by SHA-256; installed skill validation passed. This record, repository metadata, maintenance helpers, baseline records and generated evidence were excluded. All edits remain uncommitted and unstaged; no commit, tag, push or publishing was performed.
