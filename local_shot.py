import sys, asyncio
from playwright.async_api import async_playwright

TAG = sys.argv[1] if len(sys.argv) > 1 else "local"

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome")
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=3,
                                  is_mobile=True, has_touch=True, locale="ko-KR")
        pg = await ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto("file:///workspace/work/dandan-2027-luck/index.html", wait_until="load")
        await pg.wait_for_timeout(1500)
        await pg.screenshot(path=f"/workspace/downloads/_local_{TAG}.png")
        print("errors:", errs)
        await b.close()

asyncio.run(main())
