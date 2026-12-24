#!/usr/bin/env python3
"""Aggregate one person's normalized agent history. See references/data-schema.md.

    python aggregate.py events.jsonl --year 2026 --tz +08:00 --out stats.json

Reads local JSONL only. No raw prompts, session identifiers, titles or paths
are copied into the output. Keyword candidates and project labels are opt-in.
"""
import argparse
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from statistics import median


def parse_offset(s):
    match = re.fullmatch(r"([+-])([0-9]{1,2})(?::?([0-9]{2}))?", s.strip())
    if not match:
        raise ValueError("expected an offset such as +08:00")
    hours, minutes = int(match[2]), int(match[3] or 0)
    if hours > 23 or minutes >= 60:
        raise ValueError("invalid UTC offset")
    sign = 1 if match[1] == "+" else -1
    return timezone(sign * timedelta(hours=hours, minutes=minutes))


def parse_ts(value, tz):
    """Return local wall-clock time. ISO input without an offset is already local."""
    if isinstance(value, bool):
        raise ValueError("invalid timestamp")
    if isinstance(value, (int, float)) or re.fullmatch(r"[0-9]{9,13}(?:[.][0-9]+)?", str(value)):
        stamp = float(value)
        dt = datetime.fromtimestamp(stamp / 1000 if stamp > 1e11 else stamp, timezone.utc)
    else:
        s = str(value).strip().replace("Z", "+00:00")
        if not re.match(r"[0-9]{4}-[0-9]{2}-[0-9]{2}[T ][0-9]{2}:[0-9]{2}", s):
            raise ValueError("timestamp must include time of day")
        # Python <3.11 accepts only millisecond or microsecond fractions.
        s = re.sub(r"[.]([0-9]+)", lambda m: "." + m[1][:6].ljust(6, "0"), s, count=1)
        dt = datetime.fromisoformat(s)
        if dt.tzinfo is None:
            return dt
    return dt.astimezone(tz).replace(tzinfo=None)


CJK_RE = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uac00-\ud7af]")
LATIN_RE = re.compile(r"[A-Za-z]")
EMOJI_RE = re.compile(
    "[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F02F\U0001F900-\U0001F9FF]"
)
WORD_RE = re.compile(r"[A-Za-z][A-Za-z0-9_\-\+\.#]{2,}")
CJK_RUN_RE = re.compile(r"[\u4e00-\u9fff]{2,}")

EN_STOP = set("""
the and for you that this with are can not but have was what when how why its it's from your
just like into then than them they there their here also please make sure need want use using
should would could will about some more any all one two get got let lets out now new add file
files code run fix error does did done don't dont yes okay ok sure thanks thank very really
which where who been being has had his her our ours over only same such too each other them
http https www com html json true false null none """.split())

ZH_STOP = set("""
一个 这个 那个 我们 你们 他们 可以 什么 怎么 没有 就是 不是 现在 然后 帮我 一下 还是 如果
因为 所以 但是 这样 那样 已经 需要 应该 这里 那里 时候 知道 觉得 看看 一些 东西 问题 进行
的话 之后 之前 里面 下面 上面 这些 那些 自己 为什么 是不是 有没有 能不能 我想 你能 你可以
帮忙 一样 其实 这么 那么 还有 以及 或者 而且 一直 不要 不能 可能 每个 所有
""".split())

