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

## Donut field colors, labels and slice edges

When a color field returns the expected hex values but marks differ, inspect `RuleColor`, effective member overrides and `fillSettings.useFieldBasedColorAsBaseFill` against the exact product metadata. In run 12, setting the latter false changed a derived cyan palette into the intended visible ranked shades; this is a scoped observation, not a universal preset or isolated proof of causality. Verify the current saved render, shade ordering and legend agreement, then authorized filtered/child states. A correct DAX hex output is not pixel-level color acceptance.

The same run retained six standard-profile warnings for Donut label size/unit after Desktop normalization although root labels were legible. Diagnose effective global/outside/inside and selector settings with matching metadata; do not suppress warnings, invent units, broaden all-version normalization or rewrite the report solely to obtain a green validator. Preserve rendered evidence and unverified states independently.

Thin white Donut slice edges remained visible. No controlling outline/gap property was identified in the bundled metadata; this does not establish impossibility in the current runtime. Keep the defect open, consult matching official documentation/settings and test a supported correction only within authorization. Do not invent a switch, claim a fix from a mockup, or silently mark the existing no-outline acceptance rule passed.
