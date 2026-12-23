# build/voice.wav と build/timeline.json（build_audio.py の出力）と images.json から動画を書き出す
# usage: python3 build_video.py --draft   （1280x720・動きなし。仮画像のままの確認用）
#        python3 build_video.py           （1920x1080・ゆっくりズーム。本番）
import hashlib, json, re, subprocess, sys, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from ep import EP as root, BUILD as build, CONF, TOOLS
DRAFT = "--draft" in sys.argv
W, H = (1280, 720) if DRAFT else (1920, 1080)
FPS = 30
FADE = 0.4
ZOOM = 0.05
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
TITLE = CONF["title_card"]
from ep import voices
_PALETTE = ["&H0060A0FF&", "&H00F0C060&", "&H00B070F0&", "&H0080E0A0&", "&H00A0E0FF&", "&H00E0C0A0&"]
_V = voices()
SPEAKER_COLOR = {k: v.get("color", _PALETTE[i % len(_PALETTE)]) for i, (k, v) in enumerate(_V.items())}   # 名前の色は voices.json の color
DISPLAY_NAME = {k: v["display"] for k, v in _V.items() if "display" in v}

def run(cmd):
    subprocess.run(cmd, check=True)

def font(size):
    return ImageFont.truetype(FONT, size, index=0)

tl = json.loads((build / "timeline.json").read_text())
spec = json.loads((root / "images.json").read_text())
sents, total = tl["sentences"], tl["total"]

# 1) 画像の切り替え時刻
def start_of(im):
    s = im["start"]
    if "cue_text" in s:
        t = next(c["start"] for c in tl["cues"] if c["text"].startswith(s["cue_text"]))
    elif "cue" in s:
        t = tl["cues"][s["cue"] - 1]["start"]
    else:
        t = next(x["start"] for x in sents if s["at"] in x["text"])
    return max(0.0, t - 0.8)
shots = sorted(((start_of(im), im) for im in spec["images"]), key=lambda x: x[0])
shots[0] = (0.0, shots[0][1])
for k in range(len(shots) - 1):
    assert shots[k + 1][0] - shots[k][0] >= 2.0, f"画像 {shots[k][1]['id']} の表示が短すぎる"

# 2) 画像ファイル（images/<id>.png|jpg|webp があれば使う。なければ仮画像）
def placeholder(im):
    p = build / f"ph_{im['id']}.png"
    img = Image.new("RGB", (1920, 1080), (236, 230, 218))
    d = ImageDraw.Draw(img)
    d.text((960, 380), f"仮画像 {im['id']}（優先{im['pri']}）", font=font(72), fill=(120, 90, 60), anchor="mm")
    for k, line in enumerate(textwrap.wrap(im["jp"], 26)):
        d.text((960, 520 + k * 80), line, font=font(52), fill=(70, 60, 50), anchor="mm")
    img.save(p); return p

def title_card():
    p = build / "title.png"
    img = Image.new("RGB", (1920, 1080), (28, 30, 38))
    d = ImageDraw.Draw(img)
    d.text((960, 520), TITLE, font=font(120), fill=(250, 230, 160), anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0))
    img.save(p); return p

def image_file(im):
    iid = im.get("use", im["id"])
    if iid == "title":
        return title_card()
    for ext in ("mp4", "MP4", "png", "jpg", "jpeg", "webp", "PNG", "JPG", "JPEG", "WEBP"):   # 動く画像（mp4）があれば優先
        p = root / "images" / f"{iid}.{ext}"
        if p.exists():
            return p
    src = next(x for x in spec["images"] if x["id"] == iid)
    return placeholder(src)

# 3) 一枚ずつクリップにする（同じ条件なら作り直さない）
(build / "clips").mkdir(exist_ok=True)
clips = []
for k, (a, im) in enumerate(shots):
    b = shots[k + 1][0] if k + 1 < len(shots) else total
    dur = b - a
    f = image_file(im)
    key = hashlib.md5(f"{f}{f.stat().st_mtime}{dur:.3f}{W}{DRAFT}".encode()).hexdigest()[:12]
    out = build / "clips" / f"{k:02d}_{key}.mp4"
    if not out.exists():
        frames = int(round(dur * FPS))
        if f.suffix.lower() == ".mp4":
            # 動く画像：音は捨てる。短ければ1.5倍までゆっくり再生し、まだ足りなければ最後のコマで止める
            src = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                       capture_output=True, text=True).stdout)
            slow = min(max(dur / src, 1.0), 1.5)
            vf = (f"setpts={slow:.4f}*PTS,fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,"
                  f"tpad=stop_mode=clone:stop_duration={max(0.0, dur - src * slow) + 1:.3f},trim=duration={dur:.3f},setpts=PTS-STARTPTS")
            vf += f",fade=in:st=0:d={FADE},fade=out:st={dur-FADE:.3f}:d={FADE},format=yuv420p"
            run(["ffmpeg", "-y", "-v", "error", "-i", str(f), "-an", "-vf", vf, "-r", str(FPS), "-c:v", "libx264",
                 "-preset", "veryfast" if DRAFT else "medium", "-crf", "23" if DRAFT else "19", "-pix_fmt", "yuv420p", str(out)])
            clips.append(out); print(f"shot {im['id']:>5} {a/60:5.1f}m {dur:6.1f}s {f.name}（動く画像 {src:.1f}秒→{slow:.2f}倍）"); continue
        if DRAFT:
            vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1"
        else:
            vf = (f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},"
                  f"zoompan=z='1+{ZOOM}*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS},setsar=1")
        vf += f",fade=in:st=0:d={FADE},fade=out:st={dur-FADE:.3f}:d={FADE},format=yuv420p"
        run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", str(FPS), "-i", str(f), "-t", f"{dur:.3f}",
             "-vf", vf, "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast" if DRAFT else "medium",
             "-tune", "stillimage", "-crf", "23" if DRAFT else "19", "-pix_fmt", "yuv420p", str(out)])
    clips.append(out)
    print(f"shot {im['id']:>5} {a/60:5.1f}m {dur:6.1f}s {f.name}")
