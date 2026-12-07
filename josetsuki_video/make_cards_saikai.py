# SXC1380H 注文再開ショート（12/7）用の縦カード G0〜G4。在庫は Issue #89 と販売ページ（12/7確認）、機能は和同公式（josetsuki_research/公式FAQ_ホンダ_2026-10-19.md の追記）。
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




ph = Image.open(img_dir / "Q16_v.png").convert("RGB").resize((W, H), Image.LANCZOS)
k0 = shade(ph, 760, 230, 60); d = ImageDraw.Draw(k0)
center(d, 250, "売り切れた80cm除雪機", 84, WHITE)
mixed(d, 410, [("注文", WHITE), ("再開", ORANGE)], 120)
k0.convert("RGB").save(img_dir / "G0.png")

k = snow_bg(); d = ImageDraw.Draw(k)
center(d, 260, "12月7日", 80, NAVY)
box(d, 380, 860, NAVY)
center(d, 480, "和同", 60, WHITE)
center(d, 630, "SXC1380H", 110, WHITE)
center(d, 780, "80cm・79.8万円", 60, WHITE)
mixed(d, 1040, [("1月入荷予定分", ORANGE), ("で再開", NAVY)], 72)
center(d, 1180, "11月15日にいったん売り切れ", 48, GRAY)
center(d, 1270, "※通販店1店の掲載表示", 40, GRAY)
k.save(img_dir / "G1.png")

k = snow_bg(); d = ImageDraw.Draw(k)
center(d, 260, "どんな機種？（和同公式）", 64, NAVY)
box(d, 380, 1180)
for i, (a, b2) in enumerate([("電動サイドクラッチ", "軽く握って旋回"), ("オーガローリング", "除雪部の傾きを手元で変える"), ("バックオートリフト", "下がると除雪部が自動で上がる")]):
    y = 480 + i * 240
    center(d, y, a, 70, NAVY)
    center(d, y + 90, b2, 50, GRAY)
k.save(img_dir / "G2.png")

k = snow_bg(); d = ImageDraw.Draw(k)
center(d, 260, "今買える80cm", 72, NAVY)
box(d, 380, 1100)
for i, (a, b2) in enumerate([("SXC1380H", "79.8万円（1月入荷予定）"), ("HSM1380iJN", "86万円（予約受付中）"), ("HSM1380iJR", "96万円（ローリングつき）")]):
    y = 480 + i * 220
    center(d, y, a, 76, NAVY)
    center(d, y + 90, b2, 50, ORANGE if i == 0 else GRAY)
k.save(img_dir / "G3.png")

k = snow_bg(); d = ImageDraw.Draw(k)
center(d, 360, "届くのは1月の予定", 64, NAVY)
mixed(d, 490, [("届く時期を", NAVY), ("店に確認", ORANGE)], 72)
d.rounded_rectangle([90, 640, W - 90, 1000], radius=28, fill=NAVY)
center(d, 740, "あなたの家は", 56, WHITE)
mixed(d, 860, [("何cm", ORANGE), ("がちょうどいい？", WHITE)], 72)
center(d, 1160, "今買える旧ヤマハ機は関連動画から", 50, NAVY)
k.save(img_dir / "G4.png")
print("cards: G0〜G4")
