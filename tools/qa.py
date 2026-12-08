# -*- coding: utf-8 -*-
"""Static QA for the Chinese GameText: coverage, placeholders, leftovers, terminology."""
import json, re, collections, sys

src = json.load(open("work/raw/GameText.raw", encoding="utf-8-sig"))
zh = json.load(open("work/zh.json", encoding="utf-8"))
en = {e["key"]: e["en"] for e in src["entries"]}

fail = 0
def check(name, ok, detail=""):
    global fail
    print(("PASS  " if ok else "FAIL  ") + name + ("  " + detail if detail else ""))
    if not ok: fail += 1

missing = [k for k in en if k not in zh]
extra = [k for k in zh if k not in en]
check("key coverage", not missing and not extra, f"missing={missing[:5]} extra={extra[:5]}")

PH = re.compile(r"\{\d+\}")
bad_ph = []
for k, e in en.items():
    a = sorted(PH.findall(e)); b = sorted(PH.findall(zh.get(k, "")))
    if a != b:
        bad_ph.append((k, e, zh.get(k), a, b))
check("placeholder multiset", not bad_ph, str(bad_ph[:4]))

KEYTOK = re.compile(r"\[[^\]]{1,24}\]")
bad_tok = []
for k, e in en.items():
    a = KEYTOK.findall(e); b = KEYTOK.findall(zh.get(k, ""))
    if len(a) != len(b):
        bad_tok.append((k, e, zh.get(k), a, b))
check("bracket key hints", not bad_tok, str(bad_tok[:4]))

NEWLINE = [(k, en[k], zh[k]) for k in en if en[k].count("\n") != zh.get(k, "").count("\n")]
check("newline count", not NEWLINE, str(NEWLINE[:3]))

leftover = []
for k, e in en.items():
    z = zh.get(k, "")
    if z == e and len(re.findall(r"[A-Za-z]{3,}", e)) >= 2 and not re.fullmatch(r"[\W\d\sA-Za-z_.:/()\-]*", e):
        leftover.append((k, e))
check("no untranslated duplicates", not leftover, str(leftover[:6]))

# latin words still present in chinese that are not brand/known tokens
ALLOW = {"Flamey", "FLAMEY", "PostHog", "PgUp", "PgDn", "Tab", "Esc", "Space", "Enter",
         "LMB", "WASD", "Energy", "Demo", "DEMO", "MAX", "NEW", "Sootling", "Sootlings",
         "II", "III", "English"}
latin = collections.Counter()
for k, z in zh.items():
    for w in re.findall(r"[A-Za-z]{2,}", z):
        latin[w] += 1
unexpected = {w: c for w, c in latin.items() if w not in ALLOW}
print("  latin tokens kept in zh:", dict(latin.most_common(30)))
check("latin tokens are intentional", not unexpected, str(unexpected))

TERMS = {
    "Heat": "热量", "Energy": "能量", "Sootlings": "煤灰仔", "Sootling": "煤灰仔",
    "Constellation": "星座", "Constellations": "星座", "Backpack": "背包",
    "Jackhammer": "风镐", "hearth": "火塘", "Hearth": "火塘", "scrap": "废料",
    "coal": "煤炭",
}
drift = []
for term, cn in TERMS.items():
    for k, e in en.items():
        if re.search(r"\b" + term + r"\b", e):
            z = zh.get(k, "")
            if cn not in z and not re.search(r"\b" + term + r"\b", z):
                drift.append((term, k, e[:40], z[:30]))
print("  term drift candidates:", len(drift))
for d in drift[:25]:
    print("    ", d)

print("\nTOTAL FAILURES:", fail)
sys.exit(1 if fail else 0)
