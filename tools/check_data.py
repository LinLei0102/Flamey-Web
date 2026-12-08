# -*- coding: utf-8 -*-
import brotli, struct, sys

def load(p):
    d = open(p, "rb").read()
    raw = brotli.decompress(d) if d[:1] not in (b"U",) else d
    return d, raw

def parse(raw):
    assert raw.startswith(b"UnityWebData1.0\0"), raw[:24]
    pos = 16
    head = struct.unpack_from("<I", raw, pos)[0]
    pos += 4
    ents = []
    while pos < head:
        off, ln, pl = struct.unpack_from("<III", raw, pos)
        pos += 12
        name = raw[pos:pos+pl].decode("utf-8")
        pos += pl
        ents.append((name, off, ln))
    return head, ents

for p in sys.argv[1:]:
    d, raw = load(p)
    print("==", p, "compressed", len(d), "raw", len(raw))
    head, ents = parse(raw)
    print("   head_len", head, "entries", len(ents))
    for n, o, l in ents[:12]:
        print(f"     {n:<40} off={o} len={l}")
    # check contiguous
    prev = None
    ok = True
    for n, o, l in ents:
        if prev is not None and o != prev:
            ok = False
            print("     GAP/BAD at", n, "expected", prev, "got", o)
            break
        prev = o + l
    print("   contiguous:", ok, "end", prev, "raw_end", len(raw))
