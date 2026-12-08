from PIL import Image
box = (40, 20, 200, 60)
for tag, path in [("en", "work/shots_en/p06.png"), ("zh", "work/shots/p06.png")]:
    im = Image.open(path).crop(box)
    im.resize((im.width*6, im.height*6), Image.NEAREST).save(f"work/zoom_{tag}_heat.png")
print("ok")
