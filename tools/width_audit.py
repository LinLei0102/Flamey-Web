# -*- coding: utf-8 -*-
"""Compare rendered widths of English vs Chinese for every GameText key."""
import json
from PIL import ImageFont

EN_FONT = "work/raw/fontdata_37.ttf"
ZH_FONT = "work/font/ark_subset.ttf"
sizes = [12, 24]

en = {f: ImageFont.truetype(EN_FONT, f) for f in sizes}
zh = {f: ImageFont.truetype(ZH_FONT, f) for f in sizes}

def wid(fnt, s):
    try:
        return fnt.getlength(s)
    except Exception:
        return 0

src = json.load(open("work/raw/GameText.raw", encoding="utf-8-sig"))
table = json.load(open("work/zh.json", encoding="utf-8"))
rows = []
for e in src["entries"]:
    k = e["key"]
    z = table.get(k)
    if not z: continue
    for f in sizes:
        we, wz = wid(en[f], e["en"]), wid(zh[f], z)
        if we <= 0: continue
        rows.append((wz / we, f, k, e["en"], z, round(we), round(wz)))

rows.sort(reverse=True)
print(f"{'ratio':>5} {'size':>4}  key / en -> zh  (w_en w_zh)")
seen = set()
for ratio, f, k, e, z, we, wz in rows:
    if k in seen: continue
    if ratio < 1.0: continue
    seen.add(k)
    print(f"{ratio:5.2f} {f:4d}  {k:<28} {e[:38]!r} -> {z[:24]!r} ({we}->{wz})")
print("flagged count:", len(seen))
