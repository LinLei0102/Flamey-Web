import json
zh = json.load(open("work/zh.json", encoding="utf-8"))
zh["tut.objective.listen"] = "这是一段很长的中文测试文本用来检查自动换行是否对中文生效如果不会换行就会超出面板边界"
zh["hud.heat"] = "热 {0}"
zh["hud.heat_progress"] = "热 {0}/{1}"
json.dump(zh, open("work/zh_probe.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok")