DEFAULT_PHRASES = [
    {"key": "thanks", "patterns": ["谢谢", "感谢", "多谢", "辛苦", "thanks", "thank you", "thx", "ty", "ありがとう", "감사"]},
    {"key": "redo", "patterns": ["不对", "错了", "重来", "重新", "不是这样", "还是不行", "wrong", "try again", "redo", "doesn't work", "not working", "still broken"]},
    {"key": "continue", "patterns": ["继续", "接着", "go on", "continue", "keep going", "proceed", "go ahead"]},
    {"key": "praise", "patterns": ["牛", "厉害", "太棒", "完美", "好用", "nice", "great", "awesome", "perfect", "amazing", "love it", "lgtm"]},
    {"key": "please", "patterns": ["麻烦", "拜托", "please", "pls", "plz"]},
    {"key": "hurry", "patterns": ["快点", "赶紧", "急", "asap", "quickly", "hurry"]},
    {"key": "laugh", "patterns": ["哈哈", "hhh", "233", "笑死", "lol", "lmao", "haha", "😂", "🤣"]},
    {"key": "sorry", "patterns": ["抱歉", "不好意思", "sorry", "my bad"]},
]

EXT_LANG = {
    ".py": "Python", ".ipynb": "Python", ".js": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript",
    ".jsx": "JavaScript", ".ts": "TypeScript", ".tsx": "TypeScript", ".go": "Go", ".rs": "Rust",
    ".java": "Java", ".kt": "Kotlin", ".swift": "Swift", ".c": "C", ".h": "C", ".cc": "C++",
    ".cpp": "C++", ".hpp": "C++", ".cs": "C#", ".rb": "Ruby", ".php": "PHP", ".scala": "Scala",
    ".dart": "Dart", ".lua": "Lua", ".r": "R", ".sql": "SQL", ".sh": "Shell", ".bash": "Shell",
    ".zsh": "Shell", ".ps1": "PowerShell", ".html": "HTML", ".css": "CSS", ".scss": "CSS",
    ".vue": "Vue", ".svelte": "Svelte", ".md": "Markdown", ".mdx": "Markdown", ".json": "JSON",
    ".yaml": "YAML", ".yml": "YAML", ".toml": "TOML", ".tex": "LaTeX", ".m": "MATLAB",
}


def compile_phrase(p):
    if CJK_RE.search(p) or EMOJI_RE.search(p) or not re.search(r"[A-Za-z]", p):
        return re.compile(re.escape(p))
    return re.compile(r"(?<![A-Za-z])" + re.escape(p) + r"(?![A-Za-z])", re.IGNORECASE)


CLAUSE_SPLIT_RE = re.compile(r"[\n\r。！？；，、,.!?;:：]+")
CLAUSE_NOISE_RE = re.compile(r"[`/\\{}<>=\[\]]|https?://", re.IGNORECASE)


def clause_candidates(texted, limit=40):
    """Mine repeated short clauses as local reference material for the agent.

    Intentionally light on filtering: the agent decides what is mere filler
    versus a genuine, recognizable personal catchphrase for this specific user.
    Counts distinct messages containing each clause.
    """
    counts = Counter()
    for e in texted:
        seen_in_msg = set()
        for raw in CLAUSE_SPLIT_RE.split(e["text"]):
            c = raw.strip(" \t\"'“”‘’()（）")
            if not c or CLAUSE_NOISE_RE.search(c):
                continue
            digits = sum(ch.isdigit() for ch in c)
            if len(c) and digits / len(c) > 0.4:
                continue
            if CJK_RE.search(c):
                if not 3 <= len(c) <= 14:
                    continue
            else:
                words = c.split()
                if not (2 <= len(words) <= 6 and 6 <= len(c) <= 32):
                    continue
            key = c.lower() if not CJK_RE.search(c) else c
            if key not in seen_in_msg:
                seen_in_msg.add(key)
                counts[c] += 1
    if not counts:
        return []
    adaptive_min = max(3, int(len(texted) * 0.005))
    picked = [(k, v) for k, v in counts.most_common() if v >= adaptive_min]
    if len(picked) < 5:
        picked = [(k, v) for k, v in counts.most_common() if v >= 3]
    return [{"clause": k, "count": v} for k, v in picked[:limit]]


