# -*- coding: utf-8 -*-
"""Full release build: subset font -> patch GameText -> repack -> Unity-marked brotli -> dist/."""
import json, os, shutil, subprocess, sys
sys.path.insert(0, "tools")
from brmark import build as br_build

SRC = "repo/Build/2026-12-07_15-58-41-983.data.unityweb"
DATA_NAME = os.path.basename(SRC)
DIST = "dist"
ARK = "fonts_src/fusion-12px-zh_hans.ttf"   # Fusion Pixel 12px (OFL); Ark Pixel 12px lacks 即廊搬概滚热燃缘遥

subprocess.run([sys.executable, "tools/mk_extra_edits.py"], check=True)
zh = json.load(open("work/zh.json", encoding="utf-8"))
zh_extra = json.load(open("work/zh_extra.json", encoding="utf-8"))
src = json.load(open("work/raw/GameText.raw", encoding="utf-8-sig"))
entries = src["entries"]

out_entries, chars = [], set()
for e in entries:
    k = e["key"]
    if k not in zh:
        raise SystemExit(f"missing translation: {k}")
    new = {"key": k, "en": zh[k], "ru": e["en"]}
    if "source" in e:
        new["source"] = e["source"]
    if k == "menu.language":
        new["en"], new["ru"] = "语言", "Language"
    elif k in ("menu.language.en", "menu.language.ru"):
        new["en"] = new["ru"] = "简体中文" if k.endswith(".en") else "English"
    out_entries.append(new)
    chars.update(new["en"]); chars.update(new["ru"])
for group in zh_extra.values():
    for v in group.values():
        chars.update(v)
chars.update(chr(c) for c in range(0x20, 0x7F))
chars.update("×→·▼—…“”‘’、。《》【】￥")

os.makedirs("work/font", exist_ok=True)
open("work/font/charset.txt", "w", encoding="utf-8").write("".join(sorted(chars)))
print("charset:", len(chars))

# hard gate: every character we ship must exist in the source font
from fontTools.ttLib import TTFont
_cmap = TTFont(ARK).getBestCmap()
missing = sorted(c for c in chars if ord(c) not in _cmap and c != "\n")
if missing:
    raise SystemExit("FONT COVERAGE FAILED, missing: " + "".join(missing))
print("font coverage: OK")

text = json.dumps({"entries": out_entries}, ensure_ascii=False, indent=2).replace("\n", "\r\n")
open("work/GameText.zh.json", "w", encoding="utf-8", newline="").write(text)

subset = "work/font/ark_subset.ttf"
r = subprocess.run([sys.executable, "-m", "fontTools.subset", ARK,
                    "--text-file=work/font/charset.txt", f"--output-file={subset}",
                    "--layout-features=*", "--name-IDs=*", "--drop-tables+=DSIG"],
                   capture_output=True, text=True)
print("subset rc", r.returncode, r.stderr[-300:] if r.returncode else "", os.path.getsize(subset))

os.makedirs(f"{DIST}/Build", exist_ok=True)
r = subprocess.run([sys.executable, "tools/apply.py", "--src", SRC, "--out", "work/final.data.unityweb",
                    "--font", subset, "--text", "work/GameText.zh.json",
                    "--extra", "work/extra_edits.json", "--pack", "raw"],
                   capture_output=True, text=True)
print(r.stdout.strip()[-400:]); print(r.stderr[-600:])

import brotli
raw = open("work/final.data.unityweb", "rb").read()
orig_bytes = open(SRC, "rb").read()

# Unity's loader only self-decompresses brotli carrying Unity's marker block.
# Re-splicing our payload under that header is bit-alignment sensitive: brotli
# "uncompressed" metablocks must stay on the same byte grid, which depends on the
# encoder's block choices. So verify every candidate and fall back to raw data.
FAST = "--raw" in sys.argv
packed, how = None, "uncompressed"
for q in (() if FAST else (11, 9, 7)):
    try:
        cand, _ = br_build(raw, orig_bytes, lgwin=22, quality=q)
    except Exception as e:
        print("  compress failed", q, e); continue
    try:
        ok = brotli.decompress(cand) == raw
    except Exception as e:
        ok = False
        print(f"  q{q}: splice invalid ({e})")
    if ok:
        packed, how = cand, f"brotli q{q}"
        break
    print(f"  q{q}: rejected")

if packed is None:
    packed = raw
open(f"{DIST}/Build/{DATA_NAME}", "wb").write(packed)
print("final data:", len(packed), "bytes, packed as", how)

for name in ["index.html", "analytics.js", "favicon.ico", "THIRD_PARTY_NOTICES.md", ".nojekyll"]:
    src_path = f"site/{name}" if os.path.exists(f"site/{name}") else f"repo/{name}"
    shutil.copy2(src_path, f"{DIST}/{name}")
for f in os.listdir("repo/Build"):
    if f.endswith((".loader.js", ".framework.js.unityweb", ".wasm.unityweb")):
        shutil.copy2(f"repo/Build/{f}", f"{DIST}/Build/{f}")
print("dist assembled")
