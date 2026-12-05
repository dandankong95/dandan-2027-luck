import asyncio, json
from playwright.async_api import async_playwright

URL = "https://dandankong95.github.io/dandan-2027-luck/"
OUT = "/workspace/downloads"

async def main():
    logs = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path="/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome")
        ctx = await browser.new_context(
            viewport={"width": 390, "height": 844},
            device_scale_factor=3,
            is_mobile=True,
            has_touch=True,
            locale="ko-KR",
            user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
        )
        page = await ctx.new_page()
        page.on("console", lambda m: logs.append(("console:" + m.type, m.text)))
        page.on("pageerror", lambda e: logs.append(("pageerror", str(e))))

        r = await page.goto(URL, wait_until="networkidle")
        print("status", r.status)
        await page.wait_for_timeout(1200)
        await page.screenshot(path=f"{OUT}/_step1_intro.png")

        # 띠 개수 확인
        n = await page.locator("#zodiacGrid .z").count()
        print("zodiac buttons:", n)

        await page.click("#start")
        await page.wait_for_timeout(500)
        await page.screenshot(path=f"{OUT}/_step2_zodiac.png")

        await page.click('#zodiacGrid .z[data-key="pig"]')
        await page.wait_for_timeout(700)
        await page.screenshot(path=f"{OUT}/_step3_q1.png")

        # 3문항: 각 첫 선택지 순서대로
        for i in range(3):
            opts = page.locator("#opts .opt")
            cnt = await opts.count()
            print("q", i + 1, "options:", cnt, "title:", await page.locator("#qTitle").inner_text())
            await opts.nth([2, 2, 3][i]).click()
            await page.wait_for_timeout(500)

        await page.wait_for_timeout(2200)
        await page.screenshot(path=f"{OUT}/_step4_result_top.png")

        score = await page.locator("#scoreNum").inner_text()
        color = await page.locator("#luckColor").inner_text()
        item = await page.locator("#luckItem").inner_text()
        grade = await page.locator("#gradeBadge").inner_text()
        print("RESULT:", grade, score, "|", color, "|", item)
        print("url:", page.url)

        await page.screenshot(path=f"{OUT}/_step5_result_full.png", full_page=True)

        # 배너 링크 확인
        hrefs = await page.eval_on_selector_all(".reco", "els => els.map(e => e.getAttribute('href'))")
        print("banners:", json.dumps(hrefs, ensure_ascii=False))

        # 공유 링크 재현 테스트
        link = page.url
        p2 = await ctx.new_page()
        await p2.goto(link, wait_until="networkidle")
        await p2.wait_for_timeout(1800)
        s2 = await p2.locator("#scoreNum").inner_text()
        g2 = await p2.locator("#gradeBadge").inner_text()
        note = await p2.locator("#friendNote").inner_text()
        print("restore:", g2, s2, "|", note.replace("\n", " "))
        await p2.screenshot(path=f"{OUT}/_step6_shared.png")

        # 데스크톱 보기도 확인
        ctx2 = await browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        p3 = await ctx2.new_page()
        await p3.goto(URL, wait_until="networkidle")
        await p3.wait_for_timeout(900)
        await p3.screenshot(path=f"{OUT}/_desktop_intro.png")

        await browser.close()

    print("LOGS:")
    for l in logs:
        print(" ", l)

asyncio.run(main())
