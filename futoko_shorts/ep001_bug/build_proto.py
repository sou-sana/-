# 世界のバグ回（#001）の試作動画を書き出す。主観視点・グリッチ演出・立体音響の確認用。
# 絵はコードで描いた仮のもの。AIで作った絵に差し替えるのが本番（制作書.md 参照）。
# 実行: python3 build_proto.py  → out/ep001_bug_proto.mp4
import math, subprocess, wave, io
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).parent
OUT = HERE / "out"; OUT.mkdir(exist_ok=True)
VV = HERE / "vv"
W, H, FPS, SR = 1080, 1920, 30, 48000
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_R = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
def font(sz, bold=True): return ImageFont.truetype(FONT_B if bold else FONT_R, sz)
rng = np.random.default_rng(7)

# ---------------- 声 ----------------
# ラグ=ナースロボ＿タイプＴ(楽々) / システム=No.7(アナウンス) / 家族=冥鳴ひまり（こもらせる）
VOICES = {
    "rag": dict(style_id=48, speed=1.15, pitch=0.02, intonation=1.15),
    "sys": dict(style_id=30, speed=0.95, pitch=-0.02, intonation=0.7),
    "fam": dict(style_id=14, speed=1.0, pitch=0.0, intonation=1.0),
}
LINES = [
    ("S1", "sys", "体の起動に、失敗しました。"),
    ("R1", "rag", "あ、起きた？　ごめんね。いま、朝のアップデート中なんだ。"),
    ("R2", "rag", "きみの体、朝だけ処理が重くなる仕様なの。"),
    ("F1", "fam", "まだ寝てるの？　仮病じゃないの？"),
    ("R3", "rag", "仮病じゃないよ。バグだよ。ぼくのせい。"),
    ("R4", "rag", "動けないの、つらいよね。知ってる。"),
    ("S2", "sys", "アップデートが、完了しました。"),
    ("R5", "rag", "おつかれ。また明日の朝ね。"),
]
SUB = {  # 字幕（画面に出す文）
    "R1": "あ、起きた？ ごめんね\nいま、朝のアップデート中なんだ",
    "R2": "きみの体、朝だけ\n処理が重くなる「仕様」なの",
    "F1": "まだ寝てるの？\n仮病じゃないの？",
    "R3": "仮病じゃないよ。バグだよ。\nぼくのせい",
    "R4": "動けないの、つらいよね。\n知ってる",
    "R5": "おつかれ。\nまた明日の朝ね",
}

def tts():
    from voicevox_core.blocking import Onnxruntime, OpenJtalk, Synthesizer, VoiceModelFile
    ort = Onnxruntime.load_once(filename=str(next((VV / "onnxruntime").glob("lib/libvoicevox_onnxruntime.so.*"))))
    syn = Synthesizer(ort, OpenJtalk(str(VV / "dict")))
    need = {VOICES[v]["style_id"] for _, v, _ in LINES}
    for vvm in sorted((VV / "models").glob("*.vvm")):
        with VoiceModelFile.open(str(vvm)) as m:
            if any(s.id in need for c in m.metas for s in c.styles):
                syn.load_voice_model(m)
    clips = {}
    for key, v, text in LINES:
        p = VOICES[v]
        q = syn.create_audio_query(text, p["style_id"])
        q.speed_scale, q.pitch_scale, q.intonation_scale = p["speed"], p["pitch"], p["intonation"]
        q.pre_phoneme_length = q.post_phoneme_length = 0.05
        data = syn.synthesis(q, p["style_id"])
        with wave.open(io.BytesIO(data)) as w:
            sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        # 48kHzへ線形補間
        t = np.arange(int(len(x) * SR / sr)) * sr / SR
        clips[key] = np.interp(t, np.arange(len(x)), x)
    return clips

