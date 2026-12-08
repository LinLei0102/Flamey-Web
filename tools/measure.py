from PIL import Image
im = Image.open("work/shot1.png").convert("L")
px = im.load()
def bbox(x0,y0,x1,y1,thr=110):
    xs=[];ys=[]
    for y in range(y0,y1):
        for x in range(x0,x1):
            if px[x,y] > thr:
                xs.append(x);ys.append(y)
    if not xs: return None
    return dict(x=(min(xs),max(xs)), y=(min(ys),max(ys)), w=max(xs)-min(xs)+1, h=max(ys)-min(ys)+1)
print("English word:", bbox(730, 358, 812, 400))
print("New Game:", bbox(655, 278, 815, 318))
print("Settings:", bbox(680, 415, 790, 445))
# row profile of 'E' column region to see stroke widths
rows = {}
for y in range(355, 400):
    row = "".join("#" if px[x,y] > 110 else "." for x in range(728, 760))
    if "#" in row: rows[y] = row
for y in sorted(rows): print(y, rows[y])
