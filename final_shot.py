import asyncio
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

URL = "https://dandankong95.github.io/dandan-2027-luck/"
OUT = "/workspace/downloads"
SANS_B = "/workspace/fonts/NanumGothic-Bold.ttf"
SANS = "/workspace/fonts/NanumGothic-Regular.ttf"

async def capture():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome")
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=3,
                                  is_mobile=True, has_touch=True, locale="ko-KR")
        pg = await ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(URL, wait_until="networkidle")
        await pg.wait_for_timeout(1200)
        await pg.screenshot(path=f"{OUT}/미니웹툴_2027운세_인트로.png")

        await pg.click("#start"); await pg.wait_for_timeout(450)
        await pg.click('#zodiacGrid .z[data-key="pig"]'); await pg.wait_for_timeout(600)
        for idx in (2, 2, 3):
            await pg.locator("#opts .opt").nth(idx).click()
            await pg.wait_for_timeout(400)
        await pg.wait_for_timeout(2500)
        await pg.screenshot(path=f"{OUT}/_final_result_top.png")
        print("score:", await pg.locator("#scoreNum").inner_text(),
              await pg.locator("#gradeBadge").inner_text(),
              await pg.locator("#luckColor").inner_text(),
              "/", await pg.locator("#luckItem").inner_text())
        print("page error:", errs)

        await pg.evaluate("document.querySelector('.reco-wrap').scrollIntoView({block:'center'})")
        await pg.wait_for_timeout(800)
        await pg.screenshot(path=f"{OUT}/_final_banners.png")

        await pg.screenshot(path=f"{OUT}/미니웹툴_2027운세_결과_전체.png", full_page=True)
        await b.close()

asyncio.run(capture())

# ── 3단 콜라주 ──
paths = [f"{OUT}/미니웹툴_2027운세_인트로.png", f"{OUT}/_final_result_top.png", f"{OUT}/_final_banners.png"]
caps = ["1 · 시작 화면", "2 · 결과 카드", "3 · 추천 배너"]
shots = [Image.open(p).convert("RGB") for p in paths]
W, H = shots[0].size

SCALE = 0.62
w, h = int(W * SCALE), int(H * SCALE)
shots = [s.resize((w, h), Image.LANCZOS) for s in shots]

PAD = 70
GAP = 46
CAP_H = 84
canvas_w = PAD * 2 + w * 3 + GAP * 2
canvas_h = PAD * 2 + h + CAP_H + 90

canvas = Image.new("RGB", (canvas_w, canvas_h), (18, 13, 30))
d = ImageDraw.Draw(canvas)
for y in range(canvas_h):
    t = y / canvas_h
    d.line([(0, y), (canvas_w, y)], fill=(int(18 + 14 * t), int(13 + 10 * t), int(30 + 24 * t)))

# 은은한 빛
glow = Image.new("RGB", (canvas_w, canvas_h), (0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([canvas_w // 2 - 520, -420, canvas_w // 2 + 520, 420], fill=(84, 64, 38))
gd.ellipse([-300, canvas_h - 420, 520, canvas_h + 200], fill=(46, 36, 68))
glow = glow.filter(ImageFilter.GaussianBlur(180))
canvas = Image.fromarray(np.clip(np.asarray(canvas).astype(int) + np.asarray(glow).astype(int) * 0.8, 0, 255).astype(np.uint8))
d = ImageDraw.Draw(canvas)

f_cap = ImageFont.truetype(SANS_B, 27)
f_title = ImageFont.truetype(SANS_B, 34)
f_sub = ImageFont.truetype(SANS, 24)

# 제목
title = "2027 정미년 내 재물운 테스트 · 모바일 화면"
tw = d.textlength(title, font=f_title)
d.text(((canvas_w - tw) / 2, 34), title, font=f_title, fill=(244, 232, 206))
sub = "dandankong95.github.io/dandan-2027-luck"
sw = d.textlength(sub, font=f_sub)
d.text(((canvas_w - sw) / 2, canvas_h - 62), sub, font=f_sub, fill=(150, 138, 168))

for i, (s, cap) in enumerate(zip(shots, caps)):
    x = PAD + i * (w + GAP)
    y = 110
    # 그림자
    sh = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([x + 8, y + 14, x + w + 14, y + h + 22], radius=40, fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(22))
    canvas.paste(Image.alpha_composite(canvas.convert("RGBA"), sh).convert("RGB"), (0, 0))

    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w, h], radius=34, fill=255)
    canvas.paste(s, (x, y), mask)
    d.rounded_rectangle([x, y, x + w, y + h], radius=34, outline=(232, 198, 138, 120), width=2)

    cw = d.textlength(cap, font=f_cap)
    d.text((x + (w - cw) / 2, y + h + 26), cap, font=f_cap, fill=(226, 210, 178))

canvas.save(f"{OUT}/미니웹툴_2027운세_완성_2026-12-05.png", optimize=True)
print("collage saved", canvas.size)
