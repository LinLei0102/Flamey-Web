import re
src = open("repo/Build/2026-12-07_15-58-41-983.loader.js", encoding="utf-8", errors="replace").read()
i = src.find('gzip:{hasUnityMarker')
print(src[i:i+900])
print("....")
j = src.find('br:{require')
print(src[j:j+300])
k = src.find('hasUnityMarker:function', j)
print("BR MARKER:", src[k:k+700])
