# Required planning and presentation behavior

Read for every planning, build or design-review task. This is the authoritative shared contract for the rules below; product guides supply mechanisms. Apply current explicit user instructions and preserve intentional existing-report scope. An agent's convenience, generator argument or preset override is not a user exception. Keep the requirement, configured result and observed acceptance separate.

## Separate planning decisions

### Skill-compliant wireframes and user overrides

Apply all applicable sizing, spacing, layout, formatting and other skill rules before presenting the initial wireframe. Approval alone does not turn an agent-created deviation into a user override. If the user deliberately requests a change to the suggested wireframe, that change takes precedence over the corresponding skill rule during implementation; record its affected scope in the existing brief. Preserve all unaffected rules. Correct an accidental planning deviation within the authorized task rather than copying it into the report or treating approval as a waiver. If that correction materially changes the user's intended design, resolve that specific conflict with the user.

Every time a meaningful configuration decision needs the user's input, present illustrated option cards, including later follow-up decisions. Split independent decisions into separate steps:

1. **Setup:** chart structure, category identity, colors/shapes/images and labels.
2. **Interactions:** opening scope, selection/filtering, drill and expansion behavior.
3. **Graph layout:** arrangement of nodes and connections, when a separate layout choice is useful.

Do not combine these decision types in one gallery/turn. Preserve settled choices; show cards only for the next unresolved decision. No response or one card selection does not answer other decisions. Do not replay a settled decision or invent a layout choice when only one treatment is useful. Explicit skips, supplied selections and delegated design authority still apply. The full wireframe follows the necessary decisions in a separate reply; Microsoft's locked-spec approval still precedes build.

Use `decision_stage: "setup" | "interactions" | "layout"` in a card context. Planning renderers reject mixed stages; a requested broad capability gallery remains a separate discovery mode. For Graph, full/focus cards are interactions, category identity cards are setup, and dynamic/radial/hierarchy cards are layout illustrations. A layout card does not change settled focus scope, image treatment or data eligibility. Verify hierarchy suitability before recommending a hierarchy arrangement.

## Paired visuals and Graph planning

Apply [paired visual guidance](paired-visual-guidance.md) without removing counterpart instructions or copying unsupported controls. Favor Donut unless Pie is requested. Offer Graph focus nodes during the interactions planning step rather than choosing them automatically for large hierarchies. For organizational charts always offer a node-type choice in the setup step, recommending Cards by default alongside supported alternatives. Preserve explicit selections, planning skips and delegated design authority; do not reopen settled choices. Node type and full/focus scope are separate decisions.

## Donut category identification

Use **one** category identification treatment: names on slices, or an identifying native legend. Never duplicate category names in both. If the legend is shown, it is inline in a top/bottom band and slice category names are off. A side legend can wrap into a vertical list even when its displayMode says inline. Slice **values and percentages remain on** in either treatment. Do not hide all labels to fit a legend.

The shown-legend profile starts at the top with automatic width/height; use the bottom when the actual layout needs it, and inspect wrapping. The preset resolver implements the alternatives, including explicit `--legend show` and `--legend hide`. The shown-legend conditional profile also disables category names, so it is safe when merged independently. Reconcile incoming global, inside/outside and member-selector overrides after merging; they can restore duplication. The report validator rejects explicit duplication and explicit non-inline legends; unresolved inherited settings need saved-render review. A configuration value of `inline` does not prove the intended visible arrangement. Check the actual root, child and filtered states for duplicate names, label suppression and readable placement. Apply the same identifying-name alternatives to Pie's matching preset without copying unsupported Donut properties.

Plan the container, title, legend, ring and outside labels together. A wide, shallow box that squeezes the legend and leaves a tiny ring between large empty side margins fails composition review. Increasing a radius setting alone is not acceptance. Recompose the panel/layout with enough usable height and label clearance; assess the whole arrangement at normal viewing size. Preserve the requested visual family and obtain the existing required agreement for a substitution.

## Reset Filters arrangement

For a new report, place **Reset Filters** at the top-right on the navigation row, separate from slicers. Use a reset-arrow icon **to the left** of the text, followed by a clearly visible gap. Icon and label form one horizontal row, vertically centered within the button; use balanced outer padding around that group. Keep the icon smaller than the text area's height and prevent either element touching or overlapping the other. Preserve an explicitly requested or intentional existing label.

Describe this arrangement with words and directions. Do not embed the user's example image in skill assets or instructions. Use only native supported placement/margin/alignment properties verified through Microsoft's authoring metadata; do not treat example pixel values as a universal solution. Check the saved default, hover, selected and keyboard-focus states where authorized. Theme/state inheritance can undo a correct default. A valid icon key, bounding box or screenshot does not establish visible icon-to-text clearance.

Center the combined icon, gap and label group, then compare its visible left and right outer clearance. Centering only the text or removing clipping can still leave an unbalanced button. Resolve container padding explicitly alongside icon/text margins so generic theme padding does not shrink the content area. Use content-driven supported settings, not a universal zero-padding or pixel recipe.

Report-data Reset restores its defined slicers, parameters, chart selections and baseline sorting; Graph-local Reset owns its zoom/pan/expansion scope. Define and test each separately.

## Acceptance and enforcement

- Apply the matching preset to actual bindings; record genuine user exceptions or demonstrated rendering adjustments. Resolve conflicts across prose, preset profiles, helper arguments and saved overrides before proceeding.
- Run product and PBIR validation, then inspect settled saved renders and authorized interactions. Zero structural errors never establishes design or interaction acceptance.
- A failed requirement remains open until corrected and rechecked or precisely blocked. Do not mark a failure passed because the core report exists, or report a configured drill as working.
- Carry selected features through the existing proposal mapping to real visual IDs, roles, controls and observed outcomes. Concise review notes suffice; no extra approval or mandatory audit form is introduced.
- For machine-readable review notes, `review-design.py --acceptance <file>` optionally accepts `{"checks":[{"id":"reset-hover","status":"passed|failed|unverified","evidence":"concrete observation or evidence reference","note":"optional"}]}`. Failed checks produce errors, unverified checks stay warnings, and a declared pass needs evidence. The helper checks declarations, not their truth; it does not inspect screenshots or replace human-visible review.

Use the existing [planning workflow](exploration-planning.md), [presets](presets.md), [saved-render review](layout-and-readability-review.md), [binding/interaction evidence](binding-and-readiness.md), and [delivery records](authoring.md#delivery-and-experiment-records) for execution detail. Keep lifecycle implementation in the separate Desktop skill and Microsoft authoring/model instructions unchanged.
