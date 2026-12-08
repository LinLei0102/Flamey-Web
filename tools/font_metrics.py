from fontTools.ttLib import TTFont
import sys, glob
for p in ["work/raw/fontdata_37.ttf"] + glob.glob(sys.argv[1] if len(sys.argv)>1 else "-"):
    f = TTFont(p)
    upm = f["head"].unitsPerEm
    os2 = f.get("OS/2")
    hhea = f["hhea"]
    name = f["name"].getDebugName(4)
    print(p, "|", name, "| upm", upm, "| asc", hhea.ascent, "desc", hhea.descent,
          "| cap", getattr(os2, "sCapHeight", None), "| lineGap", hhea.lineGap,
          "| glyphs", f["maxp"].numGlyphs)
    if os2: print("   typo", os2.sTypoAscender, os2.sTypoDescender, "win", os2.usWinAscent, os2.usWinDescent, "x-height", getattr(os2,"sxHeight",None))
