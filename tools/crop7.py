from PIL import Image
im = Image.open("work/shots/z1-hud.png")
im.crop((40, 20, 250, 60)).resize((210*5, 40*5), Image.NEAREST).save("work/z_heat2.png")
print("ok")
