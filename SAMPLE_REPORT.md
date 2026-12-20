# Fieldnote sample audit

[Sample orders](sample.csv) · [Full JSON output](sample-report.json)

| Check | Result | Interpretation |
|---|---:|---|
| Rows | 8 | Seven distinct order IDs |
| Revenue | 2,360 | Includes one repeated A06 row and one return |
| Repeated rows | 1 | Both A06 lines have the same five values |
| Missing costs | 1 | A05 lacks a cost |
| Negative revenue | −50 | Review the return in A07 |

If A06 is confirmed to be a duplicated sale, excluding its second row reduces revenue by 100 to 2,260. Keep the original file and confirm A05's cost before calculating margin. Fieldnote never removes rows automatically.
