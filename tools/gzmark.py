# -*- coding: utf-8 -*-
"""Wrap raw Unity web data in gzip carrying Unity's 'UnityWeb Compressed Content (gzip)' comment."""
import zlib, struct, sys

MARKER = b"UnityWeb Compressed Content (gzip)"

def gzip_marked(raw: bytes, level=9) -> bytes:
    co = zlib.compressobj(level, zlib.DEFLATED, -15, 9)
    body = co.compress(raw) + co.flush()
    hdr = bytearray(b"\x1f\x8b\x08\x10")
    hdr += struct.pack("<I", 0)      # MTIME
    hdr += b"\x02\xff"              # XFL, OS
    hdr += MARKER + b"\x00"          # FCOMMENT
    crc = zlib.crc32(raw) & 0xFFFFFFFF
    return bytes(hdr) + body + struct.pack("<II", crc, len(raw) & 0xFFFFFFFF)

def check_marker(e: bytes) -> bool:
    t, n = 10, MARKER
    if t > len(e) or e[0] != 31 or e[1] != 139: return False
    r = e[3]
    if 4 & r:
        if t + 2 > len(e): return False
        t += 2 + e[t] + (e[t+1] << 8)
    if 8 & r:
        while t < len(e) and e[t]: t += 1
        if t + 1 > len(e): return False
        t += 1
    return bool(16 & r) and e[t:t+len(n)+1] == n + b"\x00"

if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    raw = open(src, "rb").read()
    out = gzip_marked(raw)
    print("marker check:", check_marker(out), "size", len(raw), "->", len(out))
    assert zlib.decompress(out, 31) == raw, "roundtrip mismatch"
    open(dst, "wb").write(out)
    print("wrote", dst)
