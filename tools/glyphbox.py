from fontTools.ttLib import TTFont
f = TTFont("work/raw/fontdata_37.ttf")
upm = f["head"].unitsPerEm
cmap = f.getBestCmap()
glyf = f["glyf"]
hmtx = f["hmtx"]
for ch in "NEWGSagb1":
    gn = cmap.get(ord(ch))
    if not gn: print(ch, "missing"); continue
    g = glyf[gn]
    adv = hmtx[gn][0]
    print(f"{ch!r} glyph={gn} yMin={getattr(g,'yMin',None)} yMax={getattr(g,'yMax',None)} h={(getattr(g,'yMax',0)-getattr(g,'yMin',0))} adv={adv} -> adv_px@16={(adv/upm*16):.2f} h_px@16={(getattr(g,'yMax',0)-getattr(g,'yMin',0))/upm*16:.2f}")
