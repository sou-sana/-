# 台本（../scripts/ep01_taishokukin_kakeibo.md）を、話者つきの文の並びに分ける
import re
from pathlib import Path
SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "ep01_taishokukin_kakeibo.md"

def parse():
    md = SCRIPT.read_text()
    body = md[md.index("## 第0幕"):md.index("## 概要欄")]
    items, act, cue = [], None, None
    for raw in body.splitlines():
        line = raw.strip()
        if line.startswith("## "):
            act = line[3:]; continue
        m = re.match(r"^（映像：(.*)）$", line)
        if m:
            cue = m.group(1); items.append({"type": "cue", "text": cue, "act": act}); continue
        m = re.match(r"^【(語り|台詞・([^】]+))】(.*)$", line)
        if not m:
            continue
        speaker = "語り" if m.group(1) == "語り" else m.group(2)
        text = m.group(3)
        note = ""
        n = re.match(r"^（([^）]*)）(.*)$", text)
        if n:
            note, text = n.group(1), n.group(2)
        voice = speaker
        if "ハツの手紙" in note or "母の言葉" in note or "ノートを読んで" in note or "家計簿に書きながら" in note:
            voice = "語り"   # 和子が読み上げる・書く台詞は語りの声で静かに
        sents = [s for s in re.split(r"(?<=[。？！])(?![」』])|(?<=[。？！][」』])", text) if s.strip()]
        items.append({"type": "line", "speaker": speaker, "voice": voice, "note": note,
                      "text": text, "sentences": sents, "act": act})
    return items

if __name__ == "__main__":
    it = parse()
    lines = [x for x in it if x["type"] == "line"]
    print(len(lines), "lines,", sum(len(x["sentences"]) for x in lines), "sentences,", sum(x["type"] == "cue" for x in it), "cues")
    for x in lines[:8]: print(x["speaker"], x["note"], x["sentences"])
