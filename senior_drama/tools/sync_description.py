# 音声を作ったあと：台本の幕見出しの時刻・概要欄の目次・長さ・音声クレジットを、実際の音声（build/timeline.json）と voices.json に合わせる
import json, re
from ep import SCRIPT, BUILD
tl = json.loads((BUILD / "timeline.json").read_text())
starts = {}
for x in tl["sentences"]:
    starts.setdefault(x["act"], x["start"])
acts = list(starts)
fmt = lambda t: f"{round(t)//60}:{round(t)%60:02d}"
s = SCRIPT.read_text()
for i, a in enumerate(acts):
    st = 0 if i == 0 else starts[a] - 0.6
    en = (starts[acts[i + 1]] - 0.6) if i + 1 < len(acts) else tl["total"]
    s = s.replace("## " + a, "## " + re.sub(r"（[0-9:]+〜[0-9:]+）", f"（{fmt(st)}〜{fmt(en)}）", a), 1)
if "▼目次" in s:
    a = s.index("▼目次"); b = s.index("▼", a + 1)
    lines, k = s[a:b].split("\n"), 0
    for j, line in enumerate(lines):
        m = re.match(r"^\d+:\d\d (.*)$", line)
        if m and k < len(acts):
            lines[j] = f"{fmt(0 if k == 0 else starts[acts[k]] - 0.6)} {m.group(1)}"; k += 1
    s = s[:a] + "\n".join(lines) + s[b:]
s = re.sub(r"- 長さ：[\d.]+分（[^）]*）", f"- 長さ：{tl['total']/60:.1f}分（実際に合成した長さ。声を変えたら測り直す）", s)
SCRIPT.write_text(s)
print("目次を更新：", [fmt(starts[a]) for a in acts], f"{tl['total']/60:.1f}分")

# 音声クレジット（VOICEVOX の利用規約で必須）：実際に使った声の名前を並べる
from ep import voices
used = []
for v in voices().values():
    if v["name"] not in used:
        used.append(v["name"])
credit = "音声：" + "、".join(f"VOICEVOX:{n}" for n in used)
s = SCRIPT.read_text()
s2 = re.sub(r"^音声：VOICEVOX:.*$", credit, s, flags=re.M)
if s2 == s and credit not in s:
    print("！ 概要欄に「音声：VOICEVOX:」の行がありません。足してください：", credit)
SCRIPT.write_text(s2)
print(credit)
