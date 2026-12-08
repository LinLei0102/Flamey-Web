from PIL import Image
for tag, path in [("en", "work/shots_en/p06.png"), ("zh", "work/shots/p06.png")]:
    im = Image.open(path)
    im.crop((0, 0, 420, 60)).resize((420*3, 60*3), Image.NEAREST).save(f"work/cmp_{tag}_left.png")
    im.crop((560, 0, 960, 60)).resize((400*3, 60*3), Image.NEAREST).save(f"work/cmp_{tag}_right.png")
print("ok")
