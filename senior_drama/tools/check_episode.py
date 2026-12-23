# 毎回同じ確認をする道具。回のフォルダで実行する
#   python3 ../tools/check_episode.py          （そのときできる確認を全部）
#   python3 ../tools/check_episode.py script   （台本だけ：音声を作る前）
#   python3 ../tools/check_episode.py audio    （音声を作ったあと）
#   python3 ../tools/check_episode.py video    （動画を書き出したあと）
# 印：✗ 直すまで先へ進まない ／ △ 耳か目で確かめる ／ ✓ 問題なし
import json, re, subprocess, sys
from pathlib import Path
from ep import EP, CONF, SCRIPT, BUILD, OUT, TOOLS, voices, readings

stage = sys.argv[1] if len(sys.argv) > 1 else "all"
bad, warn = [], []
def ng(msg): bad.append(msg); print("✗", msg)
def chk(msg): warn.append(msg); print("△", msg)
def ok(msg): print("✓", msg)
def head(t): print(f"\n―― {t} ――")

from parse_script import parse
items = parse()
lines = [x for x in items if x["type"] == "line"]
cues = [x for x in items if x["type"] == "cue"]
sents = [(x["voice"], s) for x in lines for s in x["sentences"]]
V = voices()
md = SCRIPT.read_text()


def check_script():
    head("台本")
    # 1) タイトルは Chrome の競合チェックを通したか（CLAUDE.md の約束）
    recs = [EP / p for p in CONF.get("title_checks", [])]
    if not recs:
        ng("episode.json に title_checks（Chromeで競合を調べた記録のファイル）がない。タイトル確定前に title_check_chrome.md の手順で調べる")
    for p in recs:
        (ok if p.exists() and p.stat().st_size > 500 else ng)(f"競合チェックの記録：{p.name}")
    raw = json.dumps(CONF, ensure_ascii=False)
    holes = re.findall(r"（(?:動画の中に出す短い題|短い題|主人公の名前|カタカナの読み)）", raw)
    (ng if holes else ok)(f"episode.json に埋めていない所：{sorted(set(holes))}" if holes else "episode.json は埋まっている")
    if not lines:
        ng("台本に【語り】【台詞・〜】の行がない")
    # 2) 台本の書式：読めない行がないか
    body = md[md.index("## 第0幕"):md.index("## 概要欄")]
    stray = [l for l in body.splitlines() if l.strip().startswith("【") and not re.match(r"^【(語り|台詞・[^】]+)】", l.strip())]
    (ng if stray else ok)(f"話者の書き方がおかしい行 {len(stray)}件" + (f"：{stray[:3]}" if stray else ""))
    # 3) 全員に声があるか
    miss = sorted({x["voice"] for x in lines} - set(V))
    (ng if miss else ok)(f"voices.json に声がない役：{miss}" if miss else "全員に声が割り当て済み")
    # 4) 事実の出典
    urls = re.findall(r"https?://\S+", md)
    (ok if urls else ng)(f"出典URL {len(urls)}件（制度・金額の事実確認表）")
    # 5) 長さの目安（1分あたり約300字で概算。正確な長さは音声を作って測る）
    chars = sum(len(s) for _, s in sents)
    ok(f"{len(lines)}台詞・{len(sents)}文・{chars}字（目安 {chars/300:.0f}分）")
    if not re.search(r"^音声：VOICEVOX:", md, re.M):
        ng("概要欄に「音声：VOICEVOX:〜」の行がない（クレジットは利用規約で必須）")


