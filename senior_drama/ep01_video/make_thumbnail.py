# サムネ（1280x720）：左「定年の夜」＝画像01、右「2週間後…」＝画像02。文字は太い黄色と赤＋黒縁
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
root = Path(__file__).parent
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
W, H = 1280, 720
def f(s): return ImageFont.truetype(FONT, s, index=0)
def src(iid):
    for ext in ("png", "jpg", "jpeg", "webp"):
        p = root / "images" / f"{iid}.{ext}"
        if p.exists(): return Image.open(p).convert("RGB")
    return Image.open(root / "build" / f"ph_{iid}.png").convert("RGB")
def cover(img, w, h):
    r = max(w / img.width, h / img.height)
    img = img.resize((int(img.width * r) + 1, int(img.height * r) + 1))
    x, y = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))
canvas = Image.new("RGB", (W, H))
canvas.paste(cover(src("01"), W // 2, H), (0, 0))
canvas.paste(cover(src("02"), W // 2, H), (W // 2, 0))
d = ImageDraw.Draw(canvas)
d.rectangle([W // 2 - 4, 0, W // 2 + 4, H], fill="white")
def text(xy, s, size, fill, anchor="mm"):
    d.text(xy, s, font=f(size), fill=fill, anchor=anchor, stroke_width=max(6, size // 9), stroke_fill="black")
def label(xy, s):
    x, y = xy
    box = d.textbbox((x, y), s, font=f(34), anchor="mm")
    d.rounded_rectangle([box[0] - 14, box[1] - 8, box[2] + 14, box[3] + 8], radius=10, fill=(255, 255, 255))
    d.text((x, y), s, font=f(34), fill="black", anchor="mm")
text((W // 4, 70), "タダ飯", 84, (255, 230, 0))
text((W // 4, 165), "食らいが", 92, (255, 230, 0))
text((W * 3 // 4, 70), "義母の", 64, "white")
text((W * 3 // 4, 155), "七回忌で…", 84, "white")
label((W // 4, 420), "正雄(65)")
label((W * 3 // 4 + 150, 420), "和子(63)")
d.rectangle([0, H - 170, W, H], fill=(0, 0, 0))
parts = [("弟の借金", 72, "white"), ("412万円", 104, (255, 40, 40)), ("返したのは…", 64, "white")]
widths = [d.textlength(t, font=f(sz)) for t, sz, _ in parts]
x = (W - sum(widths) - 40) / 2
for (t, sz, col), w in zip(parts, widths):
    d.text((x, H - 85), t, font=f(sz), fill=col, anchor="lm", stroke_width=max(6, sz // 9), stroke_fill="black")
    x += w + 20
out = root / "outputs" / "thumbnail_ep01.jpg"; out.parent.mkdir(exist_ok=True)
canvas.save(out, quality=92); print(out)
