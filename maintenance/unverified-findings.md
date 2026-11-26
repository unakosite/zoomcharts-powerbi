# Unverified findings — maintainer investigation only

These notes are outside the installable skill content. They are not authoring
instructions, established product limitations, or validated fixes. Promote a
finding into the relevant product guide only after a controlled reproduction,
recording the exact visual/Desktop versions, minimal configuration and result.

## Graph: thin native legend markers

Symptom: Graph Filter native legend categories rendered as thin vertical strokes
with correct labels and colors, using Card nodes (`verticalrecttext`) and no
explicit `legend.markerSize` override. Exact reproduction versions were not
recorded in the source note.

Unverified hypothesis: legend geometry inherits or scales the Card/category shape.
Neither this cause nor an explicit marker-size correction was tested. Do not
state that Card nodes cause thin markers or that increasing marker size fixes it.

Next investigation: establish a minimal reproduction on identified versions;
compare a supported legend-marker-size change while holding Card geometry and
other settings constant. Inspect whole-page swatch area, images and native legend
behavior. Check current capabilities independently for marker size and shape.

## Timeline: hierarchy field naming

Symptom: a binding using a `MonthNumber` hierarchy field failed, while a `Month`
field mapped to the same source column worked. The source note did not identify
the exact runtime version or isolate all expression/query-identity differences.

Unverified explanation: the field name itself controls runtime acceptance. Do not
require users to rename a calendar column. Compare otherwise identical bindings,
types, aggregations, query identities and hierarchy declarations on an identified
package/host before proposing a naming dependency.

## Scatter: cache-versus-selector precedence

Scope: Scatter Filter AppSource offer 1.8.312.0 and Desktop 2.160.1151.0. A native
Legend Colors edit generated `colors1.propertyCache`; aligning that persisted map
and member selectors was followed by matching rendered mark/legend colors.
The combined changes did not isolate which mechanism controlled precedence.

The installed guide recommends the supported native control and target-version
payload inspection. To establish precedence, vary one setting at a time in a
minimal reproduction; never distribute a speculative internal-cache patch.
