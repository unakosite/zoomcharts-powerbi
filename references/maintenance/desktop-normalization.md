# Scoped Desktop literal normalization

The validator does not change report files or capability snapshots. Known alternate literal encodings are checked against the original declared enum after canonicalization. A matching alternate representation is compatibility evidence, not proof of all-version runtime support.

Run 9 (2026-11-29), Power BI Desktop 2.160.1151.0, saved Donut Filter GUID `ZoomChartsPieChartPaidE77E4ED357DC402ABA005987437CF500`: six `insideLabels` literals were numeric while the bundled 1.12.101.0 capability snapshot declares strings. Both saved report pages rendered; the exact Donut runtime version was not recorded. Graph's separately observed version must not be attributed to Donut.

| Donut property | Observed literal | Declared equivalent |
|---|---|---|
| `insideLabels.decimalsPercentage` | `2D` | `'2'` |
| `insideLabels.dataNameLabelInsideOrder` | `1D` | `'1'` |
| `insideLabels.valueLabelInsideOrder` | `2D` | `'2'` |
| `insideLabels.percentLabelInsideOrder` | `3D` | `'3'` |
| `insideLabels.changeLabelInsideOrder` | `4D` | `'4'` |
| `insideLabels.changeValueLabelInsideOrder` | `5D` | `'5'` |

Retain a warning for each of these exact encodings. Do not coerce other numbers, properties, groups or products, and do not accept an equivalent that the selected metadata does not declare. The pre-existing observed `labels.percentLabelLine=2L` compatibility rule remains separate. Refresh exact-version official metadata when available rather than broadening the schema to make a report pass. Synthetic regression tests establish validator scope and nonmutation only; they are not a new live Donut test.
