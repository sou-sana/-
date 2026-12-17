# サムネ（1280x720）：左右分割の前後型。文字・画像・名前札は episode.json の "thumbnail" で決める
from PIL import Image, ImageDraw, ImageFont
from ep import EP as root, CONF
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
W, H = 1280, 720
T = CONF["thumbnail"]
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
canvas.paste(cover(src(T["left_image"]), W // 2, H), (0, 0))
canvas.paste(cover(src(T["right_image"]), W // 2, H), (W // 2, 0))
d = ImageDraw.Draw(canvas)
d.rectangle([W // 2 - 4, 0, W // 2 + 4, H], fill="white")
def text(xy, s, size, fill, anchor="mm"):
    d.text(xy, s, font=f(size), fill=fill, anchor=anchor, stroke_width=max(6, size // 9), stroke_fill="black")
for cx, lines in ((W // 4, T["left_lines"]), (W * 3 // 4, T["right_lines"])):
    y = 20
    for s, size, col in lines:
        y += size // 2 + 10; text((cx, y), s, size, col); y += size // 2
for s, xf, y in T["labels"]:
    x = int(W * xf)
    box = d.textbbox((x, y), s, font=f(34), anchor="mm")
    d.rounded_rectangle([box[0] - 14, box[1] - 8, box[2] + 14, box[3] + 8], radius=10, fill=(255, 255, 255))
    d.text((x, y), s, font=f(34), fill="black", anchor="mm")
d.rectangle([0, H - 170, W, H], fill=(0, 0, 0))
parts = T["bottom"]
widths = [d.textlength(t, font=f(sz)) for t, sz, _ in parts]
x = (W - sum(widths) - 20 * (len(parts) - 1)) / 2
for (t, sz, col), w in zip(parts, widths):
    d.text((x, H - 85), t, font=f(sz), fill=col, anchor="lm", stroke_width=max(6, sz // 9), stroke_fill="black")
    x += w + 20
out = root / "outputs" / f"thumbnail_{CONF['id']}.jpg"; out.parent.mkdir(exist_ok=True)
canvas.save(out, quality=92); print(out)
