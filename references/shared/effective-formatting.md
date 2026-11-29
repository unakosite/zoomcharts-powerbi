# Effective formatting diagnosis and evidence

Read when schema-valid settings differ from a saved render, a correction fails to persist, or a user reports a visible defect. Product guides and exact current capabilities own supported controls. Use this procedure to distinguish effective saved settings from schema validity; it does not expand report-edit permissions or change Microsoft skills.

## Separate evidence from explanation

| Evidence class | Record | What it does not establish |
|---|---|---|
| Observation | Visible symptom, product/version, relevant saved settings and viewing scale | Its root cause |
| Hypothesis | Suspected cause and the comparison that could test it | A verified product behavior or a fix |
| Tested correction | Before/after change, saved/reopened result and affected-page review | A universal default, isolated causality when several settings changed, or user acceptance |
| Limitation | Exact version/control inspected and the failed supported route | That a missing property in an older snapshot proves current runtime impossibility |

Use a settled render before diagnosing. Compare exact product identity, schema, native format-pane settings, default/category/series overrides, enabling settings, dynamic fields and effective persisted state. Make the smallest supported change that tests the hypothesis; preserve unrelated formatting and semantic encodings. Save and reobserve, reopen when persistence is at issue, then review the individual visual and the full affected pages. Static validation proves declared structure, not visible shape, readable swatch area or interaction.

Track each requested property independently: gradient direction/endpoints, corner rounding, labels, spacing and surface treatment can succeed or fail separately. Desktop may migrate a direct `seriesN` group into suffixed properties under `seriesDefault`; inspect the saved active slot rather than assuming an empty old group means the setting is absent. Reconcile contradictory inherited overrides with exact-product metadata; do not populate internal caches. Preserve intentional user choices and do not diagnose a product bug from an agent-authored override. A user observation that contradicts the log stays open until intended styling and current evidence agree.