# ---------------- タイムライン ----------------
def build_timeline(clips):
    d = {k: len(v) / SR for k, v in clips.items()}
    T = {}
    T["open0"], T["open1"] = 0.5, 2.4
    T["rise0"], T["rise1"] = 2.6, 3.4
    T["load0"] = 3.4
    T["S1"] = 4.0
    T["err0"] = T["S1"] + d["S1"] + 0.2
    T["tap"] = T["err0"] + 1.0
    T["multi"] = T["tap"] + 0.35
    T["static0"] = T["multi"] + 0.9
    T["rag_in"] = T["static0"] + 0.45
    T["R1"] = T["rag_in"] + 0.5
    T["R2"] = T["R1"] + d["R1"] + 0.35
    T["F1"] = T["R2"] + d["R2"] + 0.6
    T["R3"] = T["F1"] + d["F1"] + 0.45
    T["R4"] = T["R3"] + d["R3"] + 0.3
    T["lapse0"] = T["R4"] + d["R4"] + 0.5
    T["lapse1"] = T["lapse0"] + 3.6
    T["S2"] = T["lapse1"] + 0.15
    T["sit0"] = T["S2"] + d["S2"] + 0.1
    T["sit1"] = T["sit0"] + 1.0
    T["R5"] = T["sit0"] + 0.7
    T["card0"] = T["R5"] + d["R5"] + 0.3
    T["fade0"] = T["card0"] + 3.4
    T["end"] = T["fade0"] + 0.7
    for k in d: T[k + "_end"] = T[k] + d[k]
    return T

# ---------------- 絵（仮） ----------------
def lerp(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def draw_ceiling(noon):
    """寝たまま見上げた天井。noon=0:朝の薄暗さ, 1:昼"""
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    c_top, c_bot = lerp((46, 52, 74), (214, 208, 196), noon), lerp((64, 70, 94), (232, 226, 214), noon)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=lerp(c_top, c_bot, y / H))
    # 天井板の目地（遠近）
    for i in range(-6, 7):
        x0 = W / 2 + i * 210
        d.line([(x0, 300), (W / 2 + i * 300, H)], fill=lerp(c_top, (255, 255, 255), 0.06), width=2)
    # 壁と天井の境目・カーテンレール
    wall = lerp((36, 40, 58), (196, 186, 170), noon)
    d.polygon([(0, 0), (W, 0), (W, 250), (0, 300)], fill=wall)
    d.line([(0, 300), (W, 250)], fill=lerp(wall, (0, 0, 0), 0.4), width=4)
    d.line([(560, 215), (W, 190)], fill=lerp(wall, (0, 0, 0), 0.5), width=10)
    # 左：ドア枠の上端
    d.rectangle([60, 120, 300, 290], outline=lerp(wall, (0, 0, 0), 0.35), width=8)
    # 右：カーテンと、すき間から漏れる光
    cur = lerp((40, 50, 80), (150, 170, 210), noon)
    for i in range(6):
        x = 820 + i * 45
        d.rectangle([x, 195, x + 44, 640], fill=lerp(cur, (0, 0, 0), 0.15 if i % 2 else 0.0))
    leak = Image.new("L", (W, H), 0)
    ld = ImageDraw.Draw(leak)
    ld.polygon([(800, 195), (822, 195), (700, H), (470, H)], fill=int(70 + 150 * noon))
    leak = leak.filter(ImageFilter.GaussianBlur(40))
    light = Image.new("RGB", (W, H), lerp((150, 180, 255), (255, 236, 190), noon))
    img = Image.composite(light, img, leak)
    d = ImageDraw.Draw(img)
    # 天井の丸い照明（消えている）
    cx, cy = 540, 820
    d.ellipse([cx - 170, cy - 110, cx + 170, cy + 110], fill=lerp(c_bot, (255, 255, 255), 0.12))
    d.ellipse([cx - 120, cy - 75, cx + 120, cy + 75], outline=lerp(c_bot, (0, 0, 0), 0.15), width=4)
    # 下：掛け布団のふち
    blanket = lerp((30, 38, 62), (140, 156, 196), noon)
    pts = [(0, H)] + [(x, 1660 + 40 * math.sin(x / 170) + (60 if 380 < x < 700 else 0) * math.sin((x - 380) / 320 * math.pi)) for x in range(0, W + 1, 20)] + [(W, H)]
    d.polygon(pts, fill=blanket)
    for k in range(3):
        d.arc([150 + k * 260, 1720, 450 + k * 260, 2000], 200, 330, fill=lerp(blanket, (0, 0, 0), 0.3), width=5)
    return img

