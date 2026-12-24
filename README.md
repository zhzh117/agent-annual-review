# agent-annual-review

> Turn a year of AI-agent conversations and memory archives into a 12-page offline swipeable HTML deck and a 1080×1920 shareable receipt poster.

Works with **Claude Code**, **Codex / ChatGPT**, **Gemini / Antigravity** local session logs, official data exports, and custom Markdown memory archives. Everything runs offline on your machine — raw chats never leave your disk.

---

## Preview

> **Interactive demo:** Open [`examples/demo/report.html`](examples/demo/report.html) locally, or enable **GitHub Pages** (`Settings → Pages → main / (root)`) to host a clickable live demo at `https://<username>.github.io/agent-annual-review/examples/demo/report.html`.

<table>
  <tr>
    <td align="center"><img src="examples/demo/previews/cover.png" alt="Cover — Time Capsule" width="420"><br><sub><b>Page 1</b> · Opening Time Capsule</sub></td>
    <td align="center"><img src="examples/demo/previews/wordcloud.png" alt="Spiral Word Cloud" width="420"><br><sub><b>Page 9</b> · Spiral Word Cloud</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="examples/demo/previews/persona.png" alt="1-of-1 Bespoke Persona" width="420"><br><sub><b>Page 10</b> · 1-of-1 Bespoke Persona</sub></td>
    <td align="center"><img src="examples/demo/previews/letter.png" alt="Year-End Letter" width="420"><br><sub><b>Page 11</b> · Grounded Year-End Letter</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="examples/demo/previews/bento.png" alt="Bento Summary Card (Editorial)" width="420"><br><sub><b>Page 12</b> · Finale Bento (Editorial)</sub></td>
    <td align="center"><img src="examples/demo/previews/bento-pop.png" alt="Bento Summary Card (Pop Zine)" width="420"><br><sub><b>Theme Switch</b> · Pop Zine</sub></td>
  </tr>
</table>

<p align="center">
  <img src="examples/demo/previews/bento-noir.png" alt="Bento Summary Card (Darkroom Noir)" width="520">&nbsp;&nbsp;
  <img src="examples/demo/receipt.png" alt="9:16 Thermal Receipt Poster" width="215"><br>
  <sub><b>Darkroom (Noir) Theme</b> &nbsp;·&nbsp; <b>Exported 1080×1920 Thermal Receipt PNG</b></sub>
</p>

---

## Deliverables

| Output | Description |
|---|---|
| `report.html` | Single-file, dependency-free 12-page horizontal card deck with 4 switchable themes (`editorial`, `pop`, `bento`, `noir`), keyboard/swipe navigation, and built-in poster workshop |
| `receipt.png` | `1080×1920` (9:16) thermal-receipt summary poster featuring 11 metrics, top catchphrases, custom persona stamp, highlight quote, and barcode (`1080×1440` 3:4 Bento card also available in-browser) |

---

## Installation

Clone or unzip this repository into your agent's skills directory:

- **Claude Code**: `~/.claude/skills/agent-annual-review`
- **Codex**: `~/.codex/skills/agent-annual-review`
- **Gemini / Antigravity**: `<workspace-or-global>/skills/agent-annual-review`

**Requirements**: **Python 3.9+** (standard library only — no `pip install` needed). Optional: **Node.js + `playwright`** for headless CLI export of `receipt.png` (you can always export directly inside the browser without Node).

---

## Usage (Prompts)

Once installed, paste any of the prompts below into your agent:

### 1. Full Local Scan (Most Common)
```text
Use agent-annual-review to build my 2026 AI Agent Wrapped from my local sessions (timezone UTC+8). Write the copy in my usual language and tone, and give me both the swipeable HTML report and a 9:16 receipt PNG.
```

### 2. Focus on a Specific Memory Archive
```text
Use agent-annual-review on my memory archive at D:\my-notes\memories for 2026 (treat other project logs only as supporting context). Keep every quoted sentence 100% verbatim, match my speaking style, and export the receipt poster in both editorial and bento themes.
```

### 3. Refine Copy, Persona, or Theme Without Re-scanning Logs
```text
Reuse the verified stats.json we already built: sharpen the persona title with stronger contrast, put my most representative quote above the receipt barcode, switch the default theme to noir, and re-render the HTML and receipt PNG.
```

### 4. Preview with Synthetic Demo Data
```text
Run the built-in synthetic demo in agent-annual-review (examples/demo) so I can preview the 12-page deck and receipt poster first.
```

### 5. 中文提示词示例
```text
用 agent-annual-review 帮我生成一份 2026 年度协作手记（按北京时间统计），所有引语必须逐字真实，文案跟随我平时的说话习惯，输出离线翻页 HTML 和一张 9:16 年度小票 PNG。
```

---

## CLI Pipeline

```bash
# 1. Aggregate normalized JSONL events into stats.json (Python stdlib only)
python scripts/aggregate.py events.jsonl --year 2026 --tz +08:00 --out stats.json

# 2. Author story.json following references/writing.md & references/data-schema.md

# 3. Render a single-file offline HTML report (strips raw samples & session IDs)
python scripts/render.py --stats stats.json --story story.json --out report.html

# 4. (Optional) Headless export of the 1080×1920 receipt PNG
npm i playwright   # On Windows PowerShell with restricted policy, use: npm.cmd i playwright
node scripts/export-receipt.cjs report.html receipt.png editorial
```

See [`examples/demo/`](examples/demo/README.md) for a complete end-to-end synthetic example including `report.html` and `receipt.png`.

---

## Repository Structure

```text
agent-annual-review/
├── SKILL.md                    # Agent skill entry point & 6-step workflow
├── README.md                   # Overview, installation, and ready-to-use prompts
├── LICENSE                     # MIT License
├── .gitignore
├── agents/
│   └── openai.yaml             # OpenAI / Codex agent UI metadata
├── assets/
│   └── template.html           # Single-file 12-page card & dual-poster template
├── references/
│   ├── data-sources.md         # Local log paths & deduplication rules across agents
│   ├── data-schema.md          # Schemas for events.jsonl, stats.json, and story.json
│   └── writing.md              # Narrative arc, persona formula, letter & layout checklist
├── scripts/
│   ├── aggregate.py            # Event aggregation (Python stdlib)
│   ├── render.py               # Offline HTML renderer (Python stdlib)
│   └── export-receipt.cjs      # Optional Playwright CLI for 1080×1920 receipt PNG
└── examples/
    └── demo/                   # End-to-end synthetic example (HTML, receipt PNG & previews/)
```

## Privacy

- All parsing, aggregation, and rendering run locally with zero network requests or telemetry.
- Never commit personal `events.jsonl`, raw chat exports, or reports containing private project names to public repositories.

## License

[MIT](LICENSE)
