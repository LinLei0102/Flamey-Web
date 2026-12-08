# -*- coding: utf-8 -*-
import json
rows = json.load(open("work/strings.json", encoding="utf-8"))
out = []
for r in rows:
    if r["script"] == "ConstellationMap":
        for i, s in enumerate(r["strings"]):
            out.append(f"CX|{r['path_id']}|{i}|{s['off']}|{s['text']}")
    if r["script"] == "TrashPile":
        for i, s in enumerate(r["strings"]):
            out.append(f"TP|{r['path_id']}|{i}|{s['off']}|{s['text']}")
open("work/extra_strings.txt", "w", encoding="utf-8").write("\n".join(out))
print("lines", len(out))
