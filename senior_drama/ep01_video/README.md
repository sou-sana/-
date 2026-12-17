# 第1話 動画づくり（退職金と40年の家計簿）

台本：`../scripts/ep01_taishokukin_kakeibo.md`（決定稿）。作り方と確認は全部の回で共通：スキル `.claude/skills/senior-drama/`（工程と関門は `references/workflow.md`、道具は `references/production.md`）。道具本体は `../tools/`。

## よく使う（このフォルダで）
```sh
python3 ../tools/check_episode.py script   # 台本・読み・画像の確認
python3 ../tools/build_audio.py            # 音声（キャッシュあり。全部作り直すと約6分）
python3 ../tools/sync_description.py       # 目次・長さ・クレジットを実測に合わせる
python3 ../tools/check_episode.py audio
python3 ../tools/build_video.py --draft    # 仮動画 → outputs/ep01_draft.mp4（頼まれたときだけ）
python3 ../tools/build_video.py            # 本番 → outputs/ep01_退職金と40年の家計簿.mp4（ユーザーの「出力して」のあと）
python3 ../tools/make_thumbnail.py         # outputs/thumbnail_ep01.jpg
python3 ../tools/make_prompts.py           # 画像プロンプト_ep01.txt
```

## このフォルダのファイル
- `episode.json`：この回の設定（題・登場人物の読み・サムネの文字・競合チェックの記録）
- `voices.json`：声。語り・和子＝九州そら（ユーザー決定）、正雄＝麒ヶ島宗麟（ユーザー決定）。ほかは仮
- `readings.json`：この回だけの読み直し（和子→かずこ）。共通の直しは `../tools/readings_common.json`
- `images.json`／`画像プロンプト_ep01.txt`：画像45枚の割り当てとプロンプト（AIで作るのは43枚、優先A・B）。`images/<番号>.png` を置くと仮画像と差し替わる
- `voice_samples/`：聞き比べに使った声（和子 A〜E、正雄 1〜6）
- `voicevox_fix/正雄/`：ユーザーがVOICEVOXエディタで直すための台詞と対応表。直したWAVは `wav/` に連番つきで置く

## 仕様
- 間：文と文0.45秒、台詞と台詞0.8秒、場面の切り替え1.8秒、幕の切り替え2.6秒
- 字幕：画面下に白文字＋黒縁。会話は名前を色分けして「」で表示。和子が手紙やノートを読む部分は語りの声と語りの字幕
- 画像：場面の最初の文の0.8秒前に切り替え。0.4秒の暗転でつなぐ。本番は5%のゆっくりズーム
- BGM：合成の静かなピアノ（外部素材なし）。声より20dB小さく。音量 -16 LUFS

## 声のクレジット（概要欄。sync_description.py が台本に書き込む）
VOICEVOX:九州そら、VOICEVOX:麒ヶ島宗麟、VOICEVOX:剣崎雌雄、VOICEVOX:後鬼、VOICEVOX:冥鳴ひまり、VOICEVOX:波音リツ、VOICEVOX:東北イタコ、VOICEVOX:四国めたん
- 除外した声：No.7（商用は事前確認が必要）、もち子さん（音声作品は対象外）
- 後鬼は「企業が携わる形」なら事前確認が必要。個人のチャンネルなら不要。売却時は買い手が企業なら確認が要る（要注意）
