#!/usr/bin/env python3
"""Validate data/prompts.json: required fields, unique slug ids, cover files exist."""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data = json.load(open(os.path.join(ROOT, "data/prompts.json"), encoding="utf-8"))
prompts = data["prompts"] if isinstance(data, dict) else data
REQUIRED = ["id", "title_zh", "category", "model", "aspect_ratio", "prompt_zh", "source", "verified"]
errors, seen = [], set()
for i, p in enumerate(prompts):
    for f in REQUIRED:
        if f not in p or p[f] in ("", None):
            errors.append(f"[{i}] missing {f}")
    pid = p.get("id", "")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", pid or ""):
        errors.append(f"[{i}] bad id slug: {pid!r}")
    if pid in seen:
        errors.append(f"duplicate id: {pid}")
    seen.add(pid)
    cover = p.get("cover")
    if cover and not os.path.exists(os.path.join(ROOT, cover)):
        errors.append(f"{pid}: cover not found: {cover}")
    src = p.get("source", {})
    if src.get("type") == "community" and not (src.get("author") and src.get("url")):
        errors.append(f"{pid}: community entries need source.author and source.url")
if errors:
    print("INVALID:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print(f"OK: {len(prompts)} prompts valid")
