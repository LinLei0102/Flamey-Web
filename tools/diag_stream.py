import brotli, sys
sys.path.insert(0, "tools")
from brmark import build, analyze, strip_wbits
orig = open("repo/Build/2026-12-07_15-58-41-983.data.unityweb", "rb").read()
info = analyze(orig)
print("prefix info:", info["n"], info["comment_offset"], info["prefix_ok"], info["marker_ok"])
d = open("dist/Build/2026-12-07_15-58-41-983.data.unityweb", "rb").read()
print("dist size", len(d), "head", d[:4])
try:
    raw = brotli.decompress(d)
    print("dist decodes:", len(raw))
except Exception as e:
    print("dist decode fail:", e)
raw = open("work/final.data.unityweb", "rb").read()
print("raw size", len(raw))
body = brotli.compress(raw, quality=11, lgwin=22)
print("body head", body[:4].hex(), "len", len(body))
try:
    print("plain body decode ok:", len(brotli.decompress(body)) == len(raw))
except Exception as e:
    print("plain body fail", e)
for extra in (b"", b"\x00"):
    cand = orig[:info["comment_offset"] + 33] + strip_wbits(body, info["n"]) + extra
    try:
        out = brotli.decompress(cand)
        print("cand extra", extra, "OK", len(out) == len(raw))
    except Exception as e:
        print("cand extra", extra, "fail", e)
