# -*- coding: utf-8 -*-
"""List MonoBehaviour strings that still look like UI text and are not covered by GameText/extra."""
import json, re, collections
rows = json.load(open("work/strings.json", encoding="utf-8"))
gt = {e["en"] for e in json.load(open("work/raw/GameText.raw", encoding="utf-8-sig"))["entries"]}
extra = json.load(open("work/zh_extra.json", encoding="utf-8"))
known = set()
for g in extra.values(): known |= set(g.keys())
IDS = set()
for r in rows:
    for s in r["strings"]:
        if re.fullmatch(r"[A-Z]-\d\d", s["text"]): IDS.add(s["text"])

def candidate(s):
    if not s or len(s) < 3 or len(s) > 90: return False
    if s in gt or s in known or s in IDS: return False
    if s in ("fire","stick","chub","hammer"): return False
    if re.search(r"[\u0400-\u04ff]", s): return False        # russian: intentionally kept
    if re.search(r"[0-9a-f]{6}", s): return False
    if "/" in s or "\\" in s: return False
    if re.fullmatch(r"[a-z_][a-z0-9_.]*", s): return False
    if not re.search(r"[A-Za-z]", s): return False
    if re.fullmatch(r"[A-Z]-\d\d", s): return False
    return True

by = collections.defaultdict(set)
for r in rows:
    for s in r["strings"]:
        if candidate(s["text"]):
            by[r["script"]].add(s["text"])
for k in sorted(by, key=lambda k: -len(by[k])):
    print(f"[{k}] {len(by[k])}")
    print("   ", " | ".join(sorted(by[k])[:25]))
