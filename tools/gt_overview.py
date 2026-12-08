# -*- coding: utf-8 -*-
import json, collections, sys
raw = open("work/raw/GameText.raw", encoding="utf-8-sig").read()
d = json.loads(raw)
print("top keys:", list(d.keys()))
e = d["entries"]
print("entries:", len(e))
fields = collections.Counter()
for x in e: fields[tuple(sorted(x.keys()))] += 1
print("field sets:", fields)
ns = collections.Counter(x["key"].split(".")[0] for x in e)
print("namespaces:", dict(ns.most_common(40)))
print("--- keys with 'lang' ---")
for x in e:
    if "lang" in x["key"] or "setting" in x["key"] or "option" in x["key"]:
        print(" ", x)
print("--- sample 15 ---")
for x in e[:15]: print(" ", x)
