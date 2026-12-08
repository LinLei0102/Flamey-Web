# -*- coding: utf-8 -*-
import UnityPy
from UnityPy.files import BundleFile, SerializedFile
env = UnityPy.load("repo/Build/2026-12-07_15-58-41-983.data.unityweb")
def walk(f, ind=0):
    print("  "*ind, type(f).__name__, getattr(f, "name", "?"), "packer=", getattr(f, "packer", "-"),
          "changed=", getattr(f, "is_changed", "-"))
    sub = getattr(f, "files", None)
    if isinstance(sub, dict):
        for k, v in sub.items():
            walk(v, ind+1)
walk(env.files[list(env.files)[0]])
