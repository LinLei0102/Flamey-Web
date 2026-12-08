# -*- coding: utf-8 -*-
"""Fast probe build (uncompressed data, served locally): alternate zh table."""
import json, subprocess, sys, shutil

SRC = "repo/Build/2026-12-07_15-58-41-983.data.unityweb"
OUT = "dist/Build/2026-12-07_15-58-41-983.data.unityweb"
zh_table = sys.argv[1]

src = json.load(open("work/raw/GameText.raw", encoding="utf-8-sig"))
zh = json.load(open(zh_table, encoding="utf-8"))
out_entries = []
for e in src["entries"]:
    k = e["key"]
    new = {"key": k, "en": zh.get(k, e["en"]), "ru": e["en"]}
    if "source" in e: new["source"] = e["source"]
    if k == "menu.language": new["en"], new["ru"] = "语言", "Language"
    elif k in ("menu.language.en", "menu.language.ru"):
        new["en"] = new["ru"] = "简体中文" if k.endswith(".en") else "English"
    out_entries.append(new)
text = json.dumps({"entries": out_entries}, ensure_ascii=False, indent=2).replace("\n", "\r\n")
open("work/GameText.probe.json", "w", encoding="utf-8", newline="").write(text)

subprocess.run([sys.executable, "tools/apply.py", "--src", SRC, "--out", OUT,
                "--font", "work/font/ark_subset.ttf", "--text", "work/GameText.probe.json",
                "--pack", "raw"], check=True)
print("probe built ->", OUT)
