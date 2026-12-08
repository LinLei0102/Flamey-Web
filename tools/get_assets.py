# -*- coding: utf-8 -*-
"""Extract TextAssets (and Font raws) from the WebGL data build."""
import sys, os, json
import UnityPy
from UnityPy.enums import ClassIDType

SRC = sys.argv[1]
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
env = UnityPy.load(SRC)
for o in env.objects:
    if o.type == ClassIDType.TextAsset:
        t = o.read()
        nm = getattr(t, "m_Name", "?")
        data = getattr(t, "m_Script", b"")
        if isinstance(data, str):
            data = data.encode("utf-8", "surrogateescape")
        p = os.path.join(OUT, nm.replace("/", "_") + ".raw")
        open(p, "wb").write(data)
        print("TextAsset", nm, len(data), "->", p)
    elif o.type == ClassIDType.Font:
        raw = o.get_raw_data()
        p = os.path.join(OUT, f"font_{o.path_id}.raw")
        open(p, "wb").write(raw)
        print("Font", o.path_id, len(raw), "->", p)
