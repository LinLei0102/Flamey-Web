import brotli, sys
sys.path.insert(0, "tools")
from brmark import analyze, strip_wbits, MARKER

orig = open("repo/Build/2026-12-07_15-58-41-983.data.unityweb", "rb").read()
info = analyze(orig)
prefix = orig[:info["comment_offset"] + len(MARKER)]
raw = open("work/final.data.unityweb", "rb").read()

body = brotli.compress(raw, quality=11, lgwin=22)
cand = prefix + strip_wbits(body, info["n"])

def probe(stream, label):
    d = brotli.Decompressor()
    out = 0
    try:
        for i in range(0, len(stream), 1 << 16):
            out += len(d.process(stream[i:i + (1 << 16)]))
        print(f"{label}: OK, out={out}")
    except Exception as e:
        print(f"{label}: failed after {out} bytes out, at input byte ~{i}, err={e}")

probe(body, "plain body")
probe(cand, "spliced")
print("plain body first bytes:", body[:6].hex(), "len", len(body))
print("cand first bytes:", cand[:8].hex(), "len", len(cand))
print("prefix:", prefix[:8].hex(), "len", len(prefix))
