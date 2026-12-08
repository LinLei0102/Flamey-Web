# -*- coding: utf-8 -*-
"""Build the Chinese data file: subset font + translated GameText + repack."""
import json, os, subprocess, sys, shutil

SRC_DATA = "repo/Build/2026-12-07_15-58-41-983.data.unityweb"
OUT_DIR = "dist/Build"
OUT_DATA = os.path.join(OUT_DIR, os.path.basename(SRC_DATA))
ARK = "fonts_src/ark-pixel-12px-proportional-zh_hans.ttf"

zh = json.load(open("work/zh.json", encoding="utf-8"))
src = json.load(open("work/raw/GameText.raw", encoding="utf-8-sig"))
entries = src["entries"]

missing = [e["key"] for e in entries if e["key"] not in zh]
extra = [k for k in zh if k not in {e["key"] for e in entries}]
print("entries", len(entries), "missing", len(missing), "extra", len(extra))
if missing: print("  MISSING:", missing[:20])
if extra: print("  EXTRA:", extra[:20])

# language selector labels must look identical in both columns
for col in ("en", "ru"):
    pass

out_entries = []
chars = set()
for e in entries:
    k = e["key"]
    new = {"key": k, "en": zh[k], "ru": e["en"]}
    if "source" in e:
        new["source"] = e["source"]
    if k == "menu.language":
        new["en"], new["ru"] = "语言", "Language"
    elif k in ("menu.language.en", "menu.language.ru"):
        new["en"] = new["ru"] = "简体中文" if k.endswith(".en") else "English"
    out_entries.append(new)
    for f in ("en", "ru"):
        chars.update(new[f])

# every printable ASCII stays available for numbers / dynamic values
chars.update(chr(c) for c in range(0x20, 0x7f))
chars.update("×→·▼—…“”‘’、。《》【】￥")

os.makedirs("work/font", exist_ok=True)
with open("work/font/charset.txt", "w", encoding="utf-8") as f:
    f.write("".join(sorted(chars)))
print("charset size", len(chars))

text = json.dumps({"entries": out_entries}, ensure_ascii=False, indent=2)
text = text.replace("\n", "\r\n")
open("work/GameText.zh.json", "w", encoding="utf-8", newline="").write(text.replace("\n", "\r\n"))

subset = "work/font/ark_subset.ttf"
cmd = [sys.executable, "-m", "fontTools.subset", ARK,
       "--text-file=work/font/charset.txt", f"--output-file={subset}",
       "--layout-features=*", "--name-IDs=*", "--drop-tables+=DSIG"]
r = subprocess.run(cmd, capture_output=True, text=True)
print("subset rc", r.returncode, r.stderr[-400:] if r.returncode else "")
print("subset size", os.path.getsize(subset))

os.makedirs(OUT_DIR, exist_ok=True)
r = subprocess.run([sys.executable, "tools/apply.py", "--src", SRC_DATA, "--out", OUT_DATA,
                    "--font", subset, "--text", "work/GameText.zh.json"], capture_output=True, text=True)
print(r.stdout, r.stderr[-1500:])
