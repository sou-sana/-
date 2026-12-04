# 急に雪が飛ばなくなった＝シャーボルト ショート（12/4）用の縦カード B0〜B4。出典：Honda公式FAQ・Willbe公式FAQ・除雪機ネットFAQ3（josetsuki_research/公式FAQ_*）。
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




ph = Image.open(img_dir / "Q7_v.png").convert("RGB").resize((W, H), Image.LANCZOS)
k0 = shade(ph, 760, 230, 60); d = ImageDraw.Draw(k0)
center(d, 250, "急に雪が飛ばなくなった", 84, WHITE)
mixed(d, 410, [("原因で", WHITE), ("多い", ORANGE), ("のは？", WHITE)], 96)
k0.convert("RGB").save(img_dir / "B0.png")

k = snow_bg(); d = ImageDraw.Draw(k)
center(d, 260, "多いのは", 72, NAVY)
box(d, 380, 820, NAVY)
center(d, 520, "シャーボルト", 120, WHITE)
center(d, 680, "（ロックボルト）", 60, WHITE)
mixed(d, 960, [("機械を守るために", NAVY), ("折れる", ORANGE)], 72)
center(d, 1080, "石などをかみ込んだときに折れて、本体の損傷を防ぐ", 40, GRAY)
center(d, 1200, "※Honda公式・Willbe公式・除雪機ネットの案内", 40, GRAY)
k.save(img_dir / "B1.png")

k = snow_bg(); d = ImageDraw.Draw(k)
center(d, 300, "確かめる前に", 72, NAVY)
box(d, 420, 1060)
center(d, 560, "エンジンを止める", 80, NAVY)
center(d, 720, "キーを抜く", 80, NAVY)
center(d, 900, "詰まった雪は雪かき棒で", 64, ORANGE)
center(d, 1180, "手や足を入れない", 60, NAVY)
k.save(img_dir / "B2.png")

k = snow_bg(); d = ImageDraw.Draw(k)
center(d, 300, "交換するときは", 72, NAVY)
box(d, 420, 1060)
mixed(d, 560, [("純正", ORANGE), ("のボルトを使う", NAVY)], 76)
center(d, 700, "純正以外は本体の損傷につながる", 48, GRAY)
center(d, 820, "（Honda公式）", 44, GRAY)
center(d, 960, "スペアは付属。使ったら補充", 60, NAVY)
k.save(img_dir / "B3.png")

k = snow_bg(); d = ImageDraw.Draw(k)
center(d, 360, "折れたのは", 64, NAVY)
mixed(d, 490, [("機械が", NAVY), ("守られた", ORANGE), ("しるし", NAVY)], 72)
d.rounded_rectangle([90, 640, W - 90, 1000], radius=28, fill=NAVY)
center(d, 740, "あなたは折れたこと", 56, WHITE)
mixed(d, 860, [("あります", ORANGE), ("か？", WHITE)], 84)
center(d, 1160, "今買える旧ヤマハ機は関連動画から", 50, NAVY)
k.save(img_dir / "B4.png")
print("cards: B0〜B4")
