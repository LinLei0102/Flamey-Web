# -*- coding: utf-8 -*-
"""Rewrite a .data.unityweb in a different container compression."""
import brotli, gzip, sys, os
src, dst, mode = sys.argv[1], sys.argv[2], sys.argv[3]
d = open(src, "rb").read()
head = d[:2]
raw = brotli.decompress(d) if head != b"Un" else d
if mode == "raw":
    out = raw
elif mode == "brotli":
    out = brotli.compress(raw, quality=9, lgwin=22)
elif mode == "brotli11":
    out = brotli.compress(raw, quality=11, lgwin=22)
elif mode == "gzip":
    out = gzip.compress(raw, 9)
open(dst, "wb").write(out)
print(mode, len(d), "->", len(out))
