# Data Schemas (`events.jsonl`, `stats.json`, `story.json`)

All timestamps use ISO-8601 with timezone offset (or UTC `Z`). Aggregation converts events into the user's target timezone before bucketing by date and hour.

---

## 1. Normalized Event Stream (`events.jsonl`)

One JSON object per line, sorted chronologically after deduplication:

```json
{"ts":"2026-01-03T21:14:00+08:00","session":"claude-01","role":"user","text":"Help me batch-process these Excel files in Python","project":"data-pipeline","title":"Batch Excel script"}
{"ts":"2026-01-03T21:14:12+08:00","session":"claude-01","role":"tool","tool":"edit_file","file":"etl/clean.py","project":"data-pipeline"}
{"ts":"2026-01-03T21:14:28+08:00","session":"claude-01","role":"assistant","model":"Claude Opus 5.5","tokens":2450}
```

| Field | Required | Notes |
|---|---|---|
| `ts` | Yes | ISO-8601 timestamp |
| `session` | Yes | Stable session ID (prefix by platform when merging sources, e.g., `codex-01`, `claude-01`) |
| `role` | Yes | `"user"`, `"assistant"`, or `"tool"` |
| `text` | User msgs | Raw user prompt text (stripped of system/IDE wrappers). Used locally for phrase/style stats; never exported raw by `render.py` |
| `tool` | Tool calls | Normalized tool name (e.g., `edit_file`, `run_command`) |
| `file` / `lang` | Optional | Touched file path or programming language for `top_languages` inference |
| `project` | Optional | Workspace or repository basename for `top_projects` |
| `model` | Assistant | Human-readable model name |
| `tokens` | Optional | Incremental tokens consumed by this turn (do **not** sum cumulative running counters without differencing) |

---

## 2. Aggregated Snapshot (`stats.json`)

Produced by `scripts/aggregate.py`:

- `year`, `hourly` (24 ints, `0..23`), `daily` (`{"YYYY-MM-DD": count}`), `peak_hour` (`0..23`). Sum of `hourly` and sum of `daily` must equal `totals.user_messages`.
- `totals`: `sessions`, `user_messages`, `agent_messages`, `tool_calls`, `active_days`, `active_hours` (distinct active `YYYY-MM-DD HH` slots), `tokens` (when present), `chars_typed`.
- Milestones: `first{ts}`, `last{ts}`, `latest_night{ts}` (latest event inside `00:00–04:59`), `busiest_day{date,count}`, `longest_streak{start,end,days}`, `longest_session{date,duration_min,messages,tool_calls}`, `peak_tokens{date,count}`.
- Leaderboards: `top_tools`, `top_models`, `top_projects`, `top_languages` as `[{"name": "...", "count": 1}]`.
- Local-only review helpers (stripped automatically by `render.py`): `phrases`, `clause_candidates` (repeated short clauses split by punctuation for agent curation — lightly filtered, no hardcoded filler blacklist), `coverage`, `style`, and optional `keyword_candidates` (when `--keywords` is passed). Always check `coverage` for orphan events or missing months before writing `story.json`.

---

## 3. Narrative & Display Spec (`story.json`)

`meta`, `ui`, `copy`, and `stats_overrides` are embedded into the final HTML — include only reviewed, share-safe text.

```json
{
  "meta": {
    "year": 2026,
    "lang": "zh-CN",
    "title": "2026 Agent Year in Review",
    "user_name": "",
    "agent_name": "Claude",
    "model_name": "Opus 5.5",
    "skin": "editorial",
    "note": "Document date coverage, data sources, timezone, and counting methodology here."
  },
  "ui": {
    "prev": "上一页",
    "next": "下一页",
    "export": "导出海报",
    "labels": {
      "tokens": "Token 消耗",
      "peak_tokens": "单日峰值",
      "active_days": "活跃天数"
    }
  },
  "stats_overrides": {},
  "copy": {
    "order": ["cover","first_meet","numbers","rhythm","calendar","favorites","highlights","phrases","keywords","persona","letter","finale"],
    "cover": {"kicker": "", "title": "", "subtitle": "", "teasers": ["", "", ""]},
    "first_meet": {"kicker": "", "title": "", "body": "", "quote": "", "caption": ""},
    "numbers": {"title": "", "body": "", "notes": {"active_hours": "按活跃整点去重"}},
    "rhythm": {"title": "", "body": "", "night_quote": ""},
    "calendar": {"title": "", "body": "", "streak_note": ""},
    "favorites": {"title": "", "body": "", "columns": ["tools","projects","languages"], "featured": "", "footers": {}},
    "highlights": {"title": "", "items": [{"tag": "", "label": "", "value": "", "note": "", "detail": ""}]},
    "phrases": {"title": "", "body": "", "items": [{"phrase": "", "count": 1, "note": "", "detail": ""}]},
    "keywords": {"title": "", "body": "", "words": [{"text": "", "weight": 3}]},
    "persona": {
      "kicker": "", "name": "", "rarity": "", "emoji": "", "tagline": "",
      "traits": [], "meters": [{"label": "", "value": 50}], "evidence": [], "verdict": ""
    },
    "letter": {"title": "", "greeting": "", "paragraphs": [], "signature": ""},
    "finale": {"title": "", "verdict": "", "quote": "", "quote_meta": "", "meta_right": ""}
  }
}
```

### Key Field Notes

- **`meta`**: `skin` chooses the initial theme (`editorial` | `pop` | `bento` | `noir`). `meta.note` populates the `ⓘ` methodology modal so card bodies stay clean.
- **`ui` & `ui.labels`**: Override any button or metric label. Keep sibling grid labels concise so numbers and captions stay uniform in size. Built-in locales are `zh` and `en`; for other languages, supply translated `ui` and `ui.labels` (preserving `{p}`, `{n}`, `{y}` placeholders).
- **`stats_overrides`**: Replace any of `top_tools`, `top_projects`, `top_languages`, `top_models` (up to 5 `{name, count}` items; pass `[]` to hide a leaderboard). If repurposing `top_languages` for discussion topics, rename `ui.labels.languages` and explain the counting basis in `meta.note`.
- **`copy.order`**: Reorder or omit cards that lack supporting evidence.
- **Quotes (`first_meet.quote`, `rhythm.night_quote`, `finale.quote`)**: Must be verbatim user quotes. Set `rhythm.night_quote` to `""` if you want the `latest_night` timestamp badge on Page 4 without displaying an unrepresentative late-night sentence.
- **Receipt highlight quote (`finale.quote` & `finale.quote_meta`)**: Displayed directly above the barcode on the `1080×1920` receipt poster. Always pick the year's most meaningful or characteristic verbatim quote here (falls back to `rhythm.night_quote`, then `first_meet.quote`).
- **Optional layout hooks**: `calendar.streak_note` overrides the sub-caption inside the streak box on Page 5; `favorites.featured` overrides the featured project name on posters; `finale.meta_right` overrides the top-right caption on Page 12.
