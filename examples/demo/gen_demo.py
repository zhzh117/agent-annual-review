"""Generate a synthetic but realistic year of agent history for the demo."""
import json, random
from datetime import datetime, timedelta

rnd = random.Random(2026)
PROJECTS = [("agent-annual-review", 6), ("shop-miniapp", 9), ("blog-nextjs", 5), ("data-pipeline", 4),
            ("ppt-generator", 3), ("leetcode", 2), ("home-nas", 2), ("thesis-paper", 3)]
FILES = {"agent-annual-review": ["SKILL.md", "scripts/aggregate.py", "assets/template.html"],
         "shop-miniapp": ["pages/index.vue", "api/order.ts", "utils/pay.ts", "app.css"],
         "blog-nextjs": ["app/page.tsx", "components/Post.tsx", "next.config.js"],
         "data-pipeline": ["etl/clean.py", "etl/load.py", "sql/report.sql"],
         "ppt-generator": ["main.py", "templates/theme.json"],
         "leetcode": ["solution.cpp", "solution.py"],
         "home-nas": ["docker-compose.yml", "backup.sh"],
         "thesis-paper": ["main.tex", "refs.bib", "plot.py"]}
MODELS = [("Claude Opus 5.5", 46), ("Gemini 3.5 Pro", 30), ("Claude Sonnet 5", 14), ("GPT-5.5", 10)]
TOOLS = [("edit_file", 30), ("run_command", 26), ("read_file", 22), ("search_web", 8), ("write_file", 9), ("grep_search", 5)]
MSGS = ["帮我修一下这个bug", "go claude", "不对，重来", "谢谢！", "这个报错啥意思", "能不能优化下性能", "继续",
        "nice 太棒了", "部署到vercel", "帮我写个skill", "为什么会这样？", "还是不行啊", "ok 继续", "这个ui丑了点，改好看点",
        "用中文回答我", "帮我review一下代码", "加个暗黑模式", "跑一下测试", "哈哈哈可以", "牛啊", "小程序支付回调又挂了",
        "帮我写周报", "ppt再精简一点", "论文的图帮我画一下", "docker起不来了", "数据清洗脚本跑太慢了", "不是这样的，我意思是横屏",
        "谢谢claude", "完美", "do u understand what i mean?", "帮我搜一下最新的文档", "commit一下", "这个函数重构下",
        "nas备份脚本写一个", "继续继续", "有点卡，看看哪里慢", "这块逻辑不对", "帮我解释下这段代码", "好用！", "上线！"]

def pick(pairs):
    tot = sum(w for _, w in pairs); x = rnd.uniform(0, tot)
    for v, w in pairs:
        x -= w
        if x <= 0: return v
    return pairs[-1][0]

out = []
d = datetime(2026, 1, 3)
end = datetime(2026, 12, 23)
sid = 0
first = True
while d <= end:
    month_boost = 1.4 if d.month in (3, 4, 11, 12) else 1.0
    p_active = (0.62 if d.weekday() < 5 else 0.5) * month_boost
    if 140 <= d.timetuple().tm_yday <= 175:  # a sprint: long streak
        p_active = 1.0
    if first or rnd.random() < min(p_active, 0.97):
        for _ in range(rnd.choice([1, 1, 2, 2, 3])):
            sid += 1
            proj = pick(PROJECTS)
            hour = pick([(9, 3), (10, 5), (11, 4), (14, 4), (15, 4), (16, 3), (20, 5), (21, 7), (22, 9), (23, 10), (0, 6), (1, 4), (2, 2)])
            t = d.replace(hour=hour, minute=rnd.randrange(60))
            if first:
                t = d.replace(hour=21, minute=14)
            if hour < 5:
                t += timedelta(days=0)
            model = pick(MODELS)
            n = max(2, int(rnd.expovariate(1 / 9)))
            if d.strftime("%m-%d") == "11-18":
                n = 96  # the busiest day
            for i in range(n):
                txt = MSGS[rnd.randrange(len(MSGS))]
                if first and i == 0:
                    txt = "hi，帮我把这个python脚本改成能批量处理excel的版本"
                out.append({"ts": t.isoformat() + "+08:00", "session": f"s{sid}", "role": "user", "text": txt, "project": proj,
                            **({"title": f"{proj}: {MSGS[rnd.randrange(len(MSGS))]}"} if i == 0 else {})})
                t += timedelta(seconds=rnd.randint(20, 90))
                for _ in range(rnd.choice([0, 1, 2, 3, 4, 6, 8])):
                    out.append({"ts": t.isoformat() + "+08:00", "session": f"s{sid}", "role": "tool", "tool": pick(TOOLS),
                                "file": rnd.choice(FILES[proj]), "project": proj})
                    t += timedelta(seconds=rnd.randint(3, 25))
                out.append({"ts": t.isoformat() + "+08:00", "session": f"s{sid}", "role": "assistant", "model": model,
                            "tokens": rnd.randint(800, 9000)})
                t += timedelta(seconds=rnd.randint(30, 400))
            first = False
    d += timedelta(days=1)

# the latest-night moment
out.append({"ts": "2026-04-17T03:47:00+08:00", "session": "night", "role": "user", "text": "小程序支付回调又挂了，救命", "project": "shop-miniapp"})
with open("events.jsonl", "w", encoding="utf-8") as f:
    for e in out:
        f.write(json.dumps(e, ensure_ascii=False) + "\n")
print(len(out), "events")
