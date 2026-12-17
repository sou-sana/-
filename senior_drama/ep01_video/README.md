# 第1話 動画づくり（退職金と40年の家計簿）

台本：`../scripts/ep01_taishokukin_kakeibo.md`（決定稿）。台本を直したら、下の手順をやり直すだけで動画に反映される。

## 手順
```sh
apt-get install -y fonts-noto-cjk                 # 字幕・タイトルのフォント
sh ../../genba_karute_shorts/setup_voicevox.sh    # VOICEVOX CORE。声のモデルは下の「声」の vvm を追加で取得
pip install pillow numpy scipy --break-system-packages
python3 build_audio.py          # 台本 → 一文ずつ音声合成 → build/voice.wav・build/timeline.json（約7分）
python3 build_video.py --draft  # 確認用（1280x720・動きなし）→ outputs/ep01_draft.mp4
python3 build_video.py          # 本番（1920x1080・ゆっくりズーム）→ outputs/ep01_退職金と40年の家計簿.mp4
python3 make_thumbnail.py       # outputs/thumbnail_ep01.jpg
python3 make_prompts.py         # images.json → 画像プロンプト_ep01.txt
```
声のモデル（`genba_karute_shorts/vv/models/` に置く）：0, 1, 2, 3, 4, 7, 12, 15, 21 の各 .vvm
（`https://github.com/VOICEVOX/voicevox_vvm/releases/download/0.16.2/<番号>.vvm`）。

## ファイル
- `voices.json`：役ごとの声（仮）。和子・語りの声は、`voice_samples/` の聞き比べでユーザーが決める
- `readings.json`：読み間違いの直し（音声だけ。字幕は台本どおり）。例：お義母さん→おかあさん、七回忌→しちかいき、和子→かずこ、俺の金→俺のカネ。`_regex` は決まった形の直し（助詞「は」＋ね・な・よ・さ＋句読点 →「わ」）。新しい回でも使う
- `images.json`：画像40枚の割り当て（どの文から切り替えるか）と英語プロンプト。`images/<番号>.png|jpg|webp` を置くと仮画像と差し替わる
- `画像プロンプト_ep01.txt`：ユーザーが画像サイトに貼るプロンプト集（優先A 25枚、B 15枚）
- `parse_script.py`：台本の【語り】【台詞・人物】（映像）を読み取る

## 仕様
- 間：文と文0.45秒、台詞と台詞0.8秒、場面の切り替え1.8秒、幕の切り替え2.6秒
- 字幕：画面下に白文字＋黒縁。会話は名前を色分けして「」で表示。和子が手紙やノートを読む部分は語りの声と語りの字幕
- 画像：場面の最初の文の0.8秒前に切り替え。0.4秒の暗転でつなぐ。本番は5%のゆっくりズーム
- BGM：`make_piano_bgm.py`（げんばのカルテと同じ、合成の静かなピアノ。外部素材なし）。声より20dB小さく
- 音量：-16 LUFS

## 声のクレジット（概要欄に入れる）
使った声すべてを「VOICEVOX:名前」で書く。仮の割り当てなら：
VOICEVOX:九州そら、VOICEVOX:麒ヶ島宗麟、VOICEVOX:剣崎雌雄、VOICEVOX:後鬼、VOICEVOX:冥鳴ひまり、VOICEVOX:波音リツ、VOICEVOX:東北イタコ、VOICEVOX:四国めたん
- 除外した声：No.7（商用は事前確認が必要）、もち子さん（音声作品は対象外）
- 後鬼は「企業が携わる形」なら事前確認が必要。個人のチャンネルなら不要。売却時は買い手が企業なら確認が要る（要注意）
