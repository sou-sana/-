# VOICEVOX CORE（オフライン）で台詞・語りをWAVにする。声の一式は ../../genba_karute_shorts/vv を共用
from pathlib import Path
from ep import VV
_syn = None

def synth():
    global _syn
    if _syn is None:
        from voicevox_core.blocking import Onnxruntime, OpenJtalk, Synthesizer, VoiceModelFile
        ort = Onnxruntime.load_once(filename=str(next((VV / "onnxruntime").glob("lib/libvoicevox_onnxruntime.so.*"))))
        _syn = Synthesizer(ort, OpenJtalk(str(VV / "dict")))
        for vvm in sorted((VV / "models").glob("*.vvm")):
            with VoiceModelFile.open(str(vvm)) as m:
                _syn.load_voice_model(m)
    return _syn

SHORT = "｜"          # 読みの中の「｜」＝ほんの少しの間（読点「、」の間は約0.9秒と長すぎるとき用）
SHORT_SEC = 0.25      # その間の長さ（話速をかける前）

def plain(text):
    """VOICEVOXにそのまま渡せる文（｜→、）"""
    return text.replace(SHORT, "、")

def say(text, v, out):
    s = synth()
    q = s.create_audio_query(plain(text), v["style_id"])
    if SHORT in text:
        # ｜の手前までにできる間の数を数え、その次の間（＝｜の所）だけ短くする
        pauses = [ap.pause_mora for ap in q.accent_phrases if ap.pause_mora is not None]
        pos = 0
        for part in text.split(SHORT)[:-1]:
            pos += len(part) + 1
            k = sum(ap.pause_mora is not None for ap in s.create_audio_query(plain(text[:pos - 1]) + "、", v["style_id"]).accent_phrases) - 1
            if 0 <= k < len(pauses):
                pm = pauses[k]
                if isinstance(pm, dict):
                    pm["vowel_length"] = SHORT_SEC
                else:
                    pm.vowel_length = SHORT_SEC
    q.speed_scale = v.get("speed", 1.0)
    q.pitch_scale = v.get("pitch", 0.0)
    q.intonation_scale = v.get("intonation", 1.0)
    q.volume_scale = v.get("volume", 1.0)
    q.pre_phoneme_length = 0.1
    q.post_phoneme_length = 0.1
    Path(out).write_bytes(s.synthesis(q, v["style_id"]))
