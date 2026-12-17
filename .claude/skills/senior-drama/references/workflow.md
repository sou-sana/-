# 工程と関門（毎回この順。中身が変わっても同じ）

コマンドはすべて回のフォルダ（例：`senior_drama/ep02_video`）で実行する。`../tools/` が共通の道具。
「関門」＝次の工程へ進む条件。通っていなければ戻る。

| # | 工程 | だれが | やること | 関門 |
|---|---|---|---|---|
| 1 | 題材と反撃の一手 | Claude→ユーザー | 視聴者の不安（年金・退職金・介護・相続など）から題材を選ぶ。反撃の中身を、使われすぎの型と比べて決める（script.md） | 反撃の中身が一言で言え、使われすぎの型でない |
| 2 | タイトル案 | Claude | 先頭20字に「何をされたか＋反撃の予告」。年齢を数字で。案を2〜3本 | 案に検索語3〜5個を添えた |
| 3 | **競合チェック** | ユーザー（Claude in Chrome） | `senior_drama/title_check_chrome.md` の依頼文を〈〉を埋めて渡す。結果を `youtube_market_research/title_competition_<回>_<日付>.md` に記録 | 記録がある。同じ中身の伸びた動画がない、またはずらし方が決まった |
| 4 | 直す | Claude | 結果をもとにタイトル・冒頭3秒・反撃の一手・サムネ文字を直す。大きく変えたら3へ戻る（ep01は3回） | ユーザーが「これで」と言った |
| 5 | 台本 | Claude→ユーザー | 型（README）で書く。事実確認・計算・伏線の確認（script.md）。ユーザーに読んでもらい直す | `check_episode.py script` の台本の✗が0、ユーザーが決定稿にOK |
| 6 | 回のフォルダ | Claude | `python3 tools/new_episode.py epNN <台本名>`（senior_drama で）。episode.json の title_card・names・thumbnail・title_checks を埋める | episode.json が埋まった |
| 7 | 声と読み | Claude→ユーザー | 新しい役は `python3 ../tools/voice_compare.py <役> female/male` で聞き比べ → voices.json。読みは `check_episode.py script` の△を直す（readings.json・共通は readings_common.json） | 名前の読み✗が0、ユーザーが声を決めた |
| 8 | 音声 | Claude | `python3 ../tools/build_audio.py` → `python3 ../tools/sync_description.py`（目次・長さ・クレジット） | `check_episode.py audio` の✗が0 |
| 9 | 聞いて直す | ユーザー→Claude | 読み間違い・テンポ・イントネーションの指摘を直す（production.md の「直し方」）。正雄のように声の癖が強い役は `make_voicevox_fix.py <役>` でユーザーがエディタで直す。直すたびに 8 をやり直す | ユーザーが「声はOK」と言った |
| 10 | 画像 | Claude→ユーザー | images.json（場面ごとの画像と英語プロンプト）→ `python3 ../tools/make_prompts.py` → ユーザーが作って `images/<番号>.png` に置く | `check_episode.py` の画像の✗が0、未着は△で伝える |
| 11 | 仮動画 | Claude | 頼まれたときだけ `python3 ../tools/build_video.py --draft`（1280x720・動きなし） | 字幕のコマ（build/check_frames）を目で見た |
| 12 | **「出力して」** | ユーザー | ユーザーの言葉を待つ。ここを自分から越えない | ユーザーが言った |
| 13 | 本番 | Claude | `python3 ../tools/build_video.py` → `python3 ../tools/make_thumbnail.py` → `check_episode.py video` | ✗が0。サムネと字幕のコマを目で見てからユーザーに渡す |
| 14 | 記録 | Claude | 台本の改訂履歴、HANDOFF、commit・push（作業ブランチ） | push した。HANDOFF に次の一手がある |

## 毎回の初回準備（新しいコンテナのとき）
```sh
apt-get update && apt-get install -y fonts-noto-cjk
sh genba_karute_shorts/setup_voicevox.sh       # VOICEVOX CORE
pip install pillow numpy scipy --break-system-packages
```
声のモデル（`genba_karute_shorts/vv/models/`）：0,1,2,3,4,12,15,21 などの .vvm を
`https://github.com/VOICEVOX/voicevox_vvm/releases/download/0.16.2/<番号>.vvm` から取る（No.7 は使わない声だが同じファイルに別の声も入るため、置いてあっても構わない）。
足りない声は「声のモデルが見つからない」エラーになるので、voicevox_vvm の README の対応表で番号を調べて足す。

## 公開までの流れ（3本ずつ）
- 同じテーマで反撃の型を変えた3本を続けて出す（例：家計簿で証明／介護から退職する宣言／子どもたち全員が母の側につく）
- 2本目以降も 1〜14 を毎回すべて踏む。前の回の道具と設定は new_episode.py で写す
