# -*- coding: utf-8 -*-
import json, re, collections
rows = json.load(open("work/strings.json", encoding="utf-8"))
gt = {e["key"]: e["en"] for e in json.load(open("work/raw/GameText.raw", encoding="utf-8-sig"))["entries"]}
gt_en = set(gt.values())

def interesting(s):
    if len(s) < 2 or len(s) > 60: return False
    if re.search(r"[0-9a-f]{8}-", s): return False
    if "/" in s and not s.startswith("["): return False
    if re.match(r"^[a-z_][a-z0-9_.]*$", s): return False   # identifiers
    if s in ("m_Name",): return False
    words = s.split()
    if len(words) >= 2 and sum(1 for w in words if w[:1].isupper()) >= 2:
        return True
    return False

print("== candidates (grouped by script) ==")
by = collections.defaultdict(list)
for r in rows:
    for s in r["strings"]:
        t = s["text"]
        if interesting(t):
            by[r["script"]].append(t)
for k, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
    uniq = list(dict.fromkeys(v))
    print(f"[{k}] {len(uniq)}")
    print("   ", " | ".join(uniq[:40]))
print()
print("== exact hits for UI names ==")
for needle in ["Coal Barrier", "Barrier", "Scrap Pile", "Packed Rubble", "Coal"]:
    hits = [(r["script"], s["off"], s["text"]) for r in rows for s in r["strings"] if needle in s["text"]]
    print(f"  {needle!r}: {len(hits)}")
    for h in hits[:8]:
        print("     ", h)
