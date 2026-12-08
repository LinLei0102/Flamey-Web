from PIL import Image
im = Image.open("work/shots/zh-01-menu.png")
im.crop((640, 272, 890, 400)).resize((250*4, 128*4), Image.NEAREST).save("work/crop_zh_menu.png")
im.crop((660, 405, 850, 495)).resize((190*4, 90*4), Image.NEAREST).save("work/crop_zh_menu2.png")
print("ok")
