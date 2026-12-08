# -*- coding: utf-8 -*-
import json
rows = json.load(open("work/strings.json", encoding="utf-8"))
cx = next(r for r in rows if r["script"] == "ConstellationMap")
S = cx["strings"]
# header families: first 8 entries are 4 x (id_ru, name_ru)
out = []
i = 8
while i + 5 < len(S) + 1 and i + 5 <= len(S):
    node_id, fam, ru_name, ru_desc, en_name = S[i]["text"], S[i+1]["text"], S[i+2]["text"], S[i+3]["text"], S[i+4]["text"]
    en_desc = S[i+5]["text"] if i+5 < len(S) else ""
    out.append(dict(id=node_id, family=fam, en_name=en_name, en_desc=en_desc,
                    idx_en_name=i+4, idx_en_desc=i+5, idx_ru_name=i+2, idx_ru_desc=i+3,
                    off_en_name=S[i+4]["off"], off_en_desc=S[i+5]["off"] if i+5 < len(S) else None,
                    off_ru_name=S[i+2]["off"], off_ru_desc=S[i+3]["off"]))
    i += 6
print("nodes:", len(out))
json.dump(out, open("work/cx_nodes.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, n in enumerate(out):
    print(f"{k:2d} {n['id']:5s} {n['family']:7s} | {n['en_name']} | {n['en_desc']}")
