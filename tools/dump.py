# -*- coding: utf-8 -*-
"""Dump a Unity WebGL .data build: object census, MonoScript names, embedded strings."""
import sys, os, json, struct, collections, re
import UnityPy
from UnityPy.enums import ClassIDType

SRC = sys.argv[1]
OUTDIR = sys.argv[2] if len(sys.argv) > 2 else "work"
os.makedirs(OUTDIR, exist_ok=True)

env = UnityPy.load(SRC)
objs = list(env.objects)

def i32(b, o):  return struct.unpack_from("<i", b, o)[0]
def i64(b, o):  return struct.unpack_from("<q", b, o)[0]

def read_ustring(b, off):
    if off + 4 > len(b): return None, off
    ln = i32(b, off)
    if ln < 0 or ln > 200000 or off + 4 + ln > len(b): return None, off
    raw = b[off + 4: off + 4 + ln]
    try: s = raw.decode("utf-8")
    except UnicodeDecodeError: return None, off
    nxt = (off + 4 + ln + 3) & ~3
    return s, nxt

def is_text(s):
    if not s: return False
    if any(ch in s for ch in ("\x00",)): return False
    printable = sum(1 for ch in s if ch >= " " or ch in "\n\r\t")
    if printable / len(s) < 0.98: return False
    return True

def scan_strings(b, start=0):
    """Heuristic scan for serialized UTF-8 strings (int32 len + bytes + 4-pad)."""
    out = []
    n = len(b); i = start
    while i + 4 <= n:
        ln = i32(b, i)
        if 0 < ln <= 4000 and i + 4 + ln <= n:
            raw = b[i + 4:i + 4 + ln]
            try:
                s = raw.decode("utf-8")
            except UnicodeDecodeError:
                i += 1; continue
            if is_text(s) and any(c.isalnum() for c in s):
                end = i + 4 + ln
                pad_to = (end + 3) & ~3
                padok = pad_to <= n and all(x == 0 for x in b[end:pad_to])
                if padok or end == n:
                    out.append((i, s))
                    i = pad_to
                    continue
        i += 1
    return out

# ---------- container ----------
lines = []
lines.append("== files ==")
for name, f in getattr(env, "files", {}).items():
    lines.append(f"  {name} type={type(f).__name__} packer={getattr(f,'packer','-')}")

census = collections.Counter(o.type.name for o in objs)
lines.append("== census ==")
for k, v in census.most_common():
    lines.append(f"  {k:<30} {v}")

# ---------- serialized file headers ----------
lines.append("== headers ==")
seen = set()
for o in objs:
    sf = o.assets_file
    if id(sf) in seen: continue
    seen.add(id(sf))
    h = sf.header
    lines.append(f"  {getattr(sf,'name','?')} v={h.version} unity={getattr(sf,'unity_version','?')} "
                 f"typetree={getattr(sf,'_enable_type_tree',None)} plat={getattr(sf,'_m_target_platform',None)}")

# ---------- MonoScript names ----------
monoscripts = {}
for o in objs:
    if o.type == ClassIDType.MonoScript:
        b = o.get_raw_data()
        cls, off = read_ustring(b, 0)
        monoscripts[o.path_id] = cls or ""
print("monoscripts:", len(monoscripts))

def script_of(raw):
    if len(raw) < 32: return None, None
    try:
        _gf, _gp, off = i32(raw,0), i64(raw,4), 12
        off += 4
        sfid, spid = i32(raw, off), i64(raw, off+4)
        off += 12
        name, off2 = read_ustring(raw, off)
        return monoscripts.get(spid), dict(name=name, fields_off=off2, spid=spid)
    except Exception:
        return None, None

rows = []
per_script = collections.Counter()
for o in objs:
    if o.type != ClassIDType.MonoBehaviour: continue
    raw = o.get_raw_data()
    cls, meta = script_of(raw)
    cls = cls or "?"
    per_script[cls] += 1
    if not meta: continue
    strings = scan_strings(raw, meta["fields_off"])
    if not strings and not meta.get("name"): continue
    rows.append({
        "file": o.assets_file.name, "path_id": o.path_id, "script": cls,
        "name": meta.get("name"), "size": len(raw),
        "strings": [{"off": off, "text": t} for off, t in strings],
    })

lines.append("== MonoBehaviour scripts ==")
for k, v in per_script.most_common():
    lines.append(f"  {k:<46} {v}")

with open(os.path.join(OUTDIR, "strings.json"), "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=1)

# readable report
tot = 0
with open(os.path.join(OUTDIR, "strings.txt"), "w", encoding="utf-8") as f:
    for r in rows:
        if not r["strings"]: continue
        f.write(f"[{r['script']}] id={r['path_id']} name={r['name']!r} size={r['size']}\n")
        for s in r["strings"]:
            tot += 1
            f.write(f"   {s['off']:>6}  {s['text']!r}\n")
lines.append(f"== string fields found: {tot} in {sum(1 for r in rows if r['strings'])} objects ==")

# TextAssets
tass = [o for o in objs if o.type == ClassIDType.TextAsset]
lines.append(f"== TextAsset: {len(tass)} ==")
for o in tass[:60]:
    try:
        t = o.read()
        nm = getattr(t, "m_Name", "?")
        sz = len(getattr(t, "m_Script", b"") or b"")
        lines.append(f"  {nm} ({sz} bytes)")
    except Exception as e:
        lines.append(f"  <err {e}>")

# Fonts / textures
fonts = [o for o in objs if o.type == ClassIDType.Font]
lines.append(f"== Font objects: {len(fonts)} ==")
for o in fonts:
    raw = o.get_raw_data()
    lines.append(f"  path_id={o.path_id} size={len(raw)} head={raw[:48]!r}")

rep = "\n".join(lines)
print(rep)
open(os.path.join(OUTDIR, "report.txt"), "w", encoding="utf-8").write(rep)