def keyword_candidates(texted):
    words = Counter()
    for e in texted:
        t = e["text"]
        for w in WORD_RE.findall(t):
            wl = w.lower().strip(".-")
            if wl not in EN_STOP and not wl.isdigit() and len(wl) >= 3:
                words[wl] += 1
        for run in CJK_RUN_RE.findall(t):
            for n in range(2, 7):
                for i in range(len(run) - n + 1):
                    g = run[i:i + n]
                    if g not in ZH_STOP:
                        words[g] += 1
    # drop CJK n-grams that are mostly just fragments of a longer frequent gram
    pool = dict((w, c) for w, c in words.most_common(3000) if c >= 2)
    suppressed = set()
    for w, c in pool.items():
        if len(w) < 3 or not CJK_RE.search(w):
            continue
        for n in range(2, len(w)):
            for i in range(len(w) - n + 1):
                sub = w[i:i + n]
                if sub in pool and c >= 0.85 * pool[sub]:
                    suppressed.add(sub)
    keep = [(w, c) for w, c in sorted(pool.items(), key=lambda kv: -kv[1]) if w not in suppressed]
    return [{"term": w, "count": c} for w, c in keep[:80]]


def phrase_counts(texted, packs):
    """Count messages containing each literal. Never assign a group's sum to one phrase."""
    results = []
    if not isinstance(packs, list):
        raise ValueError("phrase packs must be a JSON array")
    for pack in packs:
        if not isinstance(pack, dict) or not isinstance(pack.get("key"), str):
            raise ValueError("each phrase pack requires a key")
        patterns = pack.get("patterns")
        if not isinstance(patterns, list) or not all(isinstance(p, str) and p.strip() for p in patterns):
            raise ValueError("patterns must be an array of non-empty strings")
        counts = Counter()
        for p in patterns:
            rx = compile_phrase(p)
            matches = sum(bool(rx.search(e["text"])) for e in texted)
            if matches:
                counts[p] = matches
        if counts:
            term, count = counts.most_common(1)[0]
            results.append(dict(key=pack["key"], top_variant=term, count=count, variants=dict(counts)))
    return sorted(results, key=lambda row: -row["count"])


def style_signals(texted):
    if not texted:
        return {}
    texts = [e["text"] for e in texted]
    lengths = [len(t) for t in texts]
    cjk = sum(len(CJK_RE.findall(t)) for t in texts)
    latin = sum(len(LATIN_RE.findall(t)) for t in texts)
    emojis = Counter(emo for t in texts for emo in EMOJI_RE.findall(t))

    def ratio(rx):
        return round(sum(bool(rx.search(t)) for t in texts) / len(texts), 3)

    return {
        "avg_msg_chars": round(sum(lengths) / len(lengths), 1),
        "median_msg_chars": median(lengths),
        "cjk_ratio": round(cjk / (cjk + latin), 3) if cjk + latin else None,
        "emoji_msg_ratio": ratio(EMOJI_RE),
        "top_emojis": [k for k, _ in emojis.most_common(8)],
        "question_ratio": ratio(re.compile(r"[?？]")),
        "exclaim_ratio": ratio(re.compile(r"[!！]")),
    }


def top(values, n=8):
    """Limit label length and reject path separators. Review names before rendering."""
    labels = Counter(v.strip() for v in values if isinstance(v, str)
                     and re.fullmatch(r"[\w .+#()·-]{1,60}", v) and v.strip())
    return [{"name": k, "count": v} for k, v in labels.most_common(n)]


