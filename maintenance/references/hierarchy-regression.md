# Hierarchy regression fixture — maintainer use only

This fixture and its test cases are for skill/script maintenance, not report authoring instructions or report acceptance requirements.

## Synthetic regression example

Use [organizational-hierarchy.json](../fixtures/graph/organizational-hierarchy.json) and its two small synthetic PNG assets. It contains a multi-role employee with conflicting scores/managers, an absent manager reference, a structural unit, a vacancy, missing scores, an image and silhouette fallback. The target is explicitly 100 and low satisfaction <=50 **for this fixture only**. It is data for exercising the recipe, not an importable PBIR report or verified live rendering.

Run the read-only fixture check:

```text
python <repository>/maintenance/scripts/check-hierarchy-example.py
```

It validates endpoint identity, acyclic structure, distinct-person/assignment and status controls, image coverage, zero-exception versus missing-denominator arithmetic, and reference blank-guard cases. Its optional positional argument accepts an equivalent fixture for inspection; it is not a production-model validator.


## Assignment-specific exception-share example

For regression/reference use only; this does not prescribe score classifications or assignment measures for authored reports.

```dax
Below target share =
VAR Eligible = [Scored assignments]
RETURN
    IF(Eligible > 0,
       DIVIDE(COALESCE([Below target assignments], 0), Eligible),
       BLANK())
```
