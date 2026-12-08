# -*- coding: utf-8 -*-
"""Load the Unity WebGL build in Chromium, wait for boot, screenshot, dump console."""
import asyncio, sys, json, os
from playwright.async_api import async_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8099/index.html"
OUT = sys.argv[2] if len(sys.argv) > 2 else "work/shot.png"
WAIT = float(sys.argv[3]) if len(sys.argv) > 3 else 25

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
                "--use-gl=angle", "--disable-gpu-sandbox", "--no-sandbox",
                "--autoplay-policy=no-user-gesture-required",
            ],
        )
        page = await browser.new_page(viewport={"width": 960, "height": 600})
        logs = []
        page.on("console", lambda m: logs.append(f"[{m.type}] {m.text}"))
        page.on("pageerror", lambda e: logs.append(f"[pageerror] {e}"))
        await page.goto(URL, wait_until="domcontentloaded")
        await asyncio.sleep(WAIT)
        # state probe
        info = await page.evaluate("""() => {
          const c = document.getElementById('unity-canvas');
          const gl = c && (c.getContext('webgl2') || c.getContext('webgl'));
          return { canvas: c ? [c.width, c.height] : null, gl: !!gl,
                   loading: document.getElementById('loading')?.hidden,
                   title: document.title };
        }""")
        await page.screenshot(path=OUT)
        print(json.dumps(info))
        print("\n".join(logs[-40:]))
        await browser.close()

asyncio.run(main())
