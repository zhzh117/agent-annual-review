# Writing a Report Where the Owner Recognizes Themselves

A great annual review is not twelve charts stapled together — it is a small booklet where, even if you removed the username, the owner would recognize themselves on every page. Read these six principles before drafting `story.json`.

---

## 1. Find the Bookend Arc First

Inspect the **very first recorded prompt** and the **final milestone of the year**, plus one or two pivotal turning points, to find a single thread tying the year together:
- *Example*: If January began with a quick script to parse a spreadsheet and December ended by building a reusable workflow you share with others, that progression is your spine.
- Let that thread echo across the **cover subtitle, Page 2 (First Meet), Page 7 (Highlights), and Page 11 (Letter)** so the 12 pages read like chapters of one story.
- When data is thin, make fewer claims or omit unsupported pages via `copy.order` — never pad or invent.

## 2. Write People and States, Not Static Objects

Keep chapter titles crisp (**8–14 Chinese characters** or **4–8 English words**). Capture **human state, momentum, and contrast** rather than static props or repetitive *"Annual XX"* headers:

| Static / Bureaucratic (Avoid) | Alive & Memorable (Prefer) |
|---|---|
| Nighttime usage statistics (`夜间使用统计`) | Still wide awake at 11 p.m. (`月亮落山前，灵感最清醒`) |
| Top tools and projects (`常用工具与项目`) | Your three sharpest tools (`你最顺手的三件兵器`) |
| Top keywords by count (`高频关键词统计`) | Words you kept coming back to (`这一年反复出现的词`) |
| Revision statistics (`修改次数统计`) | One more round of polish (`再调一点点，直到满意`) |

Read all twelve titles in a row: some should name a moment, some an action, and some leave half a thought for the next card.

## 3. Strict Truthfulness & Zero Bureaucratic Prose

- **Quotation marks mean 100% verbatim**: Every string placed inside `quote`, `night_quote`, `finale.quote`, or quoted inside `highlights` must exist word-for-word in the user's logs. Use `……` / `...` for omissions; remove quotation marks whenever paraphrasing. **Never put invented dialogue into the user's mouth.**
- **Put methodology in `ⓘ` (`meta.note`)**: Log paths, timezones, deduplication rules, and supporting data sources belong in `meta.note`, never cluttering card subtitles with phrases like *"Based on auxiliary exported timestamps..."* or *"Hit count"*.
- **Clean language register**: In Chinese reports, use natural Chinese section headers and badges, keeping only real technical identifiers (`Python`, `edit_file`, `Token`) and the user's actual bilingual catchphrases — avoid gratuitous decorative English slogans.

## 4. The Persona Formula (Revealed on Page 10)

Never pick from a fixed 16-persona table, and never spoil the persona on Page 1. Distill contrast across **Time Rhythm × Working Attitude × Core Craft**:

- **Chinese naming pattern (8–9 characters)**:
  > **`[4-char contrasting attitude]` + `的` + `[2-char time/scene]` + `[2-char modern role]`**
  - *Strong examples*: `嘴硬心软的午夜导演` (*Tough-talking, soft-hearted midnight director*), `温柔较真的早起审稿人` (*Gentle, uncompromising early-bird reviewer*).
  - Use vivid, natural roles people enjoy sharing (`导演`, `主编`, `把关人`, `主理人`, `审稿人`); avoid stiff, coined pseudo-archaic nouns or generic praise (`高效探索者`).
- **English naming pattern (2–5 words)**:
  - Pair a specific behavioral modifier with an editorial/creative role, e.g., *"Midnight Director with Velvet Gloves"*, *"Early-Bird Editor Who Iterates"*.
- **Evidence & Meters**: `meters` (up to 3) must represent genuine `0–100` ratios with real numerators and denominators (not made-up RPG personality scores). `evidence` (up to 3) cites concrete counts and dates. `verdict` is a standalone one-liner that still makes sense when printed alone on the receipt poster.

## 5. Pacing Across the 12 Cards

