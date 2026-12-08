# -*- coding: utf-8 -*-
"""Rename the character Flamey -> 焰焰 in both translation tables (keeps brand key menu.title)."""
import json, re

CJK = "\u4e00-\u9fff\u3000-\u303f\uff00-\uffef\u201c\u201d\u2014\u2026"

def fix(s):
    s = s.replace("Flamey", "焰焰").replace("FLAMEY", "焰焰")
    # collapse spaces that now sit between CJK characters
    s = re.sub(rf"(?<=[{CJK}])\s+(?=[{CJK}])", "", s)
    s = re.sub(rf"(?<=[{CJK}])\s+(?=焰焰)", "", s)
    s = re.sub(rf"(?<=焰焰)\s+(?=[{CJK}])", "", s)
    return s

zh = json.load(open("work/zh.json", encoding="utf-8"))
changed = 0
for k in list(zh):
    if k in ("menu.title",):
        continue
    new = fix(zh[k])
    if new != zh[k]:
        changed += 1
        zh[k] = new
json.dump(zh, open("work/zh.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

extra = json.load(open("work/zh_extra.json", encoding="utf-8"))
n2 = 0
for grp in extra.values():
    for k in list(grp):
        new = fix(grp[k])
        if new != grp[k]:
            grp[k] = new; n2 += 1
json.dump(extra, open("work/zh_extra.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

print("game text changed:", changed, "extra changed:", n2)
for k in ("guide.basics.intro", "hud.stage.flamey", "tut.speaker", "dlg.D04.4", "dlg.D04.5",
          "hud.ctrl_feed", "recruit.hire.free", "guide.carry.title"):
    print(f"  {k}: {zh[k]}")
print("  menu.title:", zh["menu.title"])