def check_readings():
    head("読み（VOICEVOXのカナで確認）")
    from build_audio import reading
    from tts import synth
    s = synth()
    import os
    null = os.open(os.devnull, os.O_WRONLY); saved = os.dup(2); os.dup2(null, 2)   # OpenJTalkの細かい警告を隠す
    names = CONF.get("names", {})
    # 必ずこう読む語（readings_common.json と回の readings.json の "_must"）。名前と同じく、外れたら✗
    import json as _j
    must = {}
    for p_ in (TOOLS / "readings_common.json", EP / "readings.json"):
        if p_.exists():
            must.update(_j.loads(p_.read_text()).get("_must", {}))
    same_k = lambda k: k.replace("ウ", "オ").replace("エ", "イ")   # 長音の書き方の揺れ（ギョウ／ギョオ）をならす
    from build_audio import overrides
    ov = overrides()
    kin_ok = ("退職金", "借金", "年金", "預金", "貯金", "現金", "料金", "賃金", "金額", "金利", "返金", "送金", "入金",
              "頭金", "資金", "税金", "金曜", "給付金", "一時金", "保険金", "代金", "献金", "罰金", "金庫", "基金", "礼金", "敷金", "残金", "お金")
    seen, n = set(), 0
    for voice, t in sents:
        if (voice, t) in seen:
            continue
        seen.add((voice, t))
        if voice not in V:
            continue
        spoken = reading(t)
        try:
            raw = s.create_audio_query(spoken.replace("｜", "、"), V[voice]["style_id"]).kana
            kana = re.sub(r"[/'_、？！。]", "", raw)
        except Exception as e:
            os.dup2(saved, 2); ng(f"読みを作れない：{t}（{e}）"); os.dup2(null, 2); continue
        n += 1
        for name, yomi in names.items():
            if name in t and yomi not in kana:
                ng(f"名前「{name}」が{yomi}と読まれていない：{t}　→ readings.json に足す")
        for w, yomi in must.items():
            if w in t:
                if (voice, t) in ov and t in CONF.get("heard_ok", []):
                    pass   # ユーザーが耳で確かめてOKと言った文（episode.json の heard_ok）
                elif (voice, t) in ov:
                    chk(f"「{w}」を含む文は、VOICEVOXで直した音声を使っている → {yomi}と読んでいるか耳で確かめる：{t}")
                elif same_k(yomi) not in same_k(kana):
                    ng(f"「{w}」が{yomi}と読まれていない：{t}　→ readings に足す")
        if "キン" in kana:
            rest = spoken   # 読み直し（readings）を当てたあとの文で見る
            for w in kin_ok:
                rest = rest.replace(w, "")
            if "金" in rest:
                chk(f"「金」がキン：{t}　（カネなら readings.json に言い回しごと足す）")
        if re.search(r"ワ'?ワ", raw):   # 区切り（/ 、）をまたがない「ワワ」＝笑い声などの読み違い
            ng(f"笑い声などが「ワワ」と読まれている：{t}　→ readings にカタカナで足す（例：ははは→ハハハ）")
        if re.search(r"ハ[ネナヨサ](?![ア-ン])", kana) and re.search(r"は[ねなよさ]", spoken):
            chk(f"助詞の「は」がハ？：{t}")
    os.dup2(saved, 2)
    ok(f"{n}文のカナを確認（名前 {len(names)}人：{'・'.join(names)}／必ずこう読む語 {len(must)}：{'・'.join(f'{k}={v}' for k, v in must.items())}）")
    if not names:
        ng("episode.json に names（登場人物の正しい読み・カタカナ）がない")


def anchors():
    """images.json の各画像が、台本のどこから出るか。見つからない・2か所以上は✗"""
    spec = json.loads((EP / "images.json").read_text())
    res = []
    for im in spec["images"]:
        st = im["start"]
        if "cue_text" in st:
            hit = [c for c in cues if c["text"].startswith(st["cue_text"])]
        elif "at" in st:
            hit = [s for _, s in sents if st["at"] in s]
        else:
            hit = cues[st["cue"] - 1:st["cue"]]
        res.append((im, len(hit)))
    return spec, res


def check_images():
    head("画像")
    spec, res = anchors()
    ids = [im["id"] for im in spec["images"]]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    (ng if dup else ok)(f"画像の番号の重複：{dup}" if dup else f"画像 {len(ids)}枚（番号の重複なし）")
    for im, k in res:
        if k != 1:
            ng(f"画像 {im['id']} の出る場所が{'見つからない' if k == 0 else f'{k}か所ある'}：{im['start']}")
    if all(k == 1 for _, k in res):
        ok("全画像の出る場所が台本の中で1か所に決まる")
    used = {im["start"].get("cue_text") for im in spec["images"]}
    nocue = [c["text"][:20] for c in cues if not any(u and c["text"].startswith(u) for u in used)]
    if nocue:
        chk(f"画像の切り替えがない（映像：）指定 {len(nocue)}件（前の画像が続く。意図どおりか）：{nocue[:5]}")
    have = [p.stem for p in (EP / "images").glob("*") if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".mp4")] if (EP / "images").exists() else []
    need = [im["id"] for im in spec["images"] if not im.get("use") and im["id"] != "title"]
    left = [i for i in need if i not in have]
    (chk if left else ok)(f"画像ファイル {len(need)-len(left)}/{len(need)}枚" + (f"（未着：{','.join(left[:12])}{'…' if len(left) > 12 else ''}は仮画像になる）" if left else ""))


