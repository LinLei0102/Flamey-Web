import brotli, sys
sys.path.insert(0, "tools")
from brmark import analyze
orig = open("repo/Build/2026-12-07_15-58-41-983.data.unityweb", "rb").read()
info = analyze(orig)
prefix = orig[:info["comment_offset"] + len(b"UnityWeb Compressed Content (brotli)")]
raw = open("work/probe.data.unityweb", "rb").read()

def strip_py(data, n):
    total = len(data) * 8
    out = bytearray()
    acc = 0; nbits = 0; idx = 0
    # simple: gather bits LSB-first
    bits = []
    for b in data:
        for i in range(8):
            bits.append((b >> i) & 1)
    bits = bits[n:]
    for i in range(0, len(bits), 8):
        chunk = bits[i:i+8]
        v = 0
        for j, bit in enumerate(chunk):
            v |= bit << j
        out.append(v)
    return bytes(out)

s = brotli.compress(raw, quality=9, lgwin=22)
print("plain decode ok:", len(brotli.decompress(s)) == len(raw))
for tag, cand in [
    ("numpy+tail0", prefix + __import__("brmark").strip_wbits(s, 4) + b"\x00"),
    ("python strip", prefix + strip_py(s, 4)),
]:
    try:
        out = brotli.decompress(cand)
        print(tag, "OK", out == raw)
    except Exception as e:
        print(tag, "fail", e)