def draw_sitting():
    """起き上がって見た部屋（昼）"""
    img = Image.new("RGB", (W, H), (236, 228, 212))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 180], fill=(244, 238, 226))
    # 窓とカーテン（半分開いた）
    d.rectangle([260, 330, 900, 1150], fill=(176, 214, 246))
    d.rectangle([260, 330, 900, 1150], outline=(200, 190, 175), width=14)
    for y in range(330, 1150):
        d.line([(274, y), (886, y)], fill=lerp((190, 222, 250), (228, 240, 252), (y - 330) / 820))
    d.ellipse([620, 420, 760, 560], fill=(255, 250, 220))
    for i in range(4):
        d.rectangle([160 + i * 40, 300, 199 + i * 40, 1210], fill=(150, 170, 210) if i % 2 else (165, 185, 222))
        d.rectangle([840 + i * 40, 300, 879 + i * 40, 1210], fill=(150, 170, 210) if i % 2 else (165, 185, 222))
    d.line([(120, 296), (1040, 296)], fill=(120, 110, 100), width=10)
    # 床と布団（足元）
    d.rectangle([0, 1250, W, H], fill=(196, 170, 140))
    pts = [(0, H)] + [(x, 1500 + 50 * math.sin(x / 140)) for x in range(0, W + 1, 20)] + [(W, H)]
    d.polygon(pts, fill=(140, 156, 196))
    d.ellipse([360, 1560, 520, 1700], fill=(150, 166, 206)); d.ellipse([560, 1560, 720, 1700], fill=(150, 166, 206))
    return img

# ドット絵のバグ「ラグ」
RAG_MAP = [
    "....A....A....",
    ".....A..A.....",
    "....OOOOOO....",
    "...OCCCCCCO...",
    "..OCCCCCCCCO..",
    "..OCWKCCWKCO..",
    "..OCWWCCWWCO..",
    ".OCCPCCCCPCCO.",
    ".OCCCCMMCCCCO.",
    ".OCCCCCCCCCCO.",
    "..OCCCCCCCCO..",
    "..O.O.OO.O.O..",
]
RAG_COL = {"A": (27, 42, 74), "O": (27, 42, 74), "C": (108, 243, 255), "W": (255, 255, 255),
           "K": (20, 20, 30), "P": (255, 120, 200), "M": (27, 42, 74)}
