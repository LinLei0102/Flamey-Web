# -*- coding: utf-8 -*-
"""Patch the Unity WebGL data build: swap font payload, replace GameText JSON, repack."""
import argparse, os, sys, json, hashlib
import UnityPy
from UnityPy.enums import ClassIDType

ap = argparse.ArgumentParser()
ap.add_argument("--src", required=True)
ap.add_argument("--out", default="")
ap.add_argument("--font", default="")
ap.add_argument("--text", default="")
ap.add_argument("--extra", default="")
ap.add_argument("--pack", default="brotli")
ap.add_argument("--selftest", action="store_true")
a = ap.parse_args()

env = UnityPy.load(a.src)
web_name = list(env.files.keys())[0]
web = env.files[web_name]

fonts = []
texts = []
for o in env.objects:
    if o.type == ClassIDType.Font:
        fonts.append(o)
    elif o.type == ClassIDType.TextAsset:
        texts.append(o)

if a.selftest:
    for o in fonts + texts:
        raw = o.get_raw_data()
        tree = o.read_typetree()
        o.reset()
        import UnityPy.helpers.TypeTreeHelper as TTH
        from UnityPy.streams import EndianBinaryWriter
        wr = EndianBinaryWriter(endian=o.reader.endian)
        node = o._get_typetree_node()
        TTH.write_typetree(tree, node, wr, o.assets_file)
        new = wr.bytes
        name = tree.get("m_Name", "?")
        print(f"{o.type.name:<10} {name!r:<24} raw={len(raw)} rew={len(new)} equal={raw == new}")
        if raw != new:
            # first diff
            for i, (x, y) in enumerate(zip(raw, new)):
                if x != y:
                    print("   first diff at", i, raw[max(0,i-8):i+16], new[max(0,i-8):i+16])
                    break
    sys.exit(0)

changed = False
if a.font:
    fdata = open(a.font, "rb").read()
    for o in fonts:
        tree = o.read_typetree()
        if tree.get("m_Name") != "boldpixels":
            continue
        old = tree.get("m_FontData")
        tree["m_FontData"] = list(fdata)
        o.save_typetree(tree)
        print(f"font 'boldpixels' data {len(old)} -> {len(fdata)}")
        changed = True

if a.text:
    tdata = open(a.text, "rb").read()
    for o in texts:
        tree = o.read_typetree()
        if tree.get("m_Name") != "GameText":
            continue
        old = tree.get("m_Script")
        tree["m_Script"] = tdata.decode("utf-8")
        o.save_typetree(tree)
        print(f"GameText {len(old)} -> {len(tdata)}")
        changed = True

if a.extra:
    spec = json.load(open(a.extra, encoding="utf-8"))

    def patch_strings(raw, items):
        data = bytearray(raw)
        for off, new in sorted(items, key=lambda e: -int(e[0])):
            off = int(off)
            ln = int.from_bytes(data[off:off + 4], "little")
            if ln < 0 or ln > 200000 or off + 4 + ln > len(data):
                raise SystemExit(f"bad string header at offset {off}")
            old_end = off + 4 + ln
            old_pad = (old_end + 3) & ~3
            nb = new.encode("utf-8")
            new_end = off + 4 + len(nb)
            new_pad = (new_end + 3) & ~3
            data[off:min(old_pad, len(data))] = (
                len(nb).to_bytes(4, "little") + nb + b"\x00" * (new_pad - new_end))
        return bytes(data)

    n_obj = n_str = 0
    for o in env.objects:
        fname = o.assets_file.name
        if fname in spec and str(o.path_id) in spec[fname]:
            items = spec[fname][str(o.path_id)]
            raw = o.get_raw_data()
            o.set_raw_data(patch_strings(raw, items))
            n_obj += 1
            n_str += len(items)
    print(f"extra strings: {n_str} in {n_obj} objects")
    changed = changed or n_obj > 0

if not changed:
    print("nothing changed")
    sys.exit(1)

import struct, brotli
from UnityPy.files import BundleFile, SerializedFile

def pack_web(web):
    entries = []
    for name, f in web.files.items():
        if isinstance(f, BundleFile):
            data = f.save(packer="original")
        elif isinstance(f, SerializedFile):
            data = f.save()
        else:
            data = bytes(f.bytes)
        entries.append((name, data))
    head = 16 + 4 + sum(12 + len(n.encode("utf-8")) for n, _ in entries)
    out = bytearray(b"UnityWebData1.0\0")
    out += struct.pack("<I", head)
    off = head
    for n, d in entries:
        nb = n.encode("utf-8")
        out += struct.pack("<III", off, len(d), len(nb)) + nb
        off += len(d)
    for n, d in entries:
        out += d
    return bytes(out), entries

raw, entries = pack_web(web)
for n, d in entries:
    print(f"   {n:<40} {len(d)}")
if a.pack == "raw":
    open(a.out, "wb").write(raw)
    print("wrote", a.out, "raw", len(raw))
else:
    comp = brotli.compress(raw, quality=9)
    open(a.out, "wb").write(comp)
    print("wrote", a.out, "raw", len(raw), "compressed", len(comp))
