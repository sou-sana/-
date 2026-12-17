# 全文を一文ずつ合成し、間を入れて1本の voice.wav にする。タイミングは build/timeline.json
import hashlib, json, wave
from pathlib import Path
from parse_script import parse
from tts import say

root = Path(__file__).parent
build = root / "build"; (build / "tts").mkdir(parents=True, exist_ok=True)
VOICES = {k: v for k, v in json.loads((root / "voices.json").read_text()).items() if not k.startswith("_")}
_R = json.loads((root / "readings.json").read_text())
READ = {k: v for k, v in _R.items() if not k.startswith("_")}
READ_RE = _R.get("_regex", {})
LEAD, GAP_SENT, GAP_LINE, GAP_CUE, GAP_ACT, TAIL = 0.6, 0.45, 0.8, 1.8, 2.6, 4.0

def reading(t):
    import re
    for pat, rep in READ_RE.items():
        t = re.sub(pat, rep, t)
    for k in sorted(READ, key=len, reverse=True):
        t = t.replace(k, READ[k])
    return t

def overrides():
    """voicevox_fix/<役>/wav/ にユーザーがVOICEVOXで直したWAVがあれば、対応表の番号で台本の文に結びつける"""
    import csv, re, subprocess
    out = {}
    for d in (root / "voicevox_fix").glob("*"):
        table, wavdir = d / "対応表.csv", d / "wav"
        if not table.exists() or not wavdir.exists():
            continue
        rows = list(csv.DictReader(open(table)))
        files = sorted(wavdir.glob("*.wav"))
        for f in files:
            m = re.match(r"^0*(\d+)", f.name)
            if not m:
                continue
            n = int(m.group(1))
            if 1 <= n <= len(rows):
                conv = build / "tts" / f"ov_{d.name}_{n:03d}.wav"
                if not conv.exists() or conv.stat().st_mtime < f.stat().st_mtime:
                    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(f), "-ac", "1", "-ar", "24000", "-sample_fmt", "s16", str(conv)], check=True)
                out[(d.name, rows[n - 1]["台本の文"])] = conv
    return out


def main():
    items = parse()
    ov = overrides()
    if ov:
        print("VOICEVOXで直した音声:", len(ov), "文")
    rate, pcm, t = 24000, [], 0.0
    def sil(sec):
        pcm.append(b"\x00\x00" * int(rate * sec))
    sil(LEAD); t = LEAD
    timeline, pending_gap, act = {"sentences": [], "cues": []}, 0.0, None
    for it in items:
        if it["act"] != act and act is not None:
            pending_gap = max(pending_gap, GAP_ACT)
        act = it["act"]
        if it["type"] == "cue":
            pending_gap = max(pending_gap, GAP_CUE)
            timeline["cues"].append({"text": it["text"], "act": act, "at_index": len(timeline["sentences"])})
            continue
        v = VOICES[it["voice"]]
        for j, s in enumerate(it["sentences"]):
            if timeline["sentences"]:
                g = pending_gap or (GAP_SENT if j > 0 else GAP_LINE)
                sil(g); t += g
            pending_gap = 0.0
            spoken = reading(s)
            key = hashlib.md5(json.dumps([spoken, v], ensure_ascii=False).encode()).hexdigest()[:16]
            w = ov.get((it["voice"], s)) or build / "tts" / f"{key}.wav"
            if not w.exists():
                say(spoken, v, w)
            with wave.open(str(w)) as f:
                assert f.getframerate() == rate and f.getnchannels() == 1
                data = f.readframes(f.getnframes()); sec = f.getnframes() / rate
            timeline["sentences"].append({"speaker": it["speaker"], "text": s, "start": round(t, 3), "end": round(t + sec, 3), "act": act})
            pcm.append(data); t += sec
    sil(TAIL); t += TAIL
    timeline["total"] = round(t, 3)
    for c in timeline["cues"]:
        i = c["at_index"]
        c["start"] = timeline["sentences"][i]["start"] if i < len(timeline["sentences"]) else t
    with wave.open(str(build / "voice.wav"), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(rate); f.writeframes(b"".join(pcm))
    (build / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=1))
    print(f"total {t/60:.1f} min, {len(timeline['sentences'])} sentences")

if __name__ == "__main__":
    main()
