# 和子（語り手）の声の聞き比べ用サンプル。第1幕の冒頭を同じ設定で読ませる
import subprocess, tempfile
from pathlib import Path
from tts import say
TEXT = ["私の名前は和子。六十三歳です。",
        "二十三歳でお見合い結婚をして、ちょうど四十年になります。",
        "結婚してから、私には一日も欠かさず続けてきたことがあります。家計簿です。",
        "嫁ぐ前の晩、母が言いました。",
        "お金の流れはね、その家の歴史なのよ。書いておけば、いつか必ずあなたを守ってくれるから。",
        "そのときは意味がよくわかりませんでした。それでも、言われたとおりに書き続けて、気がつけば四十冊になっていました。"]
CANDS = {"A_九州そら": 16, "B_東北イタコ": 109, "C_冥鳴ひまり": 14, "D_波音リツ": 9, "E_後鬼": 27}
SET = dict(speed=0.92, pitch=-0.05, intonation=0.9)
out = Path("voice_samples")
for name, sid in CANDS.items():
    with tempfile.TemporaryDirectory() as d:
        parts = []
        for i, t in enumerate(TEXT):
            p = f"{d}/{i}.wav"; say(t, dict(SET, style_id=sid), p); parts.append(p)
        lst = f"{d}/l.txt"
        sil = f"{d}/sil.wav"
        subprocess.run(["ffmpeg","-y","-loglevel","error","-f","lavfi","-i","anullsrc=r=24000:cl=mono","-t","1.0",sil],check=True)
        Path(lst).write_text("".join(f"file '{p}'\nfile '{sil}'\n" for p in parts))
        subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",lst,"-ar","44100","-b:a","128k",str(out/f"和子_{name}.mp3")],check=True)
    print("ok", name)