(build / "clips.txt").write_text("".join(f"file '{c.resolve()}'\n" for c in clips))

# 4) 字幕（ASS）。会話は「名前　「台詞」」、語りはそのまま
def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def wrap(text, n=26):
    """長さをそろえて改行。句読点の直後を優先し、行頭に」、。が来ないようにする"""
    import math
    if len(text) <= n + 2:
        return text
    k = math.ceil(len(text) / n)
    cuts, prev = [], 0
    for j in range(1, k):
        target = round(len(text) * j / k)
        cands = [i for i in range(prev + 4, len(text) - 3) if text[i - 1] in "、。」？！…" and text[i] not in "」、。…？！"]
        good = [i for i in cands if abs(i - target) <= 7]
        i = min(good, key=lambda i: abs(i - target)) if good else target
        while i < len(text) and text[i] in "」、。…？！":
            i += 1
        cuts.append(i); prev = i
    parts = [text[x:y] for x, y in zip([0] + cuts, cuts + [len(text)]) if text[x:y]]
    return "\\N".join(parts)

items_note = {}
from parse_script import parse
for it in parse():
    if it["type"] == "line":
        for s in it["sentences"]:
            items_note.setdefault((it["speaker"], s), it)
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "WrapStyle: 2", "",
       "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: Main,Noto Sans CJK JP,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,5,2,2,80,80,60,1",
       "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for i, x in enumerate(sents):
    a = x["start"] - 0.1
    b = x["end"] + 0.35
    if i + 1 < len(sents):
        b = min(b, sents[i + 1]["start"] - 0.12)
    it = items_note.get((x["speaker"], x["text"]), {})
    text = x["text"]
    if x["speaker"] != "語り" and it.get("voice") != "語り":
        name = DISPLAY_NAME.get(x["speaker"], x["speaker"])
        body = text if text.startswith("「") else f"「{text}」"
        line = f"{{\\c{SPEAKER_COLOR.get(x['speaker'], '&H00FFFFFF&')}}}{name}{{\\c&H00FFFFFF&}}　" + wrap(body)
    else:
        line = wrap(text)
    ass.append(f"Dialogue: 0,{ts(a)},{ts(b)},Main,,0,0,0,,{line}")
(build / "subs.ass").write_text("\n".join(ass) + "\n")

# 5) BGM と合成
bgm = build / "bgm.wav"
if not bgm.exists():
    run([sys.executable, str(TOOLS / "make_piano_bgm.py"), f"{total:.3f}", str(bgm)])
out = root / "outputs" / (f"{CONF['id']}_draft.mp4" if DRAFT else f"{CONF['output_name']}.mp4")
out.parent.mkdir(exist_ok=True)
fc = (f"[0:v]ass={build/'subs.ass'}:fontsdir=/usr/share/fonts/opentype/noto,format=yuv420p[v];"
      "[1:a]loudnorm=I=-16:TP=-2:LRA=11,aresample=48000,aformat=channel_layouts=stereo[va];"
      "[2:a]loudnorm=I=-16:TP=-2,aresample=48000,volume=-20dB[ba];"
      "[va][ba]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.84[a]")
run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(build / "clips.txt"),
     "-i", str(build / "voice.wav"), "-i", str(bgm), "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
     "-c:v", "libx264", "-preset", "veryfast" if DRAFT else "medium", "-crf", "23" if DRAFT else "19",
     "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.3f}", "-movflags", "+faststart", str(out)])
(build / "shots.json").write_text(json.dumps([{"id": im["id"], "start": round(a, 2)} for a, im in shots], ensure_ascii=False, indent=1))
print("->", out, f"{total/60:.1f} min")
