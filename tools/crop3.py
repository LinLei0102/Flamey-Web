from PIL import Image
im = Image.open("work/shots/p06.png")
im.crop((0, 0, 420, 60)).resize((420*3, 60*3), Image.NEAREST).save("work/c_hud_left.png")
im.crop((220, 480, 700, 560)).resize((480*2, 80*2), Image.NEAREST).save("work/c_dlg.png")
im.crop((560, 0, 960, 60)).resize((400*3, 60*3), Image.NEAREST).save("work/c_hud_right.png")
im.crop((0, 60, 240, 165)).resize((240*3, 105*3), Image.NEAREST).save("work/c_task.png")
print("ok")
