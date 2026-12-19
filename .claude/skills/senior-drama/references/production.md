# 声・読み・音声・画像・動画・サムネ（道具の使い方）

道具は `senior_drama/tools/`（全部の回で共用）。設定は回のフォルダ（`senior_drama/epNN_video/`）。
コマンドは回のフォルダで `python3 ../tools/<道具>.py` と打つ。

## 回のフォルダの中身
| ファイル | 中身 | だれが直す |
|---|---|---|
| `episode.json` | id、label（第N話）、台本の場所、title_card（動画の題）、output_name、title_checks（競合チェックの記録）、names（登場人物の正しい読み・カタカナ）、thumbnail（サムネの文字・色・名前札）、narrator_notes（語りの声で読む注記を足すとき） | Claude |
| `voices.json` | 役ごとの声：name、style_id、speed、pitch、intonation、color（字幕の名前の色 &H00BBGGRR&）、display（字幕に出す名前） | ユーザーが選び Claude が書く |
| `readings.json` | この回だけの読み直し（音声だけ。字幕は台本どおり） | Claude |
| `images.json` | style、characters（人物の英語の外見）、images（id・start・pri・jp・en、使い回しは use） | Claude |
| `images/` | ユーザーが作った画像 `<id>.png/jpg/webp` | ユーザー |
| `voicevox_fix/<役>/wav/` | ユーザーがVOICEVOXエディタで直したWAV（連番つき） | ユーザー |
| `build/`・`outputs/*.mp4` | 作り直せるので git に入れない | 自動 |

共通の読み直しは `tools/readings_common.json`（お義母さん→おかあさん、七回忌→しちかいき、稼いだ金→カネ、助詞の「は」＋ね・な・よ・さ＋句読点→「わ」など）。**2回以上出た誤読は共通へ**、その回だけの名前などは回の readings.json へ。

## 道具
| 道具 | すること |
|---|---|
| `new_episode.py epNN <台本名>`（senior_drama で） | 回のフォルダと台本のひな形を作る。声・BGM設定・サムネの型を前の回から写す |
| `voice_compare.py <役> female/male` | その役の最初の5文を、今の声と候補（`tools/voice_candidates.json`）で読ませる → `voice_samples/<役>/` |
| `check_episode.py [script/audio/video]` | 毎回の確認（checks.md） |
| `build_audio.py` | 台本 → 一文ずつ合成（キャッシュあり）→ `build/voice.wav`・`timeline.json`。直したWAVがあれば自動で差し替え |
| `sync_description.py` | 台本の幕見出しの時刻・概要欄の目次・長さ・音声クレジットを実測に合わせる。build_audio のあと毎回 |
| `listen_sheet.py 語り 和子 修二,真由美,…` | 聞き直し用：役ごとに文だけをつないだmp3（listen/、gitに入れない）と番号つきの聞き直しシート。ユーザーは「修二3」のように番号で伝える |
| `import_fix.py <役> <WAV…>` | ユーザーが直して送ってきたWAVを番号で取り込み（前回と同じ中身は飛ばす）→ 音声を作り直し → 確認 → 前後つきの試聴用mp3。届いたら毎回これ |
| `make_voicevox_fix.py <役>` | その役の台詞を読み直し済みの形で `voicevox_fix/<役>/<回>_<役>_台詞（声・話速・抑揚・音高）.txt`（ファイル名に設定が見えるので取り違えにくい）・対応表.csv に書き出す（ユーザーがエディタに読み込む） |
| `make_prompts.py` | images.json → `画像プロンプト_<id>.txt`（ユーザーが画像サイトに貼る） |
| `build_video.py --draft` / `build_video.py` | 仮動画（1280x720・動きなし）／本番（1920x1080・5%ズーム）。BGMは make_piano_bgm.py（外部素材なし） |
| `make_thumbnail.py` | episode.json の thumbnail → `outputs/thumbnail_<id>.jpg`（左右分割の前後型、下に数字の帯） |

## 直し方（ユーザーの指摘 → どこを直すか）
| 指摘 | 直す所 | 確かめ方 |
|---|---|---|
| 読み間違い（例：金をキン、和子をワコ） | 共通か回の readings（言い回しごと。「金」単独は他を壊すので不可） | 同じ語を含む全文のカナを確認（check_episode.py script）。その文だけ聞かせる |
| 「ほんの少し間をあけて」 | readings に言い回しごと「｜」を入れる（例：ほしいんじゃありません→ほしいんじゃ｜ありません）。｜は約0.25秒の間（読点「、」は約0.9秒で長すぎる）。VOICEVOX用の台詞では「、」になる | その文だけ聞かせる |
| 助詞「は」をハと読む | readings の `_regex` | 同上 |
| 速い・遅い | voices.json の speed（語りは 0.92→0.96 にした実績） | 1分ほど聞かせる |
| 片言・イントネーション | まず intonation。ダメなら `make_voicevox_fix.py <役>` でユーザーがエディタで直す。**役ごとに別プロジェクト・別プリセット・別フォルダ**（番号は役ごとに001から。import_fix がファイル名の本文で役と番号を照合し、違う役のものは取り込まない）。**1つの書き出しに1文だけ**（2文入れると字幕がずれ、次の文が二重に流れる）。台詞.txt の行は消さない | check が差し替え本数・番号のないファイル・2文入りの疑い（長さとファイル名）を出す |
| 間（ま） | build_audio.py の GAP_*（全回に効くので慎重に）か、台本の改行・場面の区切り | 聞かせる |
| 声が合わない | voice_compare.py で聞き比べ → voices.json | ユーザーが番号で選ぶ |

直したら必ず：`build_audio.py` → `sync_description.py` → `check_episode.py audio`。ユーザーには直した文だけを抜き出して聞かせる（全体を書き出さない）。

## 画像
- 漫画調・16:9。1枚目は冒頭の一声と同じ場面（予告）。人物の外見は characters に英語で固定し、回想（若いころ）は年齢つきの別の書き方にする
- 優先A（話の要所）から作ってもらう。足りない分は仮画像のまま動く
- start は `cue_text`（（映像：〜）の書き出し）か `at`（文の一部）。どちらも台本の中で1か所に決まる言葉にする

## サムネ
- 左右分割（左：ひどい言葉／右：場面）、下に黒帯で数字（赤）。年齢つき名前札
- 名前札の位置（labels の x・y）は実際の画像を見て直す
- 出したら必ず画像を見て、文字のはみ出し・重なりがないか確かめる
