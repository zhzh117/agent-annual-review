"""Render a reviewed story as a single offline file. Only export display fields."""
import argparse
from html import escape
import json
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "template.html"
MARKER = "/*__WRAPPED_DATA__*/null"
RANKS = ("top_tools", "top_projects", "top_languages", "top_models")


def select(record, fields):
    return {k: record[k] for k in fields.split() if record.get(k) is not None}


def public_stats(stats, overrides):
    out = select(stats, "year hourly daily peak_hour")
    out["totals"] = select(stats["totals"], "sessions user_messages agent_messages tool_calls active_days active_hours tokens chars_typed")
    for k, fields in {
        "first": "ts", "last": "ts", "latest_night": "ts",
        "peak_tokens": "date count", "busiest_day": "date count", "longest_streak": "start end days",
        "longest_session": "date duration_min messages tool_calls"
    }.items():
        if stats.get(k):
            out[k] = select(stats[k], fields)
    for k in RANKS:
        # Expose only the five displayed entries, never path or per-event metadata.
        values = overrides.get(k, stats.get(k, []))
        if values:
            out[k] = [select(v, "name count") for v in values[:5]]
    return out


def render(stats, story, output, template=TEMPLATE):
    meta = story["meta"]
    year = int(stats["year"])
    if year != int(meta.get("year", year)) or not 1000 <= year <= 9999:
        raise ValueError("Stats and story must describe the same four-digit year")
    lang = meta.get("lang", "zh-CN")
    if not lang.lower().startswith(("zh", "en")) and not story.get("ui", {}).get("labels"):
        raise ValueError("Provide translated ui and ui.labels for " + lang)
    if not story.get("copy"):
        raise ValueError("Missing story.copy")
    data = {"stats": public_stats(stats, story.get("stats_overrides", {})),
            "meta": select(meta, "year lang title user_name agent_name model_name skin note"),
            "copy": story["copy"], "ui": story.get("ui", {})}
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    payload = payload.replace("<", r"\u003c").replace("\u2028", r"\u2028").replace("\u2029", r"\u2029")
    html = Path(template).read_text(encoding="utf-8")
    if html.count(MARKER) != 1:
        raise ValueError("Expected a single template marker")
    html = html.replace(MARKER, payload, 1)
    html = html.replace("<html>", '<html lang="' + escape(lang) + '">', 1)
    title = meta.get("title") or str(year)
    html = html.replace("<title>Agent Year in Review</title>", "<title>" + escape(title) + "</title>", 1)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(html, encoding="utf-8")
    print(f"OK {output} ({output.stat().st_size // 1024} KiB)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stats", type=Path, required=True)
    parser.add_argument("--story", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("report.html"))
    parser.add_argument("--template", type=Path, default=TEMPLATE)
    opts = parser.parse_args()
    if opts.out.resolve() in {p.resolve() for p in (opts.template, opts.stats, opts.story)}:
        parser.error("Use a separate output HTML path")
    render(json.loads(opts.stats.read_text(encoding="utf-8-sig")),
           json.loads(opts.story.read_text(encoding="utf-8-sig")), opts.out, opts.template)
