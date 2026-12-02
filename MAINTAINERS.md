# ZoomCharts Power BI skill

This repository is the maintained source for the ZoomCharts Power BI skill.
The skill entry point is `SKILL.md`; supporting files are in `agents/`,
`assets/`, `references/`, and `scripts/`.

## Baseline

Tag `baseline-2026-11-26` preserves the installed skill captured on 26 November
2026. `BASELINE.json` records the original skill file paths, sizes and SHA-256
hashes. Generated Python caches were excluded. The import starts a new Git
history; earlier experiment folders are not part of this baseline.

## Development

1. Make future source changes in this repository.
2. Use a branch for experiments; review the diff and run relevant validation.
3. Leave changes uncommitted for the user to review in GitHub Desktop. Commit,
   push, tag or publish only when explicitly requested by the user.
4. Keep the maintained source tested and baseline tags unchanged.
5. Install tested skill files into the local skill directory after preserving
   any unrelated local changes. Repository changes do not update the installed
   skill automatically. Exclude `.git`, repository documentation and
   `BASELINE.json` when installing.

Keep the official Microsoft Power BI authoring plugin separate and unmodified.
Do not commit credentials, report data, experiment outputs or generated caches.

## Restore

To inspect or retrieve the baseline without changing current work:

```powershell
git worktree add --detach ../zoomcharts-powerbi-baseline baseline-2026-11-26
```

The new worktree contains the captured source. To roll back a pushed improvement
on the development branch, use `git revert <commit>` and push the new commit.
Reinstall the selected tested skill version when an installed rollback is needed.

## Maintainer investigations

Run the standard skill validator on both the repository and installed copy with:

```powershell
& ./maintenance/validate-skill.ps1
```

The helper uses Python on PATH, UTF-8 mode and the existing PyYAML dependencies
in the sibling `../.skill-validation-deps` folder. It reports the actual Python
and PyYAML paths, restores the previous process `PYTHONPATH` after running, and
does not install packages or change either skill copy. Override
`-PythonExecutable`, `-ValidationDependencies` or `-SkillPath` when needed.
Keep this maintenance helper and the dependency folder out of the installed
skill; only skill content is synced.

Unverified explanations and proposed reproductions are kept in
[maintenance/unverified-findings.md](maintenance/unverified-findings.md). This
repository-only directory is excluded from the installed skill. Validated
findings belong in the relevant visual guide or troubleshooting procedure.

## Public skill content

Only `SKILL.md`, `agents/`, `assets/`, `references/` and `scripts/` are installed. Development tests, import/export utilities, historical records and regression fixtures live under `maintenance/` and are excluded. Never include Python bytecode caches.

Run the retained regression suites from the repository root:

```text
python -B -m unittest discover -s maintenance/tests -p "test_*.py"
python -B maintenance/scripts/test_validate_filter_visuals.py
python -B scripts/validate-presets.py
python -B maintenance/scripts/check-hierarchy-example.py
node --test maintenance/tests/test_pbir_schema.mjs
```

Build a public ZIP with `python -B maintenance/package-skill.py --output <new-path.zip>`. It includes only the five installable items plus README, installation and prerequisite guides. Repository history and maintenance files are excluded.
