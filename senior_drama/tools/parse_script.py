# 台本（episode.json の script）を、話者つきの文の並びに分ける
import re
from pathlib import Path
from ep import SCRIPT, CONF
# （ ）の注記にこの言葉があれば、その台詞は語りの声で読む（手紙・ノートを読み上げる場面など）。回ごとに episode.json の narrator_notes で足せる
NARRATOR_NOTES = ["の手紙", "母の言葉", "を読んで", "に書きながら"] + CONF.get("narrator_notes", [])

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
        if any(w in note for w in NARRATOR_NOTES):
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
