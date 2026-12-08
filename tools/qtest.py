import brotli, sys, time
sys.path.insert(0, "tools")
from brmark import strip_wbits, analyze
orig = open("repo/Build/2026-12-07_15-58-41-983.data.unityweb", "rb").read()
info = analyze(orig)
prefix = orig[:info["comment_offset"] + len(b"UnityWeb Compressed Content (brotli)")]
raw = open("work/probe.data.unityweb", "rb").read()
for q in (4, 6, 9):
    t = time.time()
    s = brotli.compress(raw, quality=q, lgwin=22)
    cand = prefix + strip_wbits(s, 4)
    try:
        out = brotli.decompress(cand)
        ok = out == raw
    except Exception as e:
        ok = f"fail {e}"
    print(f"q{q} size={len(cand)} ok={ok} t={time.time()-t:.1f}s")
