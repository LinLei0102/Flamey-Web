# -*- coding: utf-8 -*-
import UnityPy, json, sys
from UnityPy.enums import ClassIDType
env = UnityPy.load("repo/Build/2026-12-07_15-58-41-983.data.unityweb")
for o in env.objects:
    if o.type == ClassIDType.Font:
        try:
            f = o.read()
        except Exception as e:
            print("ERR reading font", o.path_id, e); continue
        print("=== Font path_id", o.path_id)
        for k in dir(f):
            if k.startswith("m_") and not k.startswith("m_ObjectHide"):
                v = getattr(f, k)
                t = type(v).__name__
                if isinstance(v, (bytes, bytearray)):
                    print(f"  {k}: {t} len={len(v)} head={bytes(v[:16])!r}")
                elif isinstance(v, str):
                    print(f"  {k}: {v!r}")
                elif isinstance(v, (int, float, bool)) or v is None:
                    print(f"  {k}: {v!r}")
                elif isinstance(v, list):
                    rp = getattr(v, "read", None)
                    print(f"  {k}: list len={len(v)}")
                else:
                    print(f"  {k}: {t} {v!r}"[:200])
        # texture
        try:
            tex = f.m_Texture.read()
            print("  texture:", tex.m_Name, tex.m_Width, tex.m_Height, tex.m_TextureFormat)
        except Exception as e:
            print("  texture err", e)
        fd = f.m_FontData
        if fd:
            raw = bytes(fd) if not isinstance(fd, (bytes, bytearray)) else fd
            open(f"work/raw/fontdata_{o.path_id}.ttf", "wb").write(raw)
            print("  wrote fontdata", len(raw))
