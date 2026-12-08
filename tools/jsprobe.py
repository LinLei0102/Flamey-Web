import re, sys
for path in ["repo/Build/2026-12-07_15-58-41-983.loader.js", "work/framework.js"]:
    src = open(path, encoding="utf-8", errors="replace").read()
    print("=====", path, len(src))
    for pat in ["content-encoding", "Content-Encoding", "brotli", "Brotli", "gzip", "inflate", "decompress", "Decompress", "unityweb", "unityWebData", "1f8b"]:
        idxs = [m.start() for m in re.finditer(pat, src)]
        print(f"  {pat}: {len(idxs)}")
        for i in idxs[:2]:
            print("     ...", src[max(0,i-160):i+160].replace("\n", " "))
