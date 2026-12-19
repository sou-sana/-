# ユーザーがVOICEVOXエディタで直して送ってきたWAVを取り込み、音声を作り直し、確認し、前後つきの試聴用を作る
# usage（回のフォルダで）：python3 ../tools/import_fix.py 正雄 <WAV> [<WAV> ...]
#   ファイル名の先頭（アップロードで付く「xxxxxxxx-」は無視）の番号＝対応表の番号。
#   VOICEVOXの書き出し名に入る本文の頭が、その役のその番号の文と合わなければ取り込まない（和子と語りの番号は別なので、混ざり防止）
#   アップロードで本文が「_」に化けたときは、送られた名前にしてから渡す
#   出力：voicevox_fix/<役>/wav/NNN_<文の頭>.wav、voice_samples/<役>/差し替え確認_<番号…>.mp3
import csv, filecmp, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from ep import EP, TOOLS, BUILD

role, files = sys.argv[1], [Path(p) for p in sys.argv[2:]]
d = EP / "voicevox_fix" / role
rows = list(csv.DictReader((d / "対応表.csv").open(encoding="utf-8")))
wav = d / "wav"; wav.mkdir(parents=True, exist_ok=True)
norm = lambda t: re.sub(r"[\W_]", "", t)
# 読み込む文は、あとで読みの直しを足すと変わる。台本の文か読み込む文のどちらかと合えば同じ文とみなす
same = lambda r, head: norm(r["VOICEVOXに読み込む文"]).startswith(head) or norm(r["台本の文"]).startswith(head)
others = {o.name: list(csv.DictReader((o / "対応表.csv").open(encoding="utf-8")))
          for o in (EP / "voicevox_fix").iterdir() if o.is_dir() and o.name != role and (o / "対応表.csv").exists()}

def text_in_name(name):
    """VOICEVOXの書き出し名「NNN_キャラ_スタイル__本文の頭_.wav」から本文の頭を取り出す（なければ空）"""
    m = re.match(r"^(?:[0-9a-f]{8}-)?\d+_[^_（(]+(?:（[^）]*）|_[^_]*_)_?(.*)$", Path(name).stem)
    return norm(m.group(1)) if m else ""

done = []
for f in files:
    m = re.match(r"^(?:[0-9a-f]{8}-)?0*(\d+)", f.name)
    if not m or not 1 <= int(m.group(1)) <= len(rows):
        print("✗ 番号が読めない・対応表にない：", f.name); continue
    n = int(m.group(1)); sent = rows[n - 1]["台本の文"]
    head = text_in_name(f.name)
    if not head:
        print(f"✗ {f.name}：ファイル名に本文がないので、{role}の{n:03d}番かどうか確かめられない（取り込まない）"); continue
    if not same(rows[n - 1], head):
        who = [f"{o}の{k:03d}番" for o, rs in others.items() for k, r in enumerate(rs, 1) if k == n and same(r, head)]
        print(f"✗ {f.name}：{role}の{n:03d}番「{sent}」と本文が違う" + (f"。{who[0]}のファイルです（混ざっています）" if who else "") + "（取り込まない）"); continue
    short = re.sub(r"[^\w]", "", sent)[:10]
    old = sorted(wav.glob(f"{n:03d}_*.wav"))
    if old and filecmp.cmp(old[0], f, shallow=False):
        print(f"＝ {n:03d} 前回と同じ中身（変更なし）：{sent}"); continue
    for o in old:
        o.unlink()
    dst = wav / f"{n:03d}_{short}.wav"
    shutil.copyfile(f, dst)
    print(f"{'更新' if old else '新規'} {n:03d}：{sent}")
    done.append((n, sent))

run = lambda *a: subprocess.run([sys.executable, str(TOOLS / a[0]), *a[1:]], cwd=EP, check=True,
                                 stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True).stdout
print(run("build_audio.py").strip().splitlines()[-1])
run("sync_description.py")
r = subprocess.run([sys.executable, str(TOOLS / "check_episode.py"), "audio"], cwd=EP, capture_output=True, text=True).stdout
print("\n".join(l for l in r.splitlines() if l[:1] in "✗△" or "差し替え" in l or l.startswith("結果")))

if done:
    tl = json.loads((BUILD / "timeline.json").read_text())["sentences"]
    out = EP / "voice_samples" / role; out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        parts = []
        for n, sent in done:
            for i, x in enumerate(tl):
                if x["speaker"] == role and x["text"] == sent:
                    a = tl[max(0, i - 2)]["start"] - 0.3; b = tl[min(len(tl) - 1, i + 1)]["end"] + 0.3
                    p = f"{t}/{len(parts)}.wav"
                    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{a:.2f}", "-to", f"{b:.2f}", "-i", str(BUILD / "voice.wav"), "-af", "apad=pad_dur=1.5", p], check=True)
                    parts.append(p)
                    print(f"  {n:03d} は {int(x['start']//60)}:{int(x['start']%60):02d}（{x['end']-x['start']:.2f}秒）")
                    break
        Path(f"{t}/l.txt").write_text("".join(f"file '{p}'\n" for p in parts))
        mp3 = out / f"差し替え確認_{'_'.join(f'{n:03d}' for n, _ in done)}.mp3"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{t}/l.txt", "-ar", "44100", "-b:a", "128k", str(mp3)], check=True)
    print("試聴用：", mp3)
