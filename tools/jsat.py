import sys
src = open("repo/Build/2026-12-07_15-58-41-983.loader.js", encoding="utf-8", errors="replace").read()
for off in [116414]:
    print(f"--- offset {off}")
    print(src[off-900:off+500])
