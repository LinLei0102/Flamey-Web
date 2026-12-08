import brotli, sys
sys.path.insert(0, "tools")
from brmark import strip_wbits, analyze

orig = open("repo/Build/2026-12-07_15-58-41-983.data.unityweb", "rb").read()
info = analyze(orig)
prefix = orig[:info["comment_offset"] + len(b"UnityWeb Compressed Content (brotli)")]
raw = open("work/probe.data.unityweb", "rb").read()
for q in (4, 5, 6, 9, 11):
    s = brotli.compress(raw[:200000], quality=q, lgwin=22)
    print("q", q, "first bytes", s[:4].hex())
    if q in (4, 5, 6):
        continue
for n in (1, 4, 7):
    s = brotli.compress(raw[:200000], quality=4, lgwin=22)
    cand = prefix + strip_wbits(s, n)
    try:
        out = brotli.decompress(cand)
        print("n", n, "OK", len(out), out[:12])
    except Exception as e:
        print("n", n, "fail", e)
