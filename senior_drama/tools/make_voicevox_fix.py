# 役ごとの台詞を、VOICEVOX エディタで直すための一覧にする
# usage: python3 make_voicevox_fix.py 正雄
# 出力：voicevox_fix/<役>/<回>_<役>_台詞（声・話速・抑揚・音高）.txt（VOICEVOXに読み込む。1行1文、読みの直し済み）
#       voicevox_fix/<役>/対応表.csv（番号・台本の文・読み込む文）
# 直したWAVを voicevox_fix/<役>/wav/ に置くと、build_audio.py が番号順に対応させて使う
import csv, json, sys
from pathlib import Path
from parse_script import parse
from build_audio import reading
from tts import plain
role = sys.argv[1]
from ep import EP as root, CONF
EP_ID = CONF['id']
d = root / "voicevox_fix" / role
d.mkdir(parents=True, exist_ok=True)
seen = []
for it in parse():
    if it["type"] == "line" and it["voice"] == role:
        for s in it["sentences"]:
            if s not in seen:
                seen.append(s)
with open(d / "対応表.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["番号", "台本の文", "VOICEVOXに読み込む文"])
    for i, s in enumerate(seen, 1):
        w.writerow([f"{i:03d}", s, plain(reading(s))])
v = json.loads((root / "voices.json").read_text())[role]
# ファイル名に役と設定を入れる（読み込むときに、どの設定で作る台詞かが見える。役ごとの取り違え防止）
TXT = f"{EP_ID}_{role}_台詞（{v['name']}・話速{v['speed']}・抑揚{v['intonation']}・音高{v['pitch']}）.txt"
for old in list(d.glob("*台詞*.txt")):
    old.unlink()
(d / TXT).write_text("\n".join(plain(reading(s)) for s in seen) + "\n")   # ｜（短い間）は「、」にして渡す
(d / "設定.txt").write_text(
    f"キャラクター：{v['name']}（style_id {v['style_id']}）\n話速 {v['speed']}／音高 {v['pitch']}／抑揚 {v['intonation']}／音量 1.0／開始無音 0.1／終了無音 0.1\n"
    f"\n{TXT} は「読ませるための文」です。正しく読ませるため、表記を変えてあります（例：一千万はな→一千万わな、金→カネ）。\n"
    "動画の字幕と台本は、正しい表記（一千万はな・金）のまま出ます。台詞の表記は直さなくて大丈夫です。\n"
    "元の正しい文は 対応表.csv の「台本の文」の列にあります。\n"
    f"\n【役ごとに分ける】設定（話速・抑揚など）が混ざらないように、役ごとに別のプロジェクトにする。\n"
    f"・VOICEVOXで「新規プロジェクト」→ {TXT} を読み込む →「{EP_ID}_{role}.vvproj」の名前で保存\n"
    f"・上の数値でプリセット「{role}」を作り、全部の行に当てる（作業のたびにこのプロジェクトを開く）\n"
    f"・書き出し先のフォルダも役ごとに分け（例：書き出し_{role}）、送るときも役ごとに分ける\n"
    f"・番号は役ごとに001から始まる。ファイル名の本文で、どの役の何番かをこちらで確かめ、違う役のものは取り込まない\n"
    "\n【書き出し】1つの書き出しに1文だけ。台詞の行を消したり足したりしない（番号がずれる）。\n"
    "ファイル名の先頭は台詞の行番号（001など）。VOICEVOXの「ファイル→音声書き出し」なら行ごとに番号つきで出るので、直した文のファイルだけを wav/ に置けばよい。\n")
print(role, len(seen), "文 ->", d)
