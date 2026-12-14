# 除雪機が進まない・曲がる原因ショート（12/14）用の縦カード H0〜H4。出典：Willbe公式FAQ「故障かな？」（josetsuki_research/公式FAQ_ヤマハWillbe_2026-10-19.md）。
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





ph = Image.open(img_dir / "Q12_v.png").convert("RGB").resize((W, H), Image.LANCZOS)
k0 = shade(ph, 760, 230, 60); d = ImageDraw.Draw(k0)
center(d, 250, "除雪機が進まない・曲がる", 74, WHITE)
mixed(d, 410, [("原因", ORANGE), ("は？", WHITE)], 110)
k0.convert("RGB").save(img_dir / "H0.png")

def one(no, title, sub, out):
    k = snow_bg(); d = ImageDraw.Draw(k)
    head(d, no, title)
    box(d, 400, 860)
    center(d, 560, sub[0], 64, NAVY)
    center(d, 680, sub[1], 52, GRAY)
    center(d, 1000, "※Willbe公式「故障かな？と思ったら」", 40, GRAY)
    k.save(img_dir / out)
one("1", "走らない", ("スプロケットのピン", "ベルトを確かめる"), "H1.png")
one("2", "片方に曲がる", ("クローラー（キャタピラ）の", "張りを確かめる"), "H2.png")

k = snow_bg(); d = ImageDraw.Draw(k)
center(d, 300, "部品の交換や調整は", 64, NAVY)
box(d, 420, 900)
mixed(d, 560, [("販売店", ORANGE), ("・", NAVY), ("修理店", ORANGE), ("に相談", NAVY)], 70)
center(d, 720, "確かめるときは", 56, GRAY)
center(d, 810, "エンジンを止めてキーを抜く", 60, NAVY)
k.save(img_dir / "H3.png")

k = snow_bg(); d = ImageDraw.Draw(k)
center(d, 360, "故障かな？と思ったら", 64, NAVY)
mixed(d, 490, [("取扱説明書", ORANGE), ("を見る", NAVY)], 72)
d.rounded_rectangle([90, 640, W - 90, 1000], radius=28, fill=NAVY)
center(d, 740, "あなたの除雪機は", 56, WHITE)
mixed(d, 860, [("何年目", ORANGE), ("ですか？", WHITE)], 84)
center(d, 1160, "今買える旧ヤマハ機は関連動画から", 50, NAVY)
k.save(img_dir / "H4.png")
print("cards: H0〜H4")
