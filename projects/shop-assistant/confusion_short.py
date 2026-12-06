#!/usr/bin/env python3
"""Robustness to similar items: does the assistant find exactly the type asked for."""
import json
import os
import random
import re

BASE = "/srv/media/projects/shop-assistant"
docs = [json.loads(l) for l in open(os.path.join(BASE, "docs.jsonl"), encoding="utf-8")]
products = [d for d in docs if d["kind"] == "product"]


def group_key(name):
    """First meaningful block of name: variety/type up to comma and details."""
    base = name.split(",")[0].strip().lower()
    base = re.sub(r"\s+(starter|adult|kid|rooted|rooted)\b.*$", "", base)
    return base


groups = {}
for p in products:
    groups.setdefault(group_key(p["title"]), []).append(p)

multi = {k: v for k, v in groups.items() if len(v) >= 3}
print("groups of similar products:", len(multi), "| largest:", max(len(v) for v in multi.values()))

import importlib
retrieve = importlib.import_module("retrieve")
idx = retrieve.Index()

rnd = random.Random(5)
cases = []
for key, items in multi.items():
    pick = rnd.choice(items)
    parts = [x.strip() for x in pick["title"].split(",") if x.strip()]
    short = parts[1] if len(parts) > 1 else parts[0]
    cases.append({"q": f"Is there {short}?", "gold": pick["id"], "group": key,
                  "n_in_group": len(items)})
rnd.shuffle(cases)
cases = cases[:40]

top1 = top5 = 0
confused = []
for c in cases:
    hits = idx.search(c["q"], 5)
    ids = [d["id"] for d, _ in hits]
    if ids and ids[0] == c["gold"]:
        top1 += 1
    if c["gold"] in ids:
        top5 += 1
    else:
        titles = [d["title"] for d, _ in hits[:2]]
        confused.append({"q": c["q"], "gold_title": next(d["title"] for d in products if d["id"] == c["gold"]),
                         "got": titles})

res = {
    "questions": len(cases),
    "top1_percent": round(100.0 * top1 / len(cases), 1),
    "top5_percent": round(100.0 * top5 / len(cases), 1),
    "misses": len(confused),
}
print(json.dumps(res, ensure_ascii=False, indent=1))
for c in confused[:6]:
    print("  miss:", c["q"][:50], "| expected:", c["gold_title"][:34], "| delivered:", c["got"][:1])
json.dump({"summary": res, "misses": confused},
          open(os.path.join(BASE, "confusion_short_result.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
