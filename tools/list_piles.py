# -*- coding: utf-8 -*-
import json, struct
import UnityPy
spec = json.load(open("work/extra_edits.json", encoding="utf-8"))
def i32(b,o): return struct.unpack_from("<i", b, o)[0]
env = UnityPy.load("dist/Build/2026-12-07_15-58-41-983.data.unityweb")
names = []
for o in env.objects:
    f = o.assets_file.name
    if f in spec and str(o.path_id) in spec[f] and len(spec[f][str(o.path_id)]) <= 2:
        raw = o.get_raw_data()
        ln = i32(raw, 32)
        names.append(raw[36:36+ln].decode("utf-8"))
print(len(names), "piles")
print(sorted(set(names)))
