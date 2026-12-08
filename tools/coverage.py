# -*- coding: utf-8 -*-
import json, sys
from fontTools.ttLib import TTFont

chars = set()
for g in json.load(open("work/zh.json", encoding="utf-8")).values():
    chars.update(g)
for grp in json.load(open("work/zh_extra.json", encoding="utf-8")).values():
    for v in grp.values(): chars.update(v)
chars.update(chr(c) for c in range(0x20, 0x7F))
chars.update("×→·▼—…“”‘’、。《》【】￥")
chars.discard("\n")

for path in ["fonts_src/ark-pixel-12px-proportional-zh_hans.ttf",
             "D:/自制产物/Revive The Beast 汉化/fonts_src/fusion-12px-zh_hans.ttf"]:
    f = TTFont(path)
    cmap = f.getBestCmap()
    missing = sorted(c for c in chars if ord(c) not in cmap)
    print(f"{path.split('/')[-1]}: charset={len(chars)} missing={len(missing)}")
    print("   ", "".join(missing)[:120])
