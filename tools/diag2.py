import brotli, sys
sys.path.insert(0, "tools")
import brmark
from brmark import build, analyze, strip_wbits, MARKER

orig = open("repo/Build/2026-12-07_15-58-41-983.data.unityweb", "rb").read()
info = analyze(orig)
print("n", info["n"], "off", info["comment_offset"], "marker len", len(MARKER))
raw_orig = brotli.decompress(orig)
print("orig raw", len(raw_orig))

for tag, raw in [("original-payload", raw_orig),
                 ("new-payload", open("work/final.data.unityweb", "rb").read())]:
    for q in (11, 9, 6):
        body = brotli.compress(raw, quality=q, lgwin=22)
        cand = orig[:info["comment_offset"] + len(MARKER)] + strip_wbits(body, info["n"])
        try:
            ok = brotli.decompress(cand) == raw
        except Exception as e:
            ok = f"fail {e}"
        print(f"{tag} q{q} head={body[:4].hex()} -> {ok}")
