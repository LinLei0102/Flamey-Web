# -*- coding: utf-8 -*-
"""Verify the built data: GameText intact, MonoBehaviour strings translated."""
import json, struct, sys, re
import UnityPy
from UnityPy.enums import ClassIDType

SRC = "dist/Build/2026-12-07_15-58-41-983.data.unityweb"
spec = json.load(open("work/extra_edits.json", encoding="utf-8"))

def i32(b, o): return struct.unpack_from("<i", b, o)[0]

def scan_strings(b, start=0):
    out, i, n = [], start, len(b)
    while i + 4 <= n:
        ln = i32(b, i)
        if 0 < ln <= 4000 and i + 4 + ln <= n:
            raw = b[i + 4:i + 4 + ln]
            try: s = raw.decode("utf-8")
            except UnicodeDecodeError:
                i += 1; continue
            printable = sum(1 for ch in s if ch >= " " or ch in "\n\r\t")
            if printable / len(s) >= 0.98 and any(c.isalnum() for c in s):
                end = i + 4 + ln; pad = (end + 3) & ~3
                if (pad <= n and all(x == 0 for x in b[end:pad])) or end == n:
                    out.append((i, s)); i = pad; continue
        i += 1
    return out

env = UnityPy.load(SRC)
text_ok = None
cx = None
piles = {}
for o in env.objects:
    fname = o.assets_file.name
    if o.type == ClassIDType.TextAsset:
        t = o.read()
        if getattr(t, "m_Name", "") == "GameText":
            data = t.m_Script if isinstance(t.m_Script, str) else t.m_Script.decode("utf-8")
            j = json.loads(data)
            text_ok = (len(j["entries"]), j["entries"][0]["key"], j["entries"][0]["en"])
    if fname in spec and str(o.path_id) in spec[fname]:
        raw = o.get_raw_data()
        # fields start after m_Name; scan whole object is fine for verification
        strs = scan_strings(raw, 32)
        if len(spec[fname][str(o.path_id)]) > 10:
            cx = strs
        else:
            piles[str(o.path_id)] = [s for _, s in strs][:4]

print("GameText:", text_ok)
print("ConstellationMap strings:", len(cx) if cx else None)
if cx:
    cjk = [s for _, s in cx if re.search(r"[\u4e00-\u9fff]", s)]
    print("  CJK strings in map:", len(cjk))
    print("  sample:", cjk[:6])
    ascii_names = [s for _, s in cx if re.fullmatch(r"[A-Za-z][A-Za-z '\-]+", s)]
    print("  remaining pure-english words:", ascii_names[:10])
print("TrashPile sample (id -> first strings):")
for k, v in list(piles.items())[:6]:
    print("  ", k, v)
