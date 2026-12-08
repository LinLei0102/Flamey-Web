# -*- coding: utf-8 -*-
import json, re
rows = json.load(open("work/strings.json", encoding="utf-8"))
cx = next(r for r in rows if r["script"] == "ConstellationMap")
S = cx["strings"]
ID = re.compile(r"^[A-Z]-\d\d$")
FAM = {"fire", "stick", "chub", "hammer"}
nodes = []
for i in range(4, len(S) - 1):
    if ID.match(S[i-4]["text"]) and S[i-3]["text"] in FAM:
        nodes.append(dict(id=S[i-4]["text"], fam=S[i-3]["text"],
                          ru_name=S[i-2], ru_desc=S[i-1], en_name=S[i], en_desc=S[i+1]))
print("nodes:", len(nodes))
json.dump(nodes, open("work/cx_nodes.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for n in nodes:
    print(f"{n['id']:5s} {n['fam']:6s} {n['en_name']!r} :: {n['en_desc']['text'][:70]}")
