# 新しい回のフォルダを作る（毎回同じ形にする）
# usage（senior_drama で）：python3 tools/new_episode.py ep02 ep02_xxxx   → ep02_video/ と scripts/ep02_xxxx.md
# 声・読みは直前の回（--from ep01_video）から写す。声を変えるなら voice_compare.py で聞き比べてから voices.json を直す
import json, shutil, sys
from pathlib import Path
SD = Path(__file__).resolve().parents[1]
eid, slug = sys.argv[1], sys.argv[2]
src = SD / (sys.argv[sys.argv.index("--from") + 1] if "--from" in sys.argv else "ep01_video")
d = SD / f"{eid}_video"
if d.exists():
    raise SystemExit(f"{d} はもうあります")
d.mkdir()
(d / "images").mkdir()
shutil.copy(src / "voices.json", d / "voices.json")
shutil.copy(src / ".gitignore", d / ".gitignore")
(d / "readings.json").write_text(json.dumps({"_note": f"{eid}だけの読み直し（共通の直しは tools/readings_common.json）"}, ensure_ascii=False, indent=1))
(d / "images.json").write_text(json.dumps({"style": json.loads((src / "images.json").read_text())["style"], "characters": {}, "images": [
    {"id": "title", "start": {"cue_text": "タイトル"}, "pri": "-", "jp": "タイトル（自動で作る）", "en": ""}]}, ensure_ascii=False, indent=1))
(d / "episode.json").write_text(json.dumps({
    "id": eid, "label": f"第{int(eid[2:])}話", "script": f"../scripts/{slug}.md",
    "title_card": "（動画の中に出す短い題）", "output_name": f"{eid}_（短い題）",
    "title_checks": [], "names": {"（主人公の名前）": "（カタカナの読み）"},
    "thumbnail": json.loads((src / "episode.json").read_text())["thumbnail"]}, ensure_ascii=False, indent=1))
sc = SD / "scripts" / f"{slug}.md"
if not sc.exists():
    sc.write_text("# （仮題）\n\n## タイトル\n\n## 第0幕　冒頭（0:00〜）\n（映像：タイトル）\n\n## 概要欄\n```\n▼目次\n0:00 \n\n音声：VOICEVOX:\n```\n\n## 事実確認\n| 内容 | 出典 |\n|---|---|\n")
print("作成：", d, sc)
print("次：episode.json の title_card・names・thumbnail と、台本を書く（SKILL の手順 1〜）")
