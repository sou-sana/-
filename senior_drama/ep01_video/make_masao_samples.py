# 正雄の声の聞き比べ（片言に聞こえる問題の確認用）。同じ台詞を声・抑揚を変えて読ませる
import subprocess, tempfile, json
from pathlib import Path
from tts import say
from build_audio import reading
LINES = ["退職金の一千万はな、俺が四十三年、頭下げて稼いだ金だ。", "お前には一円もやらん。",
         "金のことは男が考える。お前は黙って家のことをやってればいい。",
         "修二。例の金な、来週振り込む。五百万だ。",
         "……俺の給料の通帳だ。四十年、一度も見せたことがなかったな。"]
CANDS = {
 "1_宗麟_今の設定":   dict(style_id=53, speed=0.95, pitch=-0.02, intonation=1.05),
 "2_宗麟_抑揚ひかえめ": dict(style_id=53, speed=0.97, pitch=-0.02, intonation=0.80),
 "3_青山龍星":        dict(style_id=13, speed=0.97, pitch=-0.03, intonation=0.95),
 "4_青山龍星_しっとり": dict(style_id=84, speed=0.97, pitch=-0.03, intonation=0.95),
 "5_玄野武宏":        dict(style_id=11, speed=0.97, pitch=-0.05, intonation=0.90),
 "6_雀松朱司":        dict(style_id=52, speed=0.97, pitch=-0.02, intonation=0.95),
}
out = Path("voice_samples/masao")
for name, v in CANDS.items():
    with tempfile.TemporaryDirectory() as d:
        parts = []
        for i, t in enumerate(LINES):
            p = f"{d}/{i}.wav"; say(reading(t), v, p); parts.append(p)
        sil = f"{d}/sil.wav"
        subprocess.run(["ffmpeg","-y","-loglevel","error","-f","lavfi","-i","anullsrc=r=24000:cl=mono","-t","0.9",sil],check=True)
        Path(f"{d}/l.txt").write_text("".join(f"file '{p}'\nfile '{sil}'\n" for p in parts))
        subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",f"{d}/l.txt","-ar","44100","-b:a","128k",str(out/f"正雄_{name}.mp3")],check=True)
    print("ok", name)
