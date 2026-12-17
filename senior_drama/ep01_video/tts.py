# VOICEVOX CORE（オフライン）で台詞・語りをWAVにする。声の一式は ../../genba_karute_shorts/vv を共用
from pathlib import Path
VV = Path(__file__).resolve().parents[2] / "genba_karute_shorts" / "vv"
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

def say(text, v, out):
    s = synth()
    q = s.create_audio_query(text, v["style_id"])
    q.speed_scale = v.get("speed", 1.0)
    q.pitch_scale = v.get("pitch", 0.0)
    q.intonation_scale = v.get("intonation", 1.0)
    q.volume_scale = v.get("volume", 1.0)
    q.pre_phoneme_length = 0.1
    q.post_phoneme_length = 0.1
    Path(out).write_bytes(s.synthesis(q, v["style_id"]))
