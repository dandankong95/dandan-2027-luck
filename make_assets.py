import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1200, 630
SERIF = "/usr/share/fonts/pickle-hwp/NotoSerifCJKkr-Regular.otf"
SANS_B = "/workspace/fonts/NanumGothic-Bold.ttf"
SANS = "/workspace/fonts/NanumGothic-Regular.ttf"
SANS_EB = "/workspace/fonts/NanumGothic-ExtraBold.ttf"

# ── 배경 그라데이션 ──
base = Image.new("RGB", (W, H), (23, 17, 38))
d = ImageDraw.Draw(base)
for y in range(H):
    t = y / H
    r = int(23 + (38 - 23) * t)
    g = int(17 + (26 - 17) * t)
    b = int(38 + (60 - 38) * t)
    d.line([(0, y), (W, y)], fill=(r, g, b))

# ── 은은한 빛 번짐 ──
glow = Image.new("RGB", (W, H), (0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([W - 430, -260, W + 180, 300], fill=(96, 74, 40))
gd.ellipse([-220, -160, 420, 320], fill=(48, 40, 72))
gd.ellipse([260, H - 260, W - 120, H + 200], fill=(56, 40, 50))
glow = glow.filter(ImageFilter.GaussianBlur(150))
base = Image.blend(base, Image.new("RGB", (W, H), (0, 0, 0)), 0.0)
base = Image.composite(base, base, Image.new("L", (W, H), 255))
base = Image.blend(base, Image.new("RGB", (W, H), (0, 0, 0)), 0)
# add glow additively
import numpy as np
a = np.asarray(base).astype(np.int16)
b = np.asarray(glow).astype(np.int16)
out = np.clip(a + (b * 0.85), 0, 255).astype(np.uint8)
img = Image.fromarray(out)
d = ImageDraw.Draw(img)

# ── 별 ──
random.seed(2027)
for _ in range(150):
    x, y = random.uniform(0, W), random.uniform(0, H)
    s = random.choice([1, 1, 1, 2])
    al = random.randint(60, 200)
    d.ellipse([x, y, x + s, y + s], fill=(255, 246, 228, al))

# ── 달 ──
moon = Image.new("RGBA", (420, 420), (0, 0, 0, 0))
md = ImageDraw.Draw(moon)
for i in range(60, 0, -1):
    rr = 105 + i * 1.6
    alpha = int(2.2 * (60 - i) / 60 * 1.6)
    md.ellipse([210 - rr, 210 - rr, 210 + rr, 210 + rr], fill=(232, 198, 138, min(alpha, 26)))
md.ellipse([105, 105, 315, 315], fill=(246, 232, 203, 255))
md.ellipse([105, 105, 315, 315], outline=(255, 250, 238, 220), width=2)
# 달 표면
md.ellipse([150, 160, 192, 202], fill=(228, 208, 172, 255))
md.ellipse([222, 128, 248, 154], fill=(230, 210, 176, 255))
md.ellipse([236, 226, 274, 264], fill=(226, 205, 168, 255))
md.ellipse([146, 240, 168, 262], fill=(232, 213, 180, 255))
moon = moon.filter(ImageFilter.GaussianBlur(0.6))
img.paste(moon, (835, 40), moon)

# ── 텍스트 ──
f_eyebrow = ImageFont.truetype(SANS_B, 26)
f_title = ImageFont.truetype(SERIF, 96)
f_title2 = ImageFont.truetype(SERIF, 86)
f_sub = ImageFont.truetype(SANS, 33)
f_small = ImageFont.truetype(SANS, 24)
f_brand = ImageFont.truetype(SANS_B, 24)

GOLD = (232, 198, 138)
CREAM = (251, 241, 223)
DIM = (196, 183, 212)

x0 = 96
d.text((x0, 100), "2 0 2 7   ·   정 미 년   ·   양 의 해", font=f_eyebrow, fill=GOLD)

d.text((x0 - 4, 146), "내 재물운,", font=f_title, fill=CREAM)
d.text((x0 - 4, 266), "2027년엔 몇 점일까?", font=f_title2, fill=GOLD)

d.text((x0, 412), "띠 하나 고르고, 세 가지만 누르면 끝", font=f_sub, fill=DIM)
d.text((x0, 466), "재물운 점수 · 행운 컬러 · 행운 아이템 · 한 줄 조언", font=f_sub, fill=DIM)

# 하단 브랜드
d.text((x0, 556), "단단콩의 취향기록", font=f_brand, fill=(232, 198, 138))
d.text((x0 + 232, 559), "·  30초 무료 테스트", font=f_small, fill=(150, 137, 168))

img.save("/workspace/work/dandan-2027-luck/og.png", optimize=True)
print("og saved", img.size)

# ── 파비콘 180 ──
ic = Image.new("RGBA", (540, 540), (0, 0, 0, 0))
idd = ImageDraw.Draw(ic)
idd.rounded_rectangle([0, 0, 540, 540], radius=120, fill=(30, 22, 48, 255))
for i in range(40, 0, -1):
    rr = 150 + i * 1.4
    a = int(60 * (40 - i) / 40)
    idd.ellipse([270 - rr, 250 - rr, 270 + rr, 250 + rr], fill=(232, 198, 138, a))
idd.ellipse([110, 90, 430, 410], fill=(246, 232, 203, 255))
idd.ellipse([170, 160, 215, 205], fill=(226, 205, 168, 255))
idd.ellipse([270, 130, 300, 160], fill=(228, 208, 172, 255))
idd.ellipse([300, 290, 345, 335], fill=(222, 200, 162, 255))
# 동전
idd.ellipse([300, 372, 470, 505], fill=(226, 186, 116, 255))
idd.ellipse([300, 372, 470, 505], outline=(255, 240, 208, 255), width=6)
idd.ellipse([362, 412, 408, 458], fill=(255, 240, 208, 255))
ic = ic.filter(ImageFilter.GaussianBlur(0.4))
ic.resize((180, 180), Image.LANCZOS).save("/workspace/work/dandan-2027-luck/apple-touch-icon.png", optimize=True)
ic.resize((512, 512), Image.LANCZOS).save("/workspace/work/dandan-2027-luck/icon-512.png", optimize=True)
print("icons saved")
