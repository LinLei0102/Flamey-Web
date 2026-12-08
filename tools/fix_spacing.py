# -*- coding: utf-8 -*-
import json
zh = json.load(open("work/zh.json", encoding="utf-8"))
en = {e["key"]: e["en"] for e in json.load(open("work/raw/GameText.raw", encoding="utf-8-sig"))["entries"]}
fixed = []
for k, v in zh.items():
    if "·" not in v:
        continue
    if "   ·" in en.get(k, "") and "  ·  " in v:
        zh[k] = v.replace("  ·  ", "   ·   ")
        fixed.append(k)
json.dump(zh, open("work/zh.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("restored spacing:", fixed)
for k in fixed[:6]:
    print("  ", k, "=", zh[k])
