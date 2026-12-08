# -*- coding: utf-8 -*-
import json, re
CJK = "\u4e00-\u9fff"
def fix(s):
    s = re.sub(rf"(?<=[{CJK}])——", " ——", s)
    s = re.sub(r"  +", "  ", s)          # never more than the intended double space
    return s
zh = json.load(open("work/zh.json", encoding="utf-8"))
n = 0
for k in zh:
    new = fix(zh[k])
    if new != zh[k]:
        zh[k] = new; n += 1
json.dump(zh, open("work/zh.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
extra = json.load(open("work/zh_extra.json", encoding="utf-8"))
for grp in extra.values():
    for k in grp: grp[k] = fix(grp[k])
json.dump(extra, open("work/zh_extra.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("fixed:", n)
for k in ("hud.ctrl_feed", "hud.ctrl_upgrades", "hud.ctrl_move", "hint.coal_hold_key", "hud.heat_progress", "shop.price_buy", "dlg.D13.chubriks"):
    print("  ", k, "=", zh[k])
