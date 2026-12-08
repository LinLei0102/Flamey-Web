from PIL import Image
im = Image.open("work/shots/h_heat.png")
im.crop((30, 15, 260, 60)).resize((230*4, 45*4), Image.NEAREST).save("work/z_heat3.png")
print("ok")