def check_audio():
    head("音声（build_audio.py のあと）")
    tlp = BUILD / "timeline.json"
    if not tlp.exists():
        ng("build/timeline.json がない → python3 ../tools/build_audio.py"); return
    tl = json.loads(tlp.read_text())
    from build_audio import source_hash
    fresh = tl.get("source") == source_hash()
    (ok if fresh else ng)("音声が台本・声・読み・差し替え音声の最新に合っている" if fresh else "台本・声・読み・差し替え音声を直したあと、音声を作り直していない → build_audio.py")
    ok(f"長さ {tl['total']/60:.1f}分")
    # 台本の幕見出し・目次の時刻
    starts = {}
    for x in tl["sentences"]:
        starts.setdefault(x["act"], x["start"])
    toc = re.findall(r"^(\d+):(\d\d) ", md[md.find("▼目次"):], re.M)
    acts = list(starts)
    diff = [a for i, a in enumerate(acts[1:], 1) if i < len(toc) and abs(int(toc[i][0]) * 60 + int(toc[i][1]) - (starts[a] - 0.6)) > 2]
    (ng if diff or len(toc) < len(acts) else ok)("目次の時刻が実際の音声と合っている" if not diff and len(toc) >= len(acts) else f"目次の時刻がずれている → python3 ../tools/sync_description.py（{len(diff)}か所）")
    m = re.search(r"^音声：(.*)$", md, re.M)
    names = {v["name"] for v in V.values()}
    lack = [n for n in names if not m or f"VOICEVOX:{n}" not in m.group(1)]
    (ng if lack else ok)(f"音声クレジットに足りない声：{lack} → sync_description.py" if lack else "音声クレジットに全員の声がある")
    # 差し替え音声（VOICEVOXエディタで直したWAV）
    fx = EP / "voicevox_fix"
    if fx.exists():
        for d in sorted(p for p in fx.iterdir() if p.is_dir()):
            wavs = list((d / "wav").glob("*.wav")) if (d / "wav").exists() else []
            ok(f"{d.name}の差し替え音声 {len(wavs)}本（voicevox_fix/{d.name}/wav）")
            # 1つのWAVに1文だけか（2文以上入れると字幕と音声がずれ、次の文が二重に流れる）
            import wave as _w
            from build_audio import overrides, wav_for
            nrows = sum(1 for _ in open(d / "対応表.csv", encoding="utf-8")) - 1 if (d / "対応表.csv").exists() else 0
            for w in wavs:
                m = re.match(r"^0*(\d+)", w.name)
                if not m or not 1 <= int(m.group(1)) <= nrows:
                    ng(f"{w.name}：先頭に対応表の番号（001〜{nrows:03d}）がないので使われない")
                elif len(re.findall(r"[。？！]", re.sub(r"[。？！…]+$", "", w.stem))) >= 1:
                    ng(f"{w.name}：ファイル名に2文以上の文が見える → 1つの書き出しに1文だけにする")
            for (role, sent), conv in overrides().items():
                if role != d.name:
                    continue
                tts = wav_for(role, sent, {})[1]
                if not tts.exists():
                    continue
                dur = lambda p: (lambda f: f.getnframes() / f.getframerate())(_w.open(str(p)))
                a, b = dur(conv), dur(tts)
                if a > b * 1.8 + 0.5:
                    ng(f"{conv.name[-7:-4]}番：{a:.1f}秒（元は{b:.1f}秒）。2文以上入っている → 1つの書き出しに1文だけにする：{sent[:20]}")
                elif a > b * 1.25 + 0.3:
                    chk(f"{conv.name[-7:-4]}番：{a:.1f}秒（元は{b:.1f}秒）。長い。2文入っていないか聞いて確かめる：{sent[:20]}")
            import csv
            rows = list(csv.DictReader((d / "対応表.csv").open(encoding="utf-8"))) if (d / "対応表.csv").exists() else []
            now = {t for v_, t in sents if v_ == d.name}
            gone = [r["番号"] for r in rows if r["台本の文"] not in now]
            if gone:
                ng(f"{d.name}の対応表が古い（台本から消えた文：{','.join(gone[:8])}）→ make_voicevox_fix.py {d.name} で作り直し、ユーザーに新しい台詞のtxtを渡す")
    # 画像の表示時間
    spec, res = anchors()
    if all(k == 1 for _, k in res):
        def st(im):
            s = im["start"]
            if "cue_text" in s: t = next(c["start"] for c in tl["cues"] if c["text"].startswith(s["cue_text"]))
            elif "cue" in s: t = tl["cues"][s["cue"] - 1]["start"]
            else: t = next(x["start"] for x in tl["sentences"] if s["at"] in x["text"])
            return max(0.0, t - 0.8)
        sh = sorted(((st(im), im["id"]) for im in spec["images"]))
        short = [(sh[k][1], round(sh[k + 1][0] - sh[k][0], 1)) for k in range(len(sh) - 1) if sh[k + 1][0] - sh[k][0] < 2.0]
        long_ = [(sh[k][1], round(((sh[k + 1][0] if k + 1 < len(sh) else tl["total"]) - sh[k][0]) / 60, 1)) for k in range(len(sh)) if ((sh[k + 1][0] if k + 1 < len(sh) else tl["total"]) - sh[k][0]) > 180]
        (ng if short else ok)(f"表示が2秒未満の画像：{short}" if short else "どの画像も2秒以上出る")
        if long_:
            chk(f"3分を超えて同じ画像（分）：{long_}（画像を足すか検討）")


