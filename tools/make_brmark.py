# -*- coding: utf-8 -*-
import sys, brotli
sys.path.insert(0, "tools")
from brmark import build, analyze

orig = open("repo/Build/2026-12-07_15-58-41-983.data.unityweb", "rb").read()
raw = open(sys.argv[1], "rb").read()
out, info = build(raw, orig, lgwin=int(sys.argv[3]) if len(sys.argv) > 3 else 22, quality=11)
open(sys.argv[2], "wb").write(out)
print("info", info["n"], "orig", len(orig), "raw", len(raw), "out", len(out))