def load_events(paths, tz, year):
    events, seen, skipped = [], set(), Counter()
    for path in dict.fromkeys(Path(p) for p in paths):
        with path.open(encoding="utf-8-sig") as f:
            for line in f:
                if not line.strip():
                    continue
                try:
                    e = json.loads(line)
                    dt = parse_ts(e["ts"], tz)
                    if dt.year != year:
                        continue
                    if e["role"] not in ("user", "assistant", "tool"):
                        raise ValueError()
                    if not isinstance(e["session"], str) or not e["session"].strip():
                        raise ValueError()
                    if e.get("text") is not None and not isinstance(e["text"], str):
                        raise ValueError()
                    if e.get("id") is not None:
                        if not isinstance(e["id"], str) or not e["id"].strip():
                            raise ValueError()
                        key = (e["session"], e["id"])
                        if key in seen:
                            skipped["duplicates"] += 1
                            continue
                        seen.add(key)
                except (ValueError, TypeError, KeyError, OSError, OverflowError):
                    skipped["invalid"] += 1
                    continue
                tokens = e.get("tokens")
                if tokens is not None and (type(tokens) is not int or tokens < 0):
                    skipped["invalid_tokens"] += 1
                    tokens = None
                lang = e.get("lang") or EXT_LANG.get(Path(str(e.get("file", ""))).suffix.lower())
                events.append(dict(dt=dt, session=e["session"], role=e["role"], tokens=tokens,
                                   text=(e.get("text") or "").strip() if e["role"] == "user" else "",
                                   tool=e.get("tool"), model=e.get("model"), lang=lang,
                                   project=e.get("project")))
    return events, skipped


def calendar_stats(users):
    times = [e["dt"] for e in users]
    daily = Counter(dt.date() for dt in times)
    hourly = Counter(dt.hour for dt in times)
    weekday = Counter(dt.weekday() for dt in times)
    monthly = Counter(dt.month for dt in times)
    busy, n = daily.most_common(1)[0]
    best = run = 0
    prev = None
    for day in daily:
        run = run + 1 if prev and (day - prev).days == 1 else 1
        if run > best:
            best, end = run, day
        prev = day

    def moment(dt):
        return {"ts": dt.isoformat(timespec="minutes")} if dt else None

    # Order the night across midnight, from 22:00 to 04:59.
    night = max((dt for dt in times if dt.hour >= 22 or dt.hour < 5),
                key=lambda dt: ((dt.hour + 2) % 24, dt.minute), default=None)
    morning = min((dt for dt in times if 5 <= dt.hour < 12), key=datetime.time, default=None)
    return {
        "first": moment(times[0]),
        "last": moment(times[-1]),
        "latest_night": moment(night),
        "earliest_morning": moment(morning),
        "daily": {d.isoformat(): count for d, count in daily.items()},
        "hourly": [hourly[h] for h in range(24)],
        "weekday": [weekday[w] for w in range(7)],
        "monthly": [monthly[m] for m in range(1, 13)],
        "peak_hour": max(range(24), key=hourly.__getitem__),
        "peak_weekday": max(range(7), key=weekday.__getitem__),
        "peak_month": max(range(1, 13), key=monthly.__getitem__),
        "busiest_day": {"date": busy.isoformat(), "count": n},
        "longest_streak": {"days": best, "start": (end - timedelta(days=best - 1)).isoformat(),
                           "end": end.isoformat()},
    }


def session_stats(group):
    start = group[0]["dt"]
    roles = Counter(e["role"] for e in group)
    return dict(date=start.date().isoformat(), start=start.isoformat(timespec="minutes"),
                user_messages=roles["user"], messages=roles["user"] + roles["assistant"],
                tool_calls=roles["tool"],
                duration_min=round((group[-1]["dt"] - start).total_seconds() / 60))