def check_video():
    head("動画（build_video.py のあと）")
    mp4s = sorted(OUT.glob("*.mp4"), key=lambda p: p.stat().st_mtime) if OUT.exists() else []
    if not mp4s:
        chk("動画がまだない（書き出しはユーザーの「出力して」のあと）"); return
    v = mp4s[-1]
    tl = json.loads((BUILD / "timeline.json").read_text())
    stale = v.stat().st_mtime < (BUILD / "timeline.json").stat().st_mtime
    (ng if stale else ok)(f"{v.name} は音声を作り直す前のもの → build_video.py をやり直す" if stale else f"{v.name} は最新の音声から作られている")
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(v)], capture_output=True, text=True).stdout)
    (ok if abs(dur - tl["total"]) < 3 else ng)(f"動画の長さ {dur/60:.2f}分（音声 {tl['total']/60:.2f}分）")
    r = subprocess.run(["ffmpeg", "-nostats", "-i", str(v), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)
    if m:
        lufs = float(m[-1]); (ok if -17.5 <= lufs <= -13.5 else ng)(f"音量 {lufs} LUFS（目安 -16前後。YouTubeは-14に下げるだけなので小さすぎないこと）")
    fr = BUILD / "check_frames"; fr.mkdir(exist_ok=True)
    picks = [x for x in tl["sentences"] if len(x["text"]) > 30][:: max(1, len([x for x in tl["sentences"] if len(x["text"]) > 30]) // 4)][:4]
    for i, x in enumerate(picks):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{(x['start'] + x['end']) / 2:.2f}", "-i", str(v), "-frames:v", "1", str(fr / f"{i}.jpg")])
    chk(f"字幕の見た目を目で確認：build/check_frames/0〜{len(picks)-1}.jpg（2行に収まる・」で始まる行がない・名前の色）")
    th = OUT / f"thumbnail_{CONF['id']}.jpg"
    if th.exists():
        from PIL import Image
        w, h = Image.open(th).size
        (ok if (w, h) == (1280, 720) and th.stat().st_size < 2_000_000 else ng)(f"サムネ {w}x{h}・{th.stat().st_size//1024}KB（1280x720・2MB未満）")


if stage in ("all", "script"):
    check_script(); check_readings(); check_images()
if stage in ("all", "audio"):
    check_audio()
if stage in ("all", "video"):
    check_video()
print(f"\n結果：✗ {len(bad)}件（直すまで先へ進まない）／△ {len(warn)}件（耳・目で確かめる）")
sys.exit(1 if bad else 0)
