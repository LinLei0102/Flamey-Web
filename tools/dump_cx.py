# -*- coding: utf-8 -*-
import json
rows = json.load(open("work/strings.json", encoding="utf-8"))
for r in rows:
    if r["script"] != "ConstellationMap":
        continue
    print("path_id", r["path_id"], "size", r["size"], "name", r["name"], "strings", len(r["strings"]))
    for i, s in enumerate(r["strings"]):
        print(f"{i:3d} off={s['off']:5d} {s['text']}")