def aggregate(events, year, phrase_packs=DEFAULT_PHRASES, *, projects=False, keywords=False):
    events = sorted(events, key=lambda e: e["dt"])
    users = [e for e in events if e["role"] == "user"]
    if not users:
        raise ValueError(f"No valid user messages for {year}. Check ts, session, role and timezone.")
    texted = [e for e in users if e["text"]]
    # Include only sessions in which this person spoke during the selected year.
    sessions = {e["session"] for e in users}
    groups = defaultdict(list)
    for e in events:
        if e["session"] in sessions:
            groups[e["session"]].append(e)
    included = [e for group in groups.values() for e in group]
    tools = [e for e in included if e["role"] == "tool"]
    replies = [e for e in included if e["role"] == "assistant"]
    token_values = [e["tokens"] for e in replies if e["tokens"] is not None]
    daily_tokens = Counter()
    if token_values and len(token_values) == len(replies):
        for event in replies:
            daily_tokens[event["dt"].date().isoformat()] += event["tokens"]
    per_session = [session_stats(group) for group in groups.values()]
    calendar = calendar_stats(users)
    stats = {
        "year": year,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "totals": {
            "sessions": len(groups), "user_messages": len(users), "agent_messages": len(replies),
            "tool_calls": len(tools), "active_days": len(calendar["daily"]),
            "active_hours": len({(e["dt"].date(), e["dt"].hour) for e in users}),
            "tokens": sum(token_values) if token_values and len(token_values) == len(replies) else None,
            "chars_typed": sum(len(e["text"]) for e in texted),
        },
        **calendar,
        "daily_tokens": dict(sorted(daily_tokens.items())),
        "peak_tokens": (dict(zip(("date", "count"), daily_tokens.most_common(1)[0]))
                        if daily_tokens else None),
        "longest_session": max(per_session, key=lambda s: (s["duration_min"], s["messages"])),
        "most_iterated_session": max(per_session, key=lambda s: s["user_messages"]),
        "top_tools": top(e["tool"] for e in tools),
        "top_models": top((e["model"] for e in replies), 6),
        "top_projects": [],
        "top_languages": top((e["lang"] for e in included), 6),
        "phrases": phrase_counts(texted, phrase_packs),
        "clause_candidates": clause_candidates(texted),
        "style": style_signals(texted),
        "coverage": {"text_messages": len(texted), "token_replies": len(token_values),
                     "orphan_events": len(events) - len(included)},
    }
    if projects:
        stats["top_projects"] = top((next((e["project"] for e in group if e["project"]), None)
                                     for group in groups.values()), 6)
    if keywords:
        stats["keyword_candidates"] = keyword_candidates(texted)
    return stats


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", type=Path, nargs="+", help="normalized UTF-8 JSONL file(s)")
    ap.add_argument("--year", type=int, default=datetime.now().year)
    ap.add_argument("--out", type=Path, default=Path("stats.json"))
    ap.add_argument("--tz", help="UTC offset, e.g. +08:00 or --tz=-05:00 (default: system local)")
    ap.add_argument("--phrases", type=Path, help="JSON array of {key, patterns[]} to replace defaults")
    ap.add_argument("--extra-phrases", type=Path, help="append phrase packs to the supplied set")
    ap.add_argument("--projects", action="store_true", help="include reviewed project aliases")
    ap.add_argument("--keywords", action="store_true", help="include private keyword candidates")
    a = ap.parse_args()
    try:
        paths = [p.resolve() for p in a.inputs]
        if any(p and p.resolve() == a.out.resolve() for p in paths + [a.phrases, a.extra_phrases]):
            ap.error("Choose an output path distinct from the inputs.")
        tz = parse_offset(a.tz) if a.tz else None
        packs = json.loads(a.phrases.read_text(encoding="utf-8-sig")) if a.phrases else DEFAULT_PHRASES
        if a.extra_phrases:
            extra = json.loads(a.extra_phrases.read_text(encoding="utf-8-sig"))
            if not isinstance(packs, list) or not isinstance(extra, list):
                ap.error("Phrase packs must be JSON arrays.")
            packs = packs + extra
        events, skipped = load_events(paths, tz, a.year)
        stats = aggregate(events, a.year, packs, projects=a.projects, keywords=a.keywords)
        stats["coverage"].update(timezone=a.tz or "local", skipped=dict(skipped))
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except (ValueError, OSError) as exc:
        ap.error(str(exc))
    t = stats["totals"]
    print(f"{t['sessions']} sessions, {t['user_messages']} user messages, {t['active_days']} active days. "
          f"Coverage: {stats['coverage']}")


if __name__ == "__main__":
    main()
