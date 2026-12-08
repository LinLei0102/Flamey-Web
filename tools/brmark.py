# -*- coding: utf-8 -*-
"""Re-create Unity's brotli data file: keep Unity's marker header prefix, re-compress the payload."""
import sys, math, brotli
import numpy as np

MARKER = b"UnityWeb Compressed Content (brotli)"

def analyze(e: bytes):
    n = 4 if (e[0] & 1 and (e[0] & 14)) else (7 if (e[0] & 1) else 1)
    r = e[0] & ((1 << n) - 1)
    o = 1 + (int(math.log(len(MARKER) - 1) / math.log(2)) >> 3)
    comment_offset = (1 + n + 2 + 1 + 2 + (o << 3) + 7) >> 3
    i = r + ((6 + (o << 4) + ((len(MARKER) - 1) << 6)) << n)
    expect = bytes(((i >> (8 * a)) & 0xFF) for a in range(comment_offset))
    return dict(n=n, r=r, o=o, comment_offset=comment_offset, expect=expect,
                prefix_ok=e[:comment_offset] == expect,
                marker_ok=e[comment_offset:comment_offset + len(MARKER)] == MARKER,
                first=e[:8])

def strip_wbits(data: bytes, nbits: int) -> bytes:
    assert nbits % 8 == 0 or nbits < 8
    a = np.frombuffer(data, dtype=np.uint8)
    drop = nbits // 8
    sh = nbits % 8
    a = a[drop:].copy()
    if sh:
        nxt = np.empty_like(a)
        nxt[:-1] = a[1:]
        nxt[-1] = 0
        a = (a >> sh) | ((nxt << (8 - sh)) & 0xFF)
    return a.tobytes()

def build(raw: bytes, orig: bytes, lgwin=22, quality=11) -> bytes:
    info = analyze(orig)
    assert info["prefix_ok"] and info["marker_ok"], info
    body = brotli.compress(raw, quality=quality, lgwin=lgwin)
    stripped = strip_wbits(body, info["n"])
    out = orig[:info["comment_offset"] + len(MARKER)] + stripped
    return out, info

if __name__ == "__main__":
    orig = open(sys.argv[1], "rb").read()
    print(analyze(orig))
