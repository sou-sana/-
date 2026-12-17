# 役の声の聞き比べ。台本からその役の最初の5文を取り、今の設定＋候補の声で読ませる
# 出力：voice_samples/<役>/<役>_<番号>_<声>.mp3（0番が今の設定）
# usage（回のフォルダで）：python3 ../tools/voice_compare.py 正雄 male   （female／male）
import json, subprocess, sys, tempfile
from pathlib import Path
from ep import EP, TOOLS, voices
from parse_script import parse
from build_audio import reading
from tts import say
role, group = sys.argv[1], sys.argv[2]
lines = []
for it in parse():
    if it["type"] == "line" and it["voice"] == role:
        lines += [s for s in it["sentences"] if s not in lines]
lines = lines[:5]
cands = {}
cur = voices().get(role)
if cur:
    cands[f"0_今の設定_{cur.get('name','')}"] = cur
cand = [(n, v) for n, v in json.loads((TOOLS / "voice_candidates.json").read_text())[group].items() if not (cur and v["style_id"] == cur["style_id"])]
for i, (name, v) in enumerate(cand, 1):
    cands[f"{i}_{name}"] = v
out = EP / "voice_samples" / role; out.mkdir(parents=True, exist_ok=True)
for name, v in cands.items():
    with tempfile.TemporaryDirectory() as d:
        parts = []
        for i, t in enumerate(lines):
            p = f"{d}/{i}.wav"; say(reading(t), v, p); parts.append(p)
        sil = f"{d}/sil.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", "0.9", sil], check=True)
        Path(f"{d}/l.txt").write_text("".join(f"file '{p}'\nfile '{sil}'\n" for p in parts))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{d}/l.txt", "-ar", "44100", "-b:a", "128k", str(out / f"{role}_{name}.mp3")], check=True)
    print("ok", name)
print("->", out)
