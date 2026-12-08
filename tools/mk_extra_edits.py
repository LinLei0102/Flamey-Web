# -*- coding: utf-8 -*-
"""Build work/extra_edits.json: byte-level string replacements inside MonoBehaviours."""
import json, collections

rows = json.load(open("work/strings.json", encoding="utf-8"))
nodes = json.load(open("work/cx_nodes.json", encoding="utf-8"))
zh = json.load(open("work/zh_extra.json", encoding="utf-8"))

edits = collections.defaultdict(lambda: collections.defaultdict(list))
missing = []

# --- constellation nodes: en -> zh, ru -> original en ---
cx_rows = {r["path_id"]: r for r in rows if r["script"] == "ConstellationMap"}
for n in nodes:
    pid = None
    for r in cx_rows.values():
        if any(s["off"] == n["en_name"]["off"] for s in r["strings"]):
            pid = r["path_id"]; fname = r["file"]
            break
    if pid is None:
        missing.append(n["id"]); continue
    en_name, en_desc = n["en_name"]["text"], n["en_desc"]["text"]
    zh_name = zh["names"].get(en_name)
    zh_desc = zh["descs"].get(en_desc)
    if zh_name is None: missing.append(("name", en_name))
    if zh_desc is None: missing.append(("desc", en_desc))
    E = edits[fname][pid]
    if zh_name: E.append([n["en_name"]["off"], zh_name])
    if zh_desc: E.append([n["en_desc"]["off"], zh_desc])
    E.append([n["ru_name"]["off"], en_name])   # ru slot -> English
    E.append([n["ru_desc"]["off"], en_desc])

# --- trash pile display names ---
pile_names = set(zh["piles"])
used = collections.Counter()
for r in rows:
    if r["script"] != "TrashPile":
        continue
    for s in r["strings"]:
        if s["text"] in pile_names:
            edits[r["file"]][r["path_id"]].append([s["off"], zh["piles"][s["text"]]])
            used[s["text"]] += 1
            break

for k, v in edits.items():
    for pid in v:
        v[pid].sort(key=lambda e: -e[0])
total = sum(len(v[pid]) for v in edits.values() for pid in v)
print("files:", list(edits), "objects:", sum(len(v) for v in edits.values()), "edits:", total)
print("pile name usage:", dict(used))
if missing:
    print("MISSING:", missing)
json.dump({f: {str(pid): v[pid] for pid in v} for f, v in edits.items()},
          open("work/extra_edits.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