1. **Cover (`cover`)**: Concrete time span, a before/after hook, and 3 short teasers without spoiling the persona.
2. **First Meet (`first_meet`)**: Distinguish earliest retained log vs. true day one. The timestamp is already on the card — use the body to set the scene.
3. **Numbers (`numbers`)**: Put one or two weighty numbers in the lead sentence; leave the rest to the 6-tile grid. Keep tile labels compact (`Token 消耗` / `Tokens`, `单日峰值` / `Peak daily`, `活跃天数` / `Active days`).
4. **Rhythm (`rhythm`)**: Describe how the user works at their peak hour. Keep `latest_night` for the timestamp badge; if the text of that latest-night message isn't representative, set `night_quote: ""` so only the timestamp badge displays.
5. **Calendar (`calendar`)**: Anchor the longest streak to what was actually happening during those weeks.
6. **Favorites (`favorites`)**: Explain what the tools, branches, or projects built together; use `favorites.footers` for brief unit notes.
7. **Highlights (`highlights`)**: Three bookmark cards for **three concrete decisions or turning points** (e.g., a marathon debugging session or an unbroken sprint week) — never recycle the top-3 stats from Page 3. Keep the 3 `detail` blurbs similar in length (2–3 lines).
8. **Phrases (`phrases`)**: Use **`phrases` (short word packs)** and **`clause_candidates` (repeated short clauses split by punctuation)** together as **raw reference pools — not rigid rules**. You know this user best: decide yourself which entries are forgettable filler (`好的`, `ok`, `请`, `帮我看看`) and which are genuine, recognizable personal habits (attitude, hesitation, pivot, relief, hype, recurring demands).
   - **Soft 5-card balance**: Put the highest-count, crisp, representative catchphrase (≤ 8 CJK chars / ≤ 3 words) in the NO.1 hero slot. For NO.2–NO.5, aim for a lively mix such as **2 short clauses + 2 contrasting short words** (e.g., `"还是不行啊"` alongside `"不对"` / `"谢谢"`), falling back gracefully to all short words when clause candidates are sparse.
   - **Truthfulness rule**: Whatever appears on a card must be a **verbatim** phrase or clause with its exact message count from `stats.json` — never paraphrase or invent counts. Catch the user's conversational temperament in one wry sentence.
9. **Keywords (`keywords`)**: 15–20 distinctive domain nouns and verbs weighted `1–5` (keep weight-5 focal words short).
10. **Persona (`persona`)**: The climax reveal — title, tagline, 4 concise trait chips, 3 real ratio meters, and 3 verifiable bullets.
11. **Letter (`letter`)**: Write like a real partner flipping through a shared notebook — **never** like a corporate thank-you card or generic AI pep talk:
    - **Avoid clichés**: skip stiff greetings like `展信佳` unless the user is genuinely literary/formal, and avoid slogans like *"thank you for never settling"*, *"we'll build an even brighter future together"*, or *"what an unforgettable year"*.
    - **Match the user's voice**: blunt/terse geek → short sentences and dry warmth (like a colleague's year-end DM); playful/emoji user → relaxed postcard tone; calm researcher/writer → restrained literary prose.
    - **Use the 3-beat grounded structure (~2–3 short lines per paragraph)**:
      1. *Scene*: return to the tiny action of the very first prompt (no big totals);
      2. *Texture*: mention one specific habit or tug-of-war (e.g., blunt `"不对"`s followed by a late-night `"谢谢"`) with affectionate, light humour;
      3. *Soft landing*: one plain, user-specific wish that echoes their own phrasing and leaves room to breathe.
    - Adapt any seasonal subtitle to the actual date (omit the season if mid-year or unknown). Check line wraps so no paragraph ends with a 1–2 character widow line.
12. **Finale & Receipt (`finale`)**: `finale.title` headers the bento card; **`finale.quote`** (with `finale.quote_meta`) selects the **most meaningful highlight quote of the year** for the slot directly above the 9:16 receipt barcode — choose the line the user would be proudest to share, rather than defaulting to `latest_night`.

## 6. Typography & Alignment Checklist

Before delivering, inspect all 12 cards and the exported receipt PNG visually:
- **Uniform font size per module**: Every number and label inside a shared grid (Page 3 6-grid, Page 7 3-cards, Page 12 4-tiles) must render at the exact same font size. Shorten long labels rather than shrinking one cell.
- **Horizontally locked dashed dividers**: Dashed divider lines inside side-by-side cards (Page 3 rows, Page 6 columns, Page 7 bookmark cards) must align at the exact same pixel height.
- **Receipt completeness**: Verify all 11 metric rows, top 3 phrases, total row, persona & tilted seal stamp (line break inside the stamp must not leave a grammatical particle like `的` orphaned at the start of line 2), the highlight quote above the barcode, and clean `1080×1920` margins.
