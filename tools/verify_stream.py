import brotli, sys
sys.path.insert(0, "tools")
for p in sys.argv[1:]:
    d = open(p, "rb").read()
    try:
        raw = brotli.decompress(d)
        print(p, "decodes OK ->", len(raw), "head", raw[:20])
    except Exception as e:
        print(p, "DECODE FAIL:", e, "first8", d[:8])