def rag_sprite(px=20, blink=False, sleepy=False):
    img = Image.new("RGBA", (14 * px, 12 * px), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for y, row in enumerate(RAG_MAP):
        for x, ch in enumerate(row):
            if ch == ".": continue
            col = RAG_COL[ch]
            if (blink or sleepy) and ch in "WK" and y in (5, 6):
                col = RAG_COL["C"] if y == 5 else RAG_COL["O"]
            d.rectangle([x * px, y * px, x * px + px - 1, y * px + px - 1], fill=col + (255,))
    return img
RAG = rag_sprite(); RAG_BLINK = rag_sprite(blink=True)

# ---------------- エフェクト ----------------
def rgb_split(a, dx):
    if dx == 0: return a
    b = a.copy(); b[:, :, 0] = np.roll(a[:, :, 0], dx, 1); b[:, :, 2] = np.roll(a[:, :, 2], -dx, 1); return b
def slice_shift(a, n, amp, r):
    b = a.copy()
    for _ in range(n):
        y = r.integers(0, H - 40); h = r.integers(8, 120); s = int(r.integers(-amp, amp + 1))
        b[y:y + h] = np.roll(a[y:y + h], s, 1)
    return b
def block_noise(a, n, r):
    b = a.copy()
    for _ in range(n):
        x, y = r.integers(0, W - 60), r.integers(0, H - 30)
        w, h = r.integers(40, 300), r.integers(10, 60)
        b[y:y + h, x:x + w] = r.integers(0, 255, (min(h, H - y), min(w, W - x), 3), dtype=np.uint8) // np.array([1, 2, 1], np.uint8)
    return b
def pixelate(a, k):
    im = Image.fromarray(a).resize((W // k, H // k), Image.BILINEAR).resize((W, H), Image.NEAREST); return np.asarray(im)
SCAN = np.ones((H, 1, 1), np.float32); SCAN[::4] = 0.86
def eyelids(a, o, blur=0):
    """o: 0=閉じ 1=全開。上下のまぶたを楕円で表現"""
    if blur > 0.3: a = np.asarray(Image.fromarray(a).filter(ImageFilter.GaussianBlur(blur)))
    if o >= 0.999: return a
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    e = max(o, 0.001)
    b = H * 0.75 * e; aa = W * 0.95
    v = ((xx - W / 2) / aa) ** 2 + ((yy - H / 2) / b) ** 2
    m = np.clip((1.0 - v) / 0.08, 0, 1)[..., None]
    return (a * m).astype(np.uint8)
def smooth(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)

# ---------------- UI（架空のOS） ----------------
def text_c(d, xy, s, f, fill, spacing=10):
    bb = d.multiline_textbbox((0, 0), s, font=f, spacing=spacing, align="center")
    d.multiline_text((xy[0] - (bb[2] - bb[0]) / 2, xy[1] - (bb[3] - bb[1]) / 2), s, font=f, fill=fill, spacing=spacing, align="center")
def hud(img, clock, hp):
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([40, 70, 300, 150], 18, fill=(0, 0, 0, 120))
    d.text((64, 78), clock, font=font(54), fill=(170, 255, 230))
    d.rounded_rectangle([600, 70, 1040, 150], 18, fill=(0, 0, 0, 120))
    d.text((624, 86), "からだ", font=font(40), fill=(255, 255, 255))
    for i in range(5):
        on = i < hp
        col = ((255, 90, 110, 240) if hp <= 1 else (255, 200, 90, 240) if hp <= 3 else (120, 255, 170, 240)) if on else (60, 66, 84, 255)
        d.rectangle([780 + i * 50, 92, 818 + i * 50, 128], fill=col, outline=(150, 160, 190, 255), width=2)
def loading(img, t, pct, label="からだを起動中…"):
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([140, 820, 940, 1120], 30, fill=(10, 14, 30, 200))
    cx, cy, r = 540, 920, 48
    a0 = (t * 360 * 1.3) % 360
    d.arc([cx - r, cy - r, cx + r, cy + r], a0, a0 + 270, fill=(120, 255, 220), width=10)
    text_c(d, (540, 1015), label, font(44), (255, 255, 255))
    d.rounded_rectangle([220, 1060, 860, 1090], 12, fill=(255, 255, 255, 40))
    d.rounded_rectangle([220, 1060, 220 + max(24, int(640 * pct / 100)), 1090], 12, fill=(120, 255, 220, 230))
    d.text((870, 1050), f"{pct}%", font=font(36), fill=(255, 255, 255))
def dialog(img, ox, oy, title, body, buttons, press=-1, title_col=(220, 70, 90)):
    d = ImageDraw.Draw(img, "RGBA")
    x0, y0, x1, y1 = 110 + ox, 760 + oy, 970 + ox, 1180 + oy
    d.rounded_rectangle([x0 + 10, y0 + 14, x1 + 10, y1 + 14], 26, fill=(0, 0, 0, 90))
    d.rounded_rectangle([x0, y0, x1, y1], 26, fill=(245, 246, 250, 250))
    d.rounded_rectangle([x0, y0, x1, y0 + 90], 26, fill=title_col + (255,))
    d.rectangle([x0, y0 + 60, x1, y0 + 90], fill=title_col + (255,))
    text_c(d, ((x0 + x1) / 2, y0 + 44), title, font(46), (255, 255, 255))
    text_c(d, ((x0 + x1) / 2, y0 + 190), body, font(50), (30, 34, 48))
    n = len(buttons)
    for i, b in enumerate(buttons):
        bx0 = x0 + 50 + i * (x1 - x0 - 100) / n + 10; bx1 = bx0 + (x1 - x0 - 100) / n - 20
        col = (90, 100, 130) if press == i else (225, 228, 238)
        d.rounded_rectangle([bx0, y1 - 130, bx1, y1 - 40], 20, fill=col)
        text_c(d, ((bx0 + bx1) / 2, y1 - 85), b, font(42), (255, 255, 255) if press == i else (40, 44, 60))
    return ((x0 + 50 + 10 + (x0 + 50 + (x1 - x0 - 100) / n - 10)) / 2, y1 - 85)
def bubble(img, s, y=1430, dim=False, muffled=False):
    d = ImageDraw.Draw(img, "RGBA")
    f = font(48)
    bb = d.multiline_textbbox((0, 0), s, font=f, spacing=14, align="center")
    w, h = bb[2] - bb[0] + 90, bb[3] - bb[1] + 70
    x0 = (W - w) / 2
    if muffled:
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
        ld.rounded_rectangle([x0, y - h / 2, x0 + w, y + h / 2], 34, fill=(0, 0, 0, 120))
        text_c(ld, (W / 2, y), s, f, (205, 205, 215, 235), spacing=14)
        layer = layer.filter(ImageFilter.GaussianBlur(1.3)); img.alpha_composite(layer)
        text_c(ImageDraw.Draw(img, "RGBA"), (W / 2, y - h / 2 - 34), "◀ ドアの向こう", font(34, False), (200, 200, 210, 220)); return
    d.rounded_rectangle([x0, y - h / 2, x0 + w, y + h / 2], 34, fill=(16, 24, 48, 225), outline=(108, 243, 255, 255), width=5)
    text_c(d, (W / 2, y), s, f, (255, 255, 255), spacing=14)

# ---------------- 1フレーム ----------------
def frame(t, T, BG_M, BG_N, BG_S, r):
    # 背景の明るさ（時間経過）
    if t < T["lapse0"]: noon = 0.0
    elif t < T["lapse1"]: noon = smooth((t - T["lapse0"]) / (T["lapse1"] - T["lapse0"]))
    else: noon = 1.0
    base = BG_M if noon <= 0 else (BG_N if noon >= 1 else Image.blend(BG_M, BG_N, noon))
    # 起き上がりの動き
    img = base.copy()
    if T["rise0"] <= t < T["rise1"]:
        p = (t - T["rise0"]) / (T["rise1"] - T["rise0"])
        dy = int(-90 * math.sin(min(p, 0.6) / 0.6 * math.pi / 2) * (1 if p < 0.6 else 0))
        img = Image.fromarray(np.roll(np.asarray(img), dy, 0))
    if t >= T["sit0"]:
        p = smooth((t - T["sit0"]) / (T["sit1"] - T["sit0"]))
        sh = int(H * 0.5 * p)
        a = np.roll(np.asarray(BG_N), sh, 0)
        img = Image.blend(Image.fromarray(a), BG_S, p)
    img = img.convert("RGBA")

    # 時計とからだゲージ
    if T["open0"] + 0.8 <= t < T["card0"]:
        if t < T["lapse0"]:
            mm = int((t - T["open0"]) / 2.2); clock = f"07:{mm:02d}"; hp = 1
        elif t < T["lapse1"]:
            p = (t - T["lapse0"]) / (T["lapse1"] - T["lapse0"])
            tot = int(7 * 60 + 12 + p * (11 * 60 + 59 - (7 * 60 + 12))); clock = f"{tot // 60:02d}:{tot % 60:02d}"; hp = 1 + int(p * 4)
        else:
            clock = "12:00"; hp = 5
        hud(img, clock, hp)

    # ロード画面
    if T["load0"] <= t < T["err0"]:
        p = (t - T["load0"]) / (T["err0"] - T["load0"])
        pct = 3 if p < 0.55 else 2
        loading(img, t, pct)
    # エラーダイアログ
    if T["err0"] <= t < T["static0"]:
        press = 0 if T["tap"] <= t < T["tap"] + 0.25 else -1
        bc = dialog(img, 0, 0, "エラー", "からだが応答しません", ["再試行", "あとで"], press)
        if T["tap"] - 0.3 <= t < T["tap"] + 0.35:  # 指で押すタップの波紋
            d = ImageDraw.Draw(img, "RGBA"); q = (t - T["tap"] + 0.3) / 0.65; rr = 20 + 90 * q
            d.ellipse([bc[0] - rr, bc[1] - rr, bc[0] + rr, bc[1] + rr], outline=(255, 255, 255, int(255 * (1 - q))), width=8)
        if t >= T["multi"]:
            k = int((t - T["multi"]) / 0.12) + 1
            for i in range(1, min(k, 6) + 1):
                dialog(img, -40 + i * 26, -260 + i * 90, "エラー", "からだが応答しません", ["再試行", "あとで"])
    # ラグ
    if t >= T["rag_in"] and t < T["card0"]:
        bob = int(12 * math.sin(t * 3.0))
        sleepy = T["lapse0"] <= t < T["lapse1"]
        spr = RAG_BLINK if (int(t * 10) % 37 == 0 or sleepy) else RAG
        x, y = 400, 470 + bob
        if T["F1"] <= t < T["R3"]: x = 330  # ドアのほう（左）を見る
        if t >= T["sit0"]: y = 380 + bob; x = 640
        if t >= T["R5_end"] + 0.1: spr = spr.resize((spr.width // 2, spr.height // 2), Image.NEAREST); x += 70
        if t < T["rag_in"] + 0.45 and r.random() < 0.6: x += int(r.integers(-60, 60))
        img.alpha_composite(spr, (x, y))
        if T["lapse0"] <= t < T["lapse1"]:
            d = ImageDraw.Draw(img, "RGBA"); text_c(d, (x + 140, y - 50), "アップデート中…", font(38), (108, 243, 255))
            loading(img, t, int(4 + 95 * (t - T["lapse0"]) / (T["lapse1"] - T["lapse0"])), "朝のアップデート中")
    # 完了ダイアログ
    if T["S2"] - 0.05 <= t < T["sit0"] + 0.2:
        dialog(img, 0, 120, "完了", "アップデート完了 ✓", ["OK"], title_col=(40, 170, 120))
    # 字幕
    for k in ("R1", "R2", "R3", "R4", "R5"):
        if T[k] - 0.05 <= t < T[k + "_end"] + 0.25: bubble(img, SUB[k])
    if T["F1"] - 0.05 <= t < T["F1_end"] + 0.3: bubble(img, SUB["F1"], y=1430, muffled=True)
    if T["S1"] - 0.05 <= t < T["S1_end"] + 0.2:
        d = ImageDraw.Draw(img, "RGBA"); text_c(d, (540, 1250), "SYSTEM：体の起動に、失敗しました", font(40), (255, 150, 160))

    # 最後のカード
    a = np.asarray(img.convert("RGB")).copy()
    if t >= T["card0"]:
        p = smooth((t - T["card0"]) / 0.5)
        a = (a * (1 - 0.65 * p)).astype(np.uint8)
        im2 = Image.fromarray(a).convert("RGBA"); d = ImageDraw.Draw(im2, "RGBA")
        text_c(d, (540, 820), "朝だけ動けないのは、", font(74), (255, 255, 255, int(255 * p)))
        if t >= T["card0"] + 0.6:
            q = smooth((t - T["card0"] - 0.6) / 0.3)
            text_c(d, (540, 960), "仕様です。", font(120), (108, 243, 255, int(255 * q)))
        if t >= T["card0"] + 1.6:
            q = smooth((t - T["card0"] - 1.6) / 0.4)
            text_c(d, (540, 1180), "あなたの体にも、来てる？", font(54, False), (255, 255, 255, int(255 * q)))
        a = np.asarray(im2.convert("RGB")).copy()

    # グリッチ（処理落ち）
    g = 0.0
    if T["rise0"] + 0.35 <= t < T["rise1"] + 0.15: g = 0.8
    if T["tap"] <= t < T["tap"] + 0.3: g = max(g, 0.6)
    if T["multi"] <= t < T["static0"]: g = max(g, 0.3)
    if T["static0"] <= t < T["rag_in"] + 0.3: g = 1.0
    if T["F1"] <= t < T["F1_end"]: g = max(g, 0.15)
    if T["lapse0"] <= t < T["lapse1"] and r.random() < 0.15: g = max(g, 0.5)
    if T["S2"] - 0.2 <= t < T["S2"]: g = max(g, 0.7)
    if g > 0:
        a = rgb_split(a, int(6 + 30 * g * r.random()))
        a = slice_shift(a, int(4 + 18 * g), int(30 + 160 * g), r)
        if g > 0.5: a = block_noise(a, int(10 * g), r)
        if g >= 1.0: a = pixelate(a, int(r.integers(6, 20)))
    if t < T["sit0"]: a = (a * SCAN).astype(np.uint8)  # 朝は走査線でうっすら画面ぽさ
    # 家族の声の間は暗く
    if T["F1"] <= t < T["F1_end"] + 0.2: a = (a * 0.8).astype(np.uint8)
    # まぶた
    if t < T["open0"]: a = np.zeros_like(a)
    elif t < T["open1"]:
        p = (t - T["open0"]) / (T["open1"] - T["open0"])
        o = smooth(p / 0.45) if p < 0.45 else (1 - 0.7 * math.sin((p - 0.45) / 0.25 * math.pi) if p < 0.7 else 0.85 + 0.15 * smooth((p - 0.7) / 0.3))
        a = eyelids(a, o, blur=14 * (1 - p))
    if t >= T["fade0"]:
        p = smooth((t - T["fade0"]) / (T["end"] - T["fade0"])); a = eyelids(a, 1 - p)
    return a

# ---------------- 音 ----------------
def pan(x, p):  # p: -1左 .. +1右
    l = math.cos((p + 1) * math.pi / 4); rr = math.sin((p + 1) * math.pi / 4)
    return np.stack([x * l, x * rr], 1)
def lowpass(x, cutoff):
    a = math.exp(-2 * math.pi * cutoff / SR); y = np.zeros_like(x); s = 0.0
    # 1次IIRを2回（ベクトル化のためscipyが無くても動く簡易実装）
    try:
        from scipy.signal import lfilter
        y = lfilter([1 - a], [1, -a], x); return lfilter([1 - a], [1, -a], y)
    except ImportError:
        for i in range(len(x)): s = (1 - a) * x[i] + a * s; y[i] = s
        return y
def place(buf, x, t, gain=1.0):
    i = int(t * SR); n = min(len(x), len(buf) - i)
    if n > 0: buf[i:i + n] += x[:n] * gain
def tone(f, dur, kind="sine", env=(0.01, 0.2)):
    n = int(dur * SR); tt = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * tt) if kind == "sine" else np.sign(np.sin(2 * np.pi * f * tt)) * 0.5
    a, rel = env; e = np.minimum(1, tt / max(a, 1e-4)) * np.exp(-tt / max(rel, 1e-4))
    return x * e
def bird(r):
    n = int(0.18 * SR); tt = np.arange(n) / SR
    f = 3200 + 1400 * np.sin(2 * np.pi * (8 + r.random() * 6) * tt)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.06) * 0.25
def glitch_sfx(dur, r):
    n = int(dur * SR); x = r.uniform(-1, 1, n)
    x = np.repeat(x[::40], 40)[:n] * 0.5  # ビットクラッシュ風
    x += np.sign(np.sin(2 * np.pi * r.choice([220, 440, 880]) * np.arange(n) / SR)) * 0.2
    return x * np.linspace(1, 0.3, n)

def mix(clips, T):
    n = int((T["end"] + 0.3) * SR); st = np.zeros((n, 2)); r = np.random.default_rng(3)
    tt = np.arange(n) / SR
    # 部屋の空気（ピンクっぽいノイズ）＋右の冷蔵庫のうなり
    room = lowpass(r.normal(0, 1, n), 300) * 0.05
    st += pan(room, 0)
    fridge = (np.sin(2 * np.pi * 100 * tt) * 0.012 + np.sin(2 * np.pi * 50 * tt) * 0.008) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.2 * tt))
    st += pan(fridge, 0.7)
    # 朝の小鳥（左右ランダム、朝だけ）
    t = 0.8
    while t < T["lapse1"]:
        b = bird(r); p = float(r.uniform(-0.9, 0.9))
        for k in range(int(r.integers(1, 4))): place_s = pan(b, p); i = int((t + k * 0.12) * SR); m = min(len(place_s), n - i); st[i:i + m] += place_s[:m] * 0.5
        t += float(r.uniform(1.2, 3.0))
    # 起き上がり失敗・タップ・増殖・砂嵐・完了前のグリッチ音
    for key, dur, g, p in (("rise0", 0.6, 0.35, 0), ("tap", 0.25, 0.3, 0.1), ("multi", 0.8, 0.22, 0.3), ("static0", 0.75, 0.45, 0), ("S2", 0.2, 0.25, 0)):
        tt0 = T[key] + (0.35 if key == "rise0" else 0) - (0.2 if key == "S2" else 0)
        x = glitch_sfx(dur, r); i = int(tt0 * SR); m = min(len(x), n - i); st[i:i + m] += pan(x, p)[:m] * g
    # ロード中のデジタル音
    x = tone(660, 0.08, "square", (0.002, 0.05))
    k = T["load0"]
    while k < T["err0"]: place(st, pan(x, 0), k, 0.08); k += 0.5
    # エラー音（実機の音に似せない3音）
    for j, f in enumerate((392, 311, 262)): place(st, pan(tone(f, 0.18, "square", (0.005, 0.12)), 0), T["err0"] + j * 0.09, 0.12)
    # 早送り中のカチカチ音（加速）
    k = T["lapse0"]; dt = 0.25
    while k < T["lapse1"]: place(st, pan(tone(2400, 0.02, "square", (0.001, 0.01)), 0.2), k, 0.12); k += dt; dt = max(0.05, dt * 0.9)
    # 遠くのチャイム（左奥・こもらせる。学校の実際のメロディは使わない）
    ch = np.concatenate([tone(f, 0.7, "sine", (0.01, 0.5)) for f in (523, 659, 587, 392)])
    place(st, pan(lowpass(ch, 1200), -0.8), T["lapse0"] + 0.8, 0.10)
    # 完了のチャイム（オリジナルの上昇アルペジオ）
    for j, f in enumerate((523, 659, 784, 1047)): place(st, pan(tone(f, 0.6, "sine", (0.005, 0.35)), (j - 1.5) / 3), T["S2"] + j * 0.08, 0.16)
    # 最後のやわらかい和音
    pad = sum(tone(f, 4.0, "sine", (0.8, 3.0)) for f in (262, 330, 392, 494)) * 0.05
    place(st, pan(pad, 0), T["card0"], 1.0)
    # 声
    for key in ("R1", "R2", "R3", "R4", "R5"): place(st, pan(clips[key], 0.15), T[key], 0.9)
    for key in ("S1", "S2"): place(st, pan(clips[key], 0), T[key], 0.7)
    fam = lowpass(clips["F1"], 600) * 1.6
    place(st, pan(fam, -0.85), T["F1"], 0.55)
    # 家族の声の前に、ドアの向こうの足音（左）
    for j in range(3): place(st, pan(lowpass(r.normal(0, 1, int(0.08 * SR)) * np.exp(-np.arange(int(0.08 * SR)) / SR / 0.02), 200), -0.9), T["F1"] - 0.9 + j * 0.28, 0.5)
    st /= max(1.0, np.abs(st).max() / 0.9)
    return st

def main():
    print("voices…"); clips = tts()
    T = build_timeline(clips)
    print("timeline:", {k: round(v, 2) for k, v in T.items() if not k.endswith("_end")})
    st = mix(clips, T)
    wav = OUT / "audio.wav"
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
    BG_M, BG_N, BG_S = draw_ceiling(0), draw_ceiling(1), draw_sitting()
    nf = int(T["end"] * FPS)
    out = OUT / "ep001_bug_proto.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", str(wav), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", str(out)], stdin=subprocess.PIPE)
    r = np.random.default_rng(11)
    hold = None
    for i in range(nf):
        t = i / FPS
        # 処理落ち＝コマ落ち：起き上がり失敗と砂嵐の間はフレームを止めて飛ばす
        stutter = (T["rise0"] + 0.35 <= t < T["rise1"]) or (T["static0"] <= t < T["rag_in"])
        if stutter and hold is not None and i % 4 != 0:
            p.stdin.write(hold.tobytes()); continue
        a = frame(t, T, BG_M, BG_N, BG_S, r)
        hold = a
        p.stdin.write(np.ascontiguousarray(a).tobytes())
        if i % 150 == 0: print(f"frame {i}/{nf}")
    p.stdin.close(); p.wait()
    (OUT / "timeline.txt").write_text("\n".join(f"{k}\t{v:.2f}" for k, v in sorted(T.items(), key=lambda kv: kv[1])), encoding="utf-8")
    print("done:", out)

if __name__ == "__main__":
    main()
