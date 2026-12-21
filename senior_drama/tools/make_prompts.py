# images.json から、ユーザーが画像サイトに貼るプロンプト集（画像プロンプト_ep01.txt）を作る
import json, re
from pathlib import Path
from ep import EP as root, CONF
d = json.loads((root / "images.json").read_text())
C = d["characters"]
def expand(en):
    for k, v in C.items():
        en = re.sub(rf"\b{k}\b", v, en, count=1)
        en = re.sub(rf"\b{k}\b", v.split(",")[0].split(" a ")[0], en)
    return en
out = [f"{CONF.get('label', CONF['id'])}「{CONF['title_card']}」画像プロンプト（漫画調・16:9）", "",
       "【作り方】",
       "・げんばのカルテのときと同じサイトでOK。縦横比は16:9（横長）を選ぶ",
       "・プロンプトは英語のまま、1枚ずつ丸ごと貼る",
       "・文字・ロゴ・吹き出しが入ったら作り直す",
       "・同じ人物の顔をそろえるため、最初に下の「人物見本」を作り、サイトに参照画像の機能があれば、それを参照にする",
       "・保存名は番号どおり（01.png / 02.jpg など。png・jpg・webpどれでも可）。そろった分から、まとめてこの会話に送る",
       f"・優先A（{sum(1 for i in d['images'] if i.get('pri') == 'A')}枚）から作る。B（{sum(1 for i in d['images'] if i.get('pri') == 'B')}枚）は後から。Bが無くても、前の画像が続けて表示されるだけで動画は完成する",
       "・title（タイトル画面）と02b（02の使い回し）は作らなくてよい", "",
       "──────────────────────────────", "人物見本（参照用。動画には使わない）", "──────────────────────────────"]
for k, v in C.items():
    out += [f"[{k}] Character reference sheet, full body front view and face close-up of {v}. Plain white background. {d['style']}", ""]
for im in d["images"]:
    if not im["en"]:
        continue
    out += ["──────────────────────────────", f"{im['id']}（優先{im['pri']}）{im['jp']}", "──────────────────────────────",
            f"{expand(im['en'])} {d['style']}", ""]
(root / f"画像プロンプト_{CONF['id']}.txt").write_text("\n".join(out))
print(sum(1 for i in d["images"] if i["en"]), "prompts")
