# 役ごとの台詞を、VOICEVOX エディタで直すための一覧にする
# usage: python3 make_voicevox_fix.py 正雄
# 出力：voicevox_fix/<役>/台詞.txt（VOICEVOXに読み込む。1行1文、読みの直し済み）
#       voicevox_fix/<役>/対応表.csv（番号・台本の文・読み込む文）
# 直したWAVを voicevox_fix/<役>/wav/ に置くと、build_audio.py が番号順に対応させて使う
import csv, json, sys
from pathlib import Path
from parse_script import parse
from build_audio import reading
role = sys.argv[1]
from ep import EP as root
d = root / "voicevox_fix" / role
d.mkdir(parents=True, exist_ok=True)
seen = []
for it in parse():
    if it["type"] == "line" and it["voice"] == role:
        for s in it["sentences"]:
            if s not in seen:
                seen.append(s)
(d / "台詞.txt").write_text("\n".join(reading(s) for s in seen) + "\n")
with open(d / "対応表.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["番号", "台本の文", "VOICEVOXに読み込む文"])
    for i, s in enumerate(seen, 1):
        w.writerow([f"{i:03d}", s, reading(s)])
v = json.loads((root / "voices.json").read_text())[role]
(d / "設定.txt").write_text(
    f"キャラクター：{v['name']}（style_id {v['style_id']}）\n話速 {v['speed']}／音高 {v['pitch']}／抑揚 {v['intonation']}／音量 1.0／開始無音 0.1／終了無音 0.1\n"
    "\n台詞.txt は「読ませるための文」です。正しく読ませるため、表記を変えてあります（例：一千万はな→一千万わな、金→カネ）。\n"
    "動画の字幕と台本は、正しい表記（一千万はな・金）のまま出ます。台詞.txt の表記は直さなくて大丈夫です。\n"
    "元の正しい文は 対応表.csv の「台本の文」の列にあります。\n"
    "\n【書き出し】1つの書き出しに1文だけ。台詞.txt の行を消したり足したりしない（番号がずれる）。\n"
    "ファイル名の先頭は台詞.txt の行番号（001など）。VOICEVOXの「全部書き出し」なら行ごとに番号つきで出るので、直した文のファイルだけを wav/ に置けばよい。\n")
print(role, len(seen), "文 ->", d)
