import brotli, sys, time
sys.path.insert(0, "tools")
from brmark import analyze, strip_wbits, MARKER
orig = open("repo/Build/2026-12-07_15-58-41-983.data.unityweb", "rb").read()
info = analyze(orig)
prefix = orig[:info["comment_offset"] + len(MARKER)]
raw = open("work/final.data.unityweb", "rb").read()

for q in (9, 11):
    for lgblock in (16, 18, 20, 22, 24):
        t = time.time()
        try:
            body = brotli.compress(raw, quality=q, lgwin=22, lgblock=lgblock)
            cand = prefix + strip_wbits(body, info["n"])
            ok = brotli.decompress(cand) == raw
        except Exception as e:
            ok = f"err {e}"
        print(f"q{q} lgblock{lgblock} size={len(body)} ok={ok} ({time.time()-t:.0f}s)")
        if ok is True:
            open("work/good.data.unityweb", "wb").write(cand)
            print("saved work/good.data.unityweb")
            sys.exit(0)
