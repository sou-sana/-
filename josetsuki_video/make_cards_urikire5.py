# 11月に売り切れた除雪機7台ショート（11/30）用の縦カード U0〜U4。在庫は josetsuki_monitor（Issue #48〜#78）と販売ページ（11/28確認）。
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

root = Path(__file__).parent
img_dir = root / "images"
W, H = 1080, 1920
NAVY = (0x0D, 0x2A, 0x47)
ORANGE = (0xF2, 0x6B, 0x0F)
GRAY = (0x55, 0x6B, 0x80)
LINE = (0xC9, 0xD8, 0xE6)
WHITE = (255, 255, 255)
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"


def font(size):
    return ImageFont.truetype(FONT, size, index=0)


def snow_bg():
    """V1(雪の家)をぼかして白く飛ばした背景。"""
    bg = Image.open(img_dir / "V1.png").convert("RGB").resize((W, H))
    bg = bg.filter(ImageFilter.GaussianBlur(18))
    return Image.blend(bg, Image.new("RGB", (W, H), WHITE), 0.55)


def center(d, y, text, size, fill):
    d.text((W // 2, y), text, font=font(size), fill=fill, anchor="mm")


def mixed(d, y, parts, size):
    """色違いの文字列を中央揃えで1行に並べる。parts=[(text, color), ...]"""
    x = W / 2 - sum(font(size).getlength(t) for t, _ in parts) / 2
    for t, c in parts:
        d.text((x, y), t, font=font(size), fill=c, anchor="lm")
        x += font(size).getlength(t)


def box(d, top, bottom, fill=WHITE):
    d.rounded_rectangle([60, top, W - 60, bottom], radius=26, fill=fill,
                        outline=None if fill == NAVY else LINE, width=3)




def shade(img, h, a0, a1):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for y in range(h):
        od.line([(0, y), (W, y)], fill=NAVY + (int(a0 - (a0 - a1) * y / h),))
    return Image.alpha_composite(img.convert("RGBA"), ov)


def head(d, no, title, color=NAVY):
    d.rounded_rectangle([60, 170, 200, 310], radius=24, fill=ORANGE)
    d.text((130, 240), no, font=font(90), fill=WHITE, anchor="mm")
    d.text((240, 240), title, font=font(70), fill=color, anchor="lm")




ph = Image.open(img_dir / "Q13_v.png").convert("RGB").resize((W, H), Image.LANCZOS)
k0 = shade(ph, 760, 230, 60); d = ImageDraw.Draw(k0)
center(d, 250, "11月に売り切れた除雪機", 84, WHITE)
mixed(d, 420, [("7", ORANGE), ("機種", WHITE)], 140)
k0.convert("RGB").save(img_dir / "U0.png")

def lst(title, rows, out):
    k = snow_bg(); d = ImageDraw.Draw(k)
    center(d, 260, title, 72, NAVY)
    box(d, 380, 380 + 200 * len(rows) + 60)
    for i, (a, b2) in enumerate(rows):
        y = 470 + i * 200
        center(d, y, a, 70, NAVY)
        center(d, y + 80, b2, 50, GRAY)
    center(d, 380 + 200 * len(rows) + 140, "※通販店1店の掲載表示（毎日記録）", 40, GRAY)
    k.save(img_dir / out)
lst("60cm・70cm", [("YT1070（11/13）", "ヤマハ 70cm・48万円"), ("HSS760nJ（11/22）", "ホンダ 60cm・41万円"), ("HSS970nJ（11/24）", "ホンダ 70cm・51万円"), ("YSF1070T-B（11/27）", "ウィルビー 70cm・74万円")], "U1.png")
lst("80cm・ハイブリッド", [("HSS1370iJX（11/14）", "ホンダ クロスオーガ・74万円"), ("SXC1380H（11/15）", "和同 80cm・79.8万円"), ("HSS960iJX（11/19）", "ホンダ クロスオーガ・69.8万円")], "U2.png")

k = snow_bg(); d = ImageDraw.Draw(k)
center(d, 260, "11月30日に買えるのは", 72, NAVY)
box(d, 380, 1260)
rows = [("60cm", "YT660 39.9万円／YSF860 54万円"), ("70cm", "SXC1070H 58万円／YSF1070T 68万円"), ("80cm", "HSM1380iJN 86万円（予約）")]
for i, (a, b2) in enumerate(rows):
    y = 480 + i * 260
    center(d, y, a, 76, ORANGE)
    center(d, y + 100, b2, 52, NAVY)
k.save(img_dir / "U3.png")

k = snow_bg(); d = ImageDraw.Draw(k)
center(d, 360, "12月も在庫は動きます", 64, NAVY)
mixed(d, 490, [("欲しい機種は", NAVY), ("早めに確認", ORANGE)], 72)
d.rounded_rectangle([90, 640, W - 90, 1000], radius=28, fill=NAVY)
center(d, 740, "あなたが探しているのは", 56, WHITE)
mixed(d, 860, [("何cm", ORANGE), ("？", WHITE)], 90)
center(d, 1160, "70cmのSXC1070Hは関連動画から", 52, NAVY)
k.save(img_dir / "U4.png")
print("cards: U0〜U4")
