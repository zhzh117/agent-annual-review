# Example: Synthetic End-to-End Demo

All data in this folder is synthetic: a fictional developer collaborating with Claude, Gemini, and GPT across mini-apps, a Next.js blog, data pipelines, and a thesis throughout 2026 (**462 sessions, 4,061 user messages, 272 active days**).

| File | Purpose |
|---|---|
| `gen_demo.py` | Deterministic generator (fixed seed) producing ~22k events into `events.jsonl` (~3 MB, omitted from the package) |
| `stats.json` | Output of `scripts/aggregate.py` |
| `story.json` | Hand-crafted narrative specification demonstrating persona synthesis, letter pacing, and receipt highlight quote |
| `report.html` | Rendered single-file offline 12-page card deck (open directly in any browser) |
| `receipt.png` | Exported `1080×1920` (9:16) thermal receipt poster |

## Receipt Preview

<p align="center">
  <img src="receipt.png" alt="Sample 9:16 Agent Co-op Receipt" width="360">
</p>

## Reproduce Locally

Run from this directory (`examples/demo/`):

```sh
python gen_demo.py
python ../../scripts/aggregate.py events.jsonl --year 2026 --tz +08:00 --out stats.json
python ../../scripts/render.py --stats stats.json --story story.json --out report.html

# Optional headless PNG export (or click "Export poster → 9:16 Receipt" inside report.html)
node ../../scripts/export-receipt.cjs report.html receipt.png editorial
```

> For your own annual review, replace `gen_demo.py` with `events.jsonl` parsed from your local agent logs and author a fresh `story.json` from your verified `stats.json`.
