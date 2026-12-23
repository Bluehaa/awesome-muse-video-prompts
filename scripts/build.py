#!/usr/bin/env python3
"""Generate README.md, topics/*.md and index.html from data/prompts.json.

Run after editing prompts:  python3 scripts/build.py
"""
import html
import json
import os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data = json.load(open(os.path.join(ROOT, "data/prompts.json"), encoding="utf-8"))
prompts = data["prompts"] if isinstance(data, dict) else data
by_cat = defaultdict(list)
for p in prompts:
    by_cat[p["category"]].append(p)


def entry_md(p, prefix=""):
    src = p.get("source", {})
    if src.get("type") == "community":
        credit = f" · 来源: [{src.get('author')}]({src.get('url')})"
    else:
        credit = " · 原创"
    ref = " · 需参考图" if p.get("reference_image_required") else ""
    cover = f"\n\n![{p['title_zh']}]({prefix}{p['cover']})" if p.get("cover") else ""
    parts = [
        f"### {p['title_zh']}{cover}",
        f"`{p['model']}` · `{p['aspect_ratio']}` · {p.get('duration_sec', '?')}s{ref}{credit}"
        f" · 状态: {p['verified'].get('status', 'draft')}",
        f"**中文提示词**\n\n```text\n{p['prompt_zh']}\n```",
    ]
    if p.get("prompt_en"):
        parts.append(f"**English**\n\n```text\n{p['prompt_en']}\n```")
    if p.get("negative_prompt"):
        parts.append(f"**负面提示词**: `{p['negative_prompt']}`")
    return "\n\n".join(parts)


# topics/*.md
os.makedirs(os.path.join(ROOT, "topics"), exist_ok=True)
for cat, items in sorted(by_cat.items()):
    body = f"# {cat} ({len(items)})\n\n" + "\n\n---\n\n".join(entry_md(p, "../") for p in items) + "\n"
    open(os.path.join(ROOT, "topics", cat + ".md"), "w", encoding="utf-8").write(body)

# README.md
toc = "\n".join(
    f"- [{cat}](topics/{cat}.md) — {len(items)} 条" for cat, items in sorted(by_cat.items())
)
readme = f"""# ✨ Awesome Muse Video Prompts

真人视频提示词资源库：每条带封面、参数、来源和复现状态，挑一个抄作业即可。
A curated library of realistic Muse Video prompts with covers, parameters, sources and verification status.

**{len(prompts)} prompts** · [在线搜索画廊](index.html) · [贡献指南](CONTRIBUTING.md)

## 分类 / Categories

{toc}

## 全部提示词 / All prompts

""" + "\n\n---\n\n".join(entry_md(p) for p in prompts) + """

## 说明

- 社区条目均标注原作者并回链原帖，权利归原作者所有；如需下架请开 issue。
- `verified` 表示维护者亲自跑通复现过，`draft` 为待验证。
- 本仓库与 Meta 无关。
"""
open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8").write(readme)

# index.html — single-file searchable gallery (GitHub Pages ready)
cards = ""
for p in prompts:
    search_text = (p["title_zh"] + " " + p.get("title_en", "") + " " + " ".join(p.get("tags", []))).lower()
    cards += (
        f'<article class="card" data-cat="{html.escape(p["category"])}" '
        f'data-text="{html.escape(search_text)}">'
        f'<img src="{html.escape(p.get("cover", ""))}" alt="">'
        f"<h3>{html.escape(p['title_zh'])}</h3>"
        f'<p class="meta">{html.escape(p["model"])} · {html.escape(p["aspect_ratio"])}'
        f" · {p.get('duration_sec', '?')}s · {html.escape(p['verified'].get('status', 'draft'))}</p>"
        f"<pre>{html.escape(p['prompt_zh'])}</pre>"
        "<button onclick=\"navigator.clipboard.writeText(this.previousElementSibling.innerText);"
        "this.textContent='已复制 ✓'\">复制提示词</button></article>"
    )
cats = "".join(f'<option value="{c}">{c}</option>' for c in sorted(by_cat))
page = f"""<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Awesome Muse Video Prompts</title>
<style>
body{{font-family:system-ui,sans-serif;margin:0;padding:20px;background:#111;color:#eee}}
.bar{{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:16px}}
input,select{{padding:10px;border-radius:8px;border:1px solid #444;background:#1c1c1c;color:#eee}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px}}
.card{{background:#1c1c1c;border:1px solid #333;border-radius:12px;padding:12px}}
.card img{{width:100%;aspect-ratio:9/16;object-fit:cover;border-radius:8px;background:#333}}
pre{{white-space:pre-wrap;font-size:13px;color:#ccc;max-height:160px;overflow:auto}}
button{{padding:8px 14px;border:0;border-radius:8px;background:#c86b98;color:#fff;cursor:pointer}}
.meta{{color:#999;font-size:13px}}
</style></head><body>
<h1>✨ Awesome Muse Video Prompts</h1>
<div class="bar"><input id="q" placeholder="搜索标题/标签…" oninput="f()">
<select id="c" onchange="f()"><option value="">全部分类</option>{cats}</select></div>
<div class="grid">{cards}</div>
<script>
function f(){{const q=document.getElementById('q').value.toLowerCase(),c=document.getElementById('c').value;
document.querySelectorAll('.card').forEach(el=>{{
el.style.display=(!c||el.dataset.cat===c)&&el.dataset.text.includes(q)?'':'none'}})}}
</script>
</body></html>"""
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(page)
print(f"Built README.md, {len(by_cat)} topic files, index.html from {len(prompts)} prompts")
