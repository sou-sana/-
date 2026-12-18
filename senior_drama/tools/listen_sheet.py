# 聞き直し用：役ごとに文だけをつないだmp3と、番号つきの一覧（mp3の中の時刻・動画の時刻・文）を作る
# usage（回のフォルダで）：python3 ../tools/listen_sheet.py 語り 和子 修二,真由美,美穂,典子,職員,三浦弁護士,ハツ
#   引数1つ＝mp3 1本。カンマでつなぐと、その役たちを1本にまとめる（役ごとに並べる）
#   出力：listen/<名前>.mp3 と listen/聞き直しシート.txt（ユーザーは「修二の3番」のように番号で伝える）
import json, subprocess, sys, tempfile
from pathlib import Path
from ep import EP, BUILD

GAP = 0.7
tl = json.loads((BUILD / "timeline.json").read_text())["sentences"]
out = EP / "listen"; out.mkdir(exist_ok=True)
fmt = lambda t: f"{int(t // 60)}:{int(t % 60):02d}"
sheet = ["聞き直しシート（読み間違い・イントネーション・速さ・声の合わなさを、役と番号で伝える）",
         "列：番号　mp3の中の時刻　動画の時刻　文", ""]
for arg in sys.argv[1:]:
    roles = arg.split(",")
    name = roles[0] if len(roles) == 1 else "脇役まとめ"
    with tempfile.TemporaryDirectory() as t:
        parts, pos = [], 0.0
        sheet.append(f"■ {name}.mp3")
        for r in roles:
            xs = [x for x in tl if x["speaker"] == r]
            if not xs:
                continue
            if len(roles) > 1:
                sheet.append(f"　【{r}】")
            for k, x in enumerate(xs, 1):
                p = f"{t}/{len(parts):04d}.wav"
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{x['start']:.3f}", "-to", f"{x['end']:.3f}", "-i", str(BUILD / "voice.wav"),
                                "-af", f"apad=pad_dur={GAP}", p], check=True)
                parts.append(p)
                sheet.append(f"{r}{k}\t{fmt(pos)}\t{fmt(x['start'])}\t{x['text']}")
                pos += x["end"] - x["start"] + GAP
        Path(f"{t}/l.txt").write_text("".join(f"file '{p}'\n" for p in parts))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{t}/l.txt", "-ac", "1", "-ar", "44100", "-b:a", "96k", str(out / f"{name}.mp3")], check=True)
        sheet.append("")
        print(f"{name}.mp3  {pos / 60:.1f}分  {len(parts)}文")
(out / "聞き直しシート.txt").write_text("\n".join(sheet))
print("->", out)
