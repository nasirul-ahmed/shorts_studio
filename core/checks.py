"""Looks at the finished file. Anything found here holds the video back."""
import re
import subprocess

from core import config as C
from core.llm import ask_json
from core.tools import FFMPEG, ff


def check(st, c, ep, video, want, folder):
    bad = []
    log = subprocess.run([FFMPEG, "-hide_banner", "-nostats", "-i", str(video), "-vf", f"blackdetect=d=0.3,freezedetect=n=0.0005:d={st.FREEZE}", "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", log); dur = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])
    if abs(dur - want) > .35: bad.append(f"length is {dur:.1f} s, expected {want:.1f} s")
    if not 15 <= dur <= 59: bad.append(f"length {dur:.1f} s is outside 15-59 s")
    if "1080x1920" not in log: bad.append("not 1080x1920")
    if "black_start" in log: bad.append("contains black frames")
    if "freeze_start" in log: bad.append("the picture stands still too long")
    loud = re.findall(r"I:\s+(-?[\d.]+) LUFS", log)
    if not loud or not -18 < float(loud[-1]) < -11: bad.append(f"loudness is off ({loud[-1] if loud else 'none'} LUFS)")
    sheet = folder / "sheet.jpg"; ff("-i", video, "-vf", f"fps={15 / dur:.5f},scale=300:-1,tile=5x3", "-frames:v", 1, sheet)
    if C.AI_REVIEW and C.LLM != "ollama":
        lines = " / ".join(q["text"] for s in ep["shots"] for q in s["say"])
        r = ask_json(f"""{st.review(ep) if hasattr(st, "review") else st.REVIEW}
The picture is a contact sheet of 15 frames in order. Title: {ep['title']}. Spoken lines: {lines}
Reply with JSON only: {{"ok": true or false, "problems": ["short plain sentences"]}}""", lambda d: [] if isinstance(d.get("ok"), bool) else ["ok must be true or false"], images=[sheet], tries=2, what="review")
        if not r["ok"]: bad += ["review: " + p for p in r.get("problems") or ["no reason given"]]
    return bad
