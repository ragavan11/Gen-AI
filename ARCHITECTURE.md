# Fieldnote

The main flow begins with csv text. The next stage handles python data profiler. The output is local report and json export.

~~~mermaid
flowchart TD
    A["CSV text"] --> B["Python data profiler"]
    B --> C["Local report and JSON export"]
~~~

## Walkthrough

Choose Try sample and Analyse data. Compare the output with SAMPLE_REPORT.md. The sample has one duplicate and one missing cost.

## Verification

Six offline tests cover CSV validation, calculations and optional commentary. sample-report.json was regenerated using app.analyse.
