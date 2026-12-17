# 回ごとの設定を読む共通部品。ツールは「回のフォルダ（例：senior_drama/ep01_video）」で実行する
# 例：cd senior_drama/ep01_video && python3 ../tools/build_audio.py
import json, os
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
EP = Path(os.environ.get("EP_DIR", Path.cwd())).resolve()
if not (EP / "episode.json").exists():
    raise SystemExit(f"episode.json がありません：{EP}（回のフォルダで実行してください）")
CONF = json.loads((EP / "episode.json").read_text())
SCRIPT = (EP / CONF["script"]).resolve()
BUILD = EP / "build"
OUT = EP / "outputs"
VV = TOOLS.parents[1] / "genba_karute_shorts" / "vv"   # VOICEVOX CORE 一式（setup_voicevox.sh で用意）


def jload(p):
    return {k: v for k, v in json.loads(Path(p).read_text()).items()}


def voices():
    return {k: v for k, v in jload(EP / "voices.json").items() if not k.startswith("_")}


def readings():
    """共通の読み直し（tools/readings_common.json）に、回ごとの読み直し（readings.json）を重ねる"""
    common = jload(TOOLS / "readings_common.json")
    own = jload(EP / "readings.json") if (EP / "readings.json").exists() else {}
    words = {k: v for k, v in {**common, **own}.items() if not k.startswith("_")}
    regex = {**common.get("_regex", {}), **own.get("_regex", {})}
    return words, regex
