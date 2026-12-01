# Local short-form research

Use Python 3.10 or later. Copy the [CSV header template](assets/videos.csv) and add one row per evidence snapshot. Leave unknown counts blank. Use ISO dates, true or false for known flags, and `spoken` or `onscreen` for hooks verified directly in the video.

From the repository root, run the bundled [synthetic example](../../examples/research-sample.csv).

```sh
python tools/shortform-research/scripts/analyze.py --csv examples/research-sample.csv --as-of 2025-03-15 --output jobs/research-report.json
```

The JSON report gives the latest eligible observation per video, reasons for exclusion, engagement rates, and patterns across creators. It needs no API account. Organic human-presented videos are the default sample. Use `--allow-ai` or `--include-sponsored` when the brief includes those formats. The patterns are descriptive and can inform a follow-up test.
