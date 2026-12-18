# 全文を一文ずつ合成し、間を入れて1本の voice.wav にする。タイミングは build/timeline.json
import hashlib, re, json, wave
from pathlib import Path
from parse_script import parse
from tts import say

from ep import EP as root, BUILD as build, voices, readings
(build / "tts").mkdir(parents=True, exist_ok=True)
VOICES = voices()
READ, READ_RE = readings()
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


def wav_for(voice, s, ov):
    """その文に使うWAV（直したWAVがあればそれ、なければ合成のキャッシュ）"""
    v = VOICES[voice]
    spoken = reading(s)
    key = hashlib.md5(json.dumps([spoken, {k: v[k] for k in ("name", "style_id", "speed", "pitch", "intonation", "volume") if k in v}], ensure_ascii=False).encode()).hexdigest()[:16]
    return spoken, ov.get((voice, s)) or build / "tts" / f"{key}.wav"


def source_hash(items=None, ov=None):
    """台本・声・読み・差し替え音声の中身の指紋。timeline.json に残し、check_episode.py が「音声が古くないか」を見る"""
    items = items if items is not None else parse()
    ov = ov if ov is not None else overrides()
    ids = []
    for it in items:
        if it["type"] == "cue":
            ids.append("cue:" + it["text"] + re.sub(r"（[0-9:]+〜[0-9:]+）", "", str(it["act"])))   # 幕見出しの時刻は sync_description が書き換えるので除く
        else:
            for s in it["sentences"]:
                w = wav_for(it["voice"], s, ov)[1]
                ids.append(w.name + (f":{w.stat().st_size}" if w.name.startswith("ov_") and w.exists() else ""))
    return hashlib.md5("\n".join(ids).encode()).hexdigest()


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
            spoken, w = wav_for(it["voice"], s, ov)
            if not w.exists():
                say(spoken, v, w)
            with wave.open(str(w)) as f:
                assert f.getframerate() == rate and f.getnchannels() == 1
                data = f.readframes(f.getnframes()); sec = f.getnframes() / rate
            timeline["sentences"].append({"speaker": it["speaker"], "text": s, "start": round(t, 3), "end": round(t + sec, 3), "act": act})
            pcm.append(data); t += sec
    sil(TAIL); t += TAIL
    timeline["total"] = round(t, 3)
    timeline["source"] = source_hash(items, ov)
    for c in timeline["cues"]:
        i = c["at_index"]
        c["start"] = timeline["sentences"][i]["start"] if i < len(timeline["sentences"]) else t
    with wave.open(str(build / "voice.wav"), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(rate); f.writeframes(b"".join(pcm))
    (build / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=1))
    print(f"total {t/60:.1f} min, {len(timeline['sentences'])} sentences")

if __name__ == "__main__":
    main()
