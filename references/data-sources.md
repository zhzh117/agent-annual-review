# Extracting Normalized Events from Local Agent History

Confirm the target year, timezone, accounts, and permitted directories with the user before scanning. Process only the user's own logs. Paths and schemas vary across versions — inspect a small sample of event keys first to verify which records represent genuine human prompts before writing a local adapter. Never print large transcript chunks, tool arguments, or hidden reasoning blocks to stdout.

| Source | Typical Locations | How to Avoid Double-Counting |
|---|---|---|
| **Claude Code** | `~/.claude/projects/<project>/*.jsonl` | Inspect `timestamp`, `sessionId`, and `message.content`. Skip `isMeta`, injected system context, and `tool_result` blocks. Count one tool event per `tool_use` block. Merge streamed chunks belonging to the same assistant turn. Fall back to `~/.claude/history.jsonl` only when full session logs are absent. |
| **Codex** | `$CODEX_HOME/sessions/YYYY/MM/DD/rollout-*.jsonl` and `archived_sessions/` (defaults to `~/.codex`) | Exclude subagents and automated background tasks. Pick **either** `response_item` user messages **or** `event_msg.user_message` per log — never both. Strip environment blocks, auto-attached file headers, system instructions, and interrupt markers. Count only invocation items (`function_call`, `custom_tool_call`), not tool outputs. |
| **Gemini CLI** | `~/.gemini/tmp/<project>/chats/session-*.json` or sibling `logs.json` | Prefer full session JSONs with timestamps and roles; use prompt-only logs only when full sessions are unavailable. Do not expose hashed directory names as project titles. |
| **Antigravity** | `~/.gemini/antigravity/brain/<conversation-id>/.system_generated/logs/` | Read **one** of `transcript_full.jsonl`, `transcript.jsonl`, or chunked files per conversation. Filter for `USER_INPUT` with `source="USER_EXPLICIT"` and extract only the text inside `<USER_REQUEST>`. Attribute models from each `PLANNER_RESPONSE.model`; switching models mid-thread stays one session. |
| **Web Exports & Memory Archives** | User-provided `conversations.json` or Markdown memory folders | For tree-structured exports (e.g., ChatGPT), traverse only the active branch (`current_node` back to root) so sibling edits and shared ancestors aren't counted twice. For daily Markdown memory archives without `HH:MM` timestamps, report verified file/day/branch counts honestly and omit unsupported hourly charts or fabricated totals. |

## Normalization Rules

- **Preserve timestamps first, filter year second**: Cross-year sessions often live inside last year's folder. Never substitute file `mtime` for actual message timestamps unless explicitly working from daily memory files dated by filename.
- **Assign stable session IDs**: Prefix IDs by platform when combining sources (`codex-01`, `claude-01`, `gemini-01`). Check archived copies, forked branches, and migrated headers for duplicate ancestry — identical timestamps or repeated short prompts like `"continue"` alone do not prove duplication.
- **Emit minimal fields**: Keep only the fields defined in [data-schema.md](data-schema.md) §1. Use `lang` or basename/relative `file.py` for language inference; never persist secrets, account emails, raw assistant prose, or sensitive absolute paths in intermediate files.
- **Audit totals before merging**: Verify turn counts per source independently. Never sum cumulative running token counters without differencing against known baselines. Document partial-year coverage or prompt-only sources transparently in `meta.note`.
- **Keep working files in scratch**: Store adapters, `events.jsonl`, and draft `stats.json` in a temporary scratch directory — never inside a folder meant for public sharing or distribution.
