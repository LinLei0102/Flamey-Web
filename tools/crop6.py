from PIL import Image
im = Image.open("work/shots/q01-dlg.png")
im.crop((400, 540, 600, 560)).resize((200*6, 20*6), Image.NEAREST).save("work/z_next.png")
im.crop((790, 565, 900, 585)).resize((110*6, 20*6), Image.NEAREST).save("work/z_skip.png")
im2 = Image.open("work/shots/q03-upgrades.png")
im2.crop((200, 510, 760, 550)).resize((560*2, 40*2), Image.NEAREST).save("work/z_ctrl.png")
print("ok")
