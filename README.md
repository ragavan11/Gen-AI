# Gen-AI · Fieldnote

A Python CSV profiler for analysts. Inspect missing fields, repeated records and numeric distributions before building a report. Add an optional generative model to explain the aggregate results.

[Desktop preview](preview-desktop.png) · [Mobile preview](preview-mobile.png)

## Run locally

Run **python app.py** with Python 3.10 or newer. Open [Fieldnote](http://127.0.0.1:8012). No packages or account required for local calculations.

1. Explore the included fictional orders. Expect 8 rows, 5 fields, one blank cost, one repeated row and revenue of 2,360 including the duplicate.
2. Choose a comma-separated UTF-8 file or paste a table with unique headers. File limit is 1 MB, 20,000 data rows and 50 columns.
3. Select Analyse data, review the suggestions and export a JSON report.

Quoted fields and embedded line breaks are supported. Whitespace is trimmed, empty lines skipped and duplicates counted after the first occurrence. Calculations include duplicates and omit blank cells. Columns with mixed content, unsupported magnitudes or nonfinite numbers are classified as text. Check numeric IDs and localised currency separately.

Only column names and summaries enter the optional prompt. They can still reveal sensitive information, including values in small groups. Use anonymised data. No uploads are stored by the Python app.

## Verification

Run **python -m unittest -v** from this folder. Tests cover parsing, malformed input, summary values and the model boundary with a mock.

## Optional model connection

Local mode works without an account. To enable generated answers, configure your own chat-completions-compatible endpoint before starting Python. In PowerShell, set the following variables in the current terminal.

~~~powershell
$env:AI_CHAT_URL = "http://127.0.0.1:1234/v1/chat/completions"
$env:AI_MODEL = "your-loaded-model-id"
python app.py
~~~

Use the full endpoint and model ID from your server. For a hosted endpoint, use HTTPS and set AI_API_KEY in your environment if authentication is required. Never put a key in source control. Requests use a messages array with role and content, and read choices[0].message.content.

Select the model option in the interface only when you want to send data to this server. Review generated text for mistakes. The Python server listens on loopback for individual use. Do not expose it to the public internet.

[Read the sample findings](SAMPLE_REPORT.md) or inspect the [actual exported report](sample-report.json).

## Desktop and mobile previews

![Fieldnote sample CSV and data quality findings](preview-desktop.png)

[Open the mobile view](preview-mobile.png)

The Project checks workflow captures desktop and mobile screenshots using demo inputs. Open a successful run in GitHub Actions and download the **screenshots** artifact, retained for 14 days. To reproduce locally, start the app using the command in the workflow, install Playwright for Python and run **python capture.py** with Google Chrome available.

[Architecture](ARCHITECTURE.md) · [Demo](DEMO.md) · [Checks](TEST_RESULTS.md) · [Changes](CHANGELOG.md)
