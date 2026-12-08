from PIL import Image
im = Image.open("work/shot1.png")
im.crop((590, 330, 880, 400)).resize((290*4, 70*4), Image.NEAREST).save("work/crop_lang.png")
im.crop((20, 375, 460, 460)).resize((440*3, 85*3), Image.NEAREST).save("work/crop_body.png")
print("ok")
