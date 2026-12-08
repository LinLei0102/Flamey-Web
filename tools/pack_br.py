# -*- coding: utf-8 -*-
"""Optional: emit a plain brotli-compressed data file (needs Content-Encoding: br on the server)."""
import brotli, os, shutil, sys

SRC = "dist/Build/2026-12-07_15-58-41-983.data.unityweb"
OUT_DIR = "dist-br"

raw = open(SRC, "rb").read()
if raw[:15] == b"UnityWebData1.0":
    comp = brotli.compress(raw, quality=11, lgwin=22)
else:
    comp = raw  # already compressed
os.makedirs(f"{OUT_DIR}/Build", exist_ok=True)
open(f"{SRC.replace('dist/', OUT_DIR + '/')}", "wb").write(comp)
for name in ["index.html", "analytics.js", "favicon.ico", "THIRD_PARTY_NOTICES.md", ".nojekyll"]:
    shutil.copy2(f"dist/{name}", f"{OUT_DIR}/{name}")
for f in os.listdir("dist/Build"):
    if not f.endswith(".data.unityweb"):
        shutil.copy2(f"dist/Build/{f}", f"{OUT_DIR}/Build/{f}")
open(f"{OUT_DIR}/_headers", "w", encoding="utf-8").write(
    "/*.unityweb\n  Content-Encoding: br\n  Content-Type: application/octet-stream\n")
print("dist-br:", len(comp), "bytes (serve with Content-Encoding: br)")
