"""Turns an episode into exact timings: voices first, then shot lengths, captions and mouth movement."""
import re

import numpy as np
import soundfile as sf

from core import config as C


SR = 48000

def speak(ep, folder, voices):
    from kokoro_onnx import Kokoro
    from scipy.signal import resample_poly
    model = C.MODELS / "kokoro-v1.0.int8.onnx"
    k = Kokoro(str(model), str(C.MODELS / "voices-v1.0.bin"))
    folder.mkdir(exist_ok=True)
    for i, s in enumerate(ep["shots"]):
        for j, q in enumerate(s["say"]):
            v, semi, speed = voices[q["voice"]]
            a, sr = k.create(re.sub(r"\b[Bb]r{2,}\b", "burr", q.get("speak") or q["text"]), voice=v, speed=speed * .97, lang="en-us")
            loud = np.where(np.abs(a) > .012)[0]
            a = a[max(0, loud[0] - 240): loud[-1] + 1400] / np.abs(a).max()
            r = 2 ** (semi / 12)
            a = resample_poly(a, SR // 100, int(sr * r / 100))      # child-like pitch
            q["file"], q["len"] = f"{folder.name}/{i}_{j}.wav", len(a) / SR
            sf.write(folder / f"{i}_{j}.wav", a * .9, SR)


def pages(text, t0, length):
    """Splits a line into caption pages of at most two short rows, timed by letter count."""
    words, total, t, out, row, n = text.upper().split(), sum(len(w) + 1 for w in text.split()), t0, [], [[]], 0
    for w in words:
        if n and n + len(w) > 12:
            if len(row) == 2:
                out.append(row); row = [[]]
            else:
                row.append([])
            n = 0
        row[-1].append([w, round(t, 3)]); n += len(w) + 1
        t += (len(w) + 1) / total * length
    out.append(row)
    return out


def compile_episode(ep, word_at=lambda s: None):
    t, shots, caps, talk = 0.0, [], [], []
    for i, s in enumerate(ep["shots"]):
        q0 = .2 if i == 0 else .3
        need = q0 + sum(q["len"] + .22 for q in s["say"]) + (.35 if s.get("subscribe") else .1)
        dur = max(float(s["dur"]), need); dur = np.ceil(dur * 2 - 1e-6) / 2           # whole beats, so cuts land on the music
        at = t + q0
        for q in s["say"]:
            q["t"] = round(at, 3); end = at + q["len"]
            pg = pages(q["text"], at, q["len"])
            for a, rows in enumerate(pg):
                nxt = pg[a + 1][0][0][1] if a + 1 < len(pg) else min(end + .3, t + dur)
                if not s.get("subscribe") and not s.get("outro"):
                    caps.append({"t0": rows[0][0][1], "t1": round(nxt, 3), "size": 128, "lines": rows})
            if q["voice"] != "narrator":
                talk.append({"who": q["voice"], "t0": q["t"], "t1": round(end, 3)})
            at = end + .22
        if s.get("word"):
            k = word_at(s); w0 = t + (dur * k if k else .3)
            w0 = max(w0, at if s["say"] else 0); w1 = min(w0 + 1.2, t + dur)
            if w1 - w0 > .35 and not s.get("subscribe"):
                caps = [c for c in caps if c["t1"] <= w0 + .3 or c["t0"] >= w1]
                for c in caps:
                    c["t1"] = min(c["t1"], w0) if c["t0"] < w0 < c["t1"] else c["t1"]
                caps.append({"t0": round(w0, 3), "t1": round(w1, 3), "size": 210, "lines": [[[s["word"].upper(), round(w0, 3)]]]})
        shots.append({**s, "t0": round(t, 3), "t1": round(t + dur, 3)})
        t += dur
    return {"duration": round(t, 3), "shots": shots, "captions": caps, "talk": talk}
