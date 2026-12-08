# -*- coding: utf-8 -*-
"""Drive the Unity WebGL build with scripted clicks/screenshots."""
import asyncio, json, sys, os
from playwright.async_api import async_playwright

URL = sys.argv[1]
ACTIONS = json.load(open(sys.argv[2], encoding="utf-8"))
OUTDIR = sys.argv[3] if len(sys.argv) > 3 else "work/shots"
os.makedirs(OUTDIR, exist_ok=True)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(headless=True, args=[
            "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--use-gl=angle",
            "--disable-gpu-sandbox", "--no-sandbox", "--autoplay-policy=no-user-gesture-required"])
        page = await b.new_page(viewport={"width": 960, "height": 600})
        logs = []
        page.on("console", lambda m: logs.append(f"[{m.type}] {m.text}"))
        page.on("pageerror", lambda e: logs.append(f"[pageerror] {e}"))
        await page.goto(URL, wait_until="domcontentloaded")
        for i, act in enumerate(ACTIONS):
            kind = act.get("do")
            if kind == "wait":
                await asyncio.sleep(act.get("s", 1))
            elif kind == "click":
                x, y = (act[0], act[1]) if isinstance(act, list) else (act["x"], act["y"])
                await page.mouse.move(x, y)
                await asyncio.sleep(0.25)
                await page.mouse.click(x, y)
            elif kind == "move":
                await page.mouse.move(act["x"], act["y"])
            elif kind == "key":
                await page.keyboard.press(act["key"])
            elif kind == "down":
                await page.keyboard.down(act["key"])
            elif kind == "up":
                await page.keyboard.up(act["key"])
            elif kind == "shot":
                p_ = os.path.join(OUTDIR, act["name"] + ".png")
                await page.screenshot(path=p_)
                print("shot", p_)
            elif kind == "eval":
                print("eval:", await page.evaluate(act["js"]))
        await b.close()
        errs = [l for l in logs if l.startswith("[error]") or "pageerror" in l]
        if errs:
            print("CONSOLE ERRORS:")
            print("\n".join(errs[:20]))

asyncio.run(main())
