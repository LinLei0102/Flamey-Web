from PIL import Image
im = Image.open("work/shot1.png").convert("L")
px = im.load()
def art(x0,y0,x1,y1,thr=80):
    for y in range(y0,y1):
        print(f"{y:4d} " + "".join("#" if px[x,y] > thr else "." for x in range(x0,x1)))
print("== Language label ==")
art(676, 335, 764, 352)
