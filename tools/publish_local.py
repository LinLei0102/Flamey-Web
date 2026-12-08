# -*- coding: utf-8 -*-
"""Sync the built site from dist/ into the repository root (the published Pages root)."""
import os, shutil

ROOT = "."
DIST = "dist"
KEEP = {"docs", "tools", "locales", "fonts_src", ".git"}

for name in os.listdir(DIST):
    src = os.path.join(DIST, name)
    dst = os.path.join(ROOT, name)
    if os.path.isdir(src):
        shutil.rmtree(dst, ignore_errors=True)
        shutil.copytree(src, dst)
    else:
        shutil.copy2(src, dst)
    print("copied", name)
print("dist/ -> repo root done")
