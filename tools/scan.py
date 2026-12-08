# -*- coding: utf-8 -*-
"""Inspect a Unity WebGL build (.data.unityweb): object census + embedded string scan."""
import sys, os, io, json, collections
import UnityPy
from UnityPy.enums import ClassIDType

SRC = sys.argv[1]
env = UnityPy.load(SRC)

# ---- file container info ----
files = getattr(env, "files", {})
print("== container files ==")
for name, f in files.items():
    print(f"  {name}  type={type(f).__name__}  packer={getattr(f,'packer','-')}")

objs = list(env.objects)
print("== object census ==")
cnt = collections.Counter(o.type.name for o in objs)
for k, v in cnt.most_common():
    print(f"  {k:<28} {v}")

# ---- type tree availability ----
print("== serialized file headers ==")
seen = set()
for o in objs:
    sf = o.assets_file
    if id(sf) in seen:
        continue
    seen.add(id(sf))
    h = sf.header
    print(f"  {getattr(sf,'name','?')}: version={h.version} unity={sf.unity_version} "
          f"enable_type_tree={getattr(sf,'_enable_type_tree',None)} target={getattr(sf,'_m_target_platform',None)} "
          f"big_endian={'<'==h.endian}")

# ---- MonoScript names ----
def script_name(o):
    try:
        mb = o.read()
        pptr = getattr(mb, "m_Script", None)
        if pptr is None:
            return None
        ms = pptr.read()
        return getattr(ms, "m_ClassName", None) or getattr(ms, "m_Name", None)
    except Exception:
        return None

mono = [o for o in objs if o.type == ClassIDType.MonoBehaviour]
print(f"== MonoBehaviour count: {len(mono)} ==")
names = collections.Counter()
for o in mono:
    names[script_name(o) or "?<typetree-missing>"] += 1
for k, v in names.most_common(80):
    print(f"  {k:<40} {v}")
