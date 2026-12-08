import brotli, sys, time
sys.path.insert(0, "tools")
from brmark import analyze, strip_wbits, MARKER

orig = open("repo/Build/2026-12-07_15-58-41-983.data.unityweb", "rb").read()
info = analyze(orig)
prefix = orig[:info["comment_offset"] + len(MARKER)]
raw = open("work/final.data.unityweb", "rb").read()

def test(payload, q, pad):
    body = brotli.compress(payload + b"\x00" * pad, quality=q, lgwin=22)
    cand = prefix + strip_wbits(body, info["n"])
    try:
        out = brotli.decompress(cand)
        return len(out) == len(payload) + pad
    except Exception:
        return False

for q in (5, 7, 9):
    for pad in (0, 4, 8, 16, 32, 64):
        t = time.time()
        ok = test(raw, q, pad)
        print(f"q{q} pad{pad:3d} -> {ok}  ({time.time()-t:.1f}s)")
