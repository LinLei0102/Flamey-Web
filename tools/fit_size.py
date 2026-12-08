from PIL import Image, ImageDraw, ImageFont
import itertools
# target: screenshot "New Game" ink bbox width 94, height 13 (cap)
target_w, target_h = 94, 13
for size in range(14, 34):
    f = ImageFont.truetype("work/raw/fontdata_37.ttf", size)
    img = Image.new("L", (400, 80), 0)
    d = ImageDraw.Draw(img)
    d.text((20, 20), "New Game", font=f, fill=255)
    bb = img.getbbox()
    if not bb: continue
    w_, h_ = bb[2]-bb[0], bb[3]-bb[1]
    print(f"size={size:2d} w={w_:3d} h={h_:2d}  {'<<< match' if abs(w_-target_w)<=3 and abs(h_-target_h)<=1 else ''}")
print("--- also 'Language' style candidates (label h?) and 'Settings'")
