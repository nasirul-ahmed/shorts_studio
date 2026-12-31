"""3D block films. A film is a folder in channels/<channel>/films with story.json, shots.js, sound.py and post.json."""
import json
import os
import re
import shutil
import subprocess

import numpy as np
import soundfile as sf

from core import config as C
from core.tools import NODE, ff

HERE = C.BASE / "studios" / "blocks"
ENDING, TEMPLATES, FPS, SR = HERE / "ending", C.BASE / "templates", 30, 48000


def read(p): return json.loads(p.read_text("utf-8"))


def places(c, film):
    d = ENDING if film == "ending" else c.dir / "films" / film
    if not (d / "story.json").exists(): raise SystemExit(f"{c.name} has no film called '{film}'. Run: studio films {c.id}")
    w = c.sub("film_work") / film; w.mkdir(exist_ok=True); return d, w


def timeline(c, film):
    d, w = places(c, film); f = w / "timeline.json"
    if not f.exists() or f.stat().st_mtime < (d / "story.json").stat().st_mtime: raise SystemExit(f"The story is new or has changed. Run: studio voices {c.id} {film}")
    return d, w, read(f)


def templates():
    for d in sorted(TEMPLATES.iterdir()):
        if (d / "template.md").exists() and not d.name.startswith("_"): print(f"  {d.name:20} {(d / 'template.md').read_text('utf-8').splitlines()[2]}")


def new(c, film, template):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", film) or film == "ending": raise SystemExit("Use only letters, numbers and _ in the name, for example 04_salary")
    t, d = TEMPLATES / (template or ""), c.dir / "films" / film
    if not template or not (t / "template.md").exists(): print("Add --template and one of these:"); templates(); return 1
    if d.exists(): raise SystemExit("That film already exists")
    shutil.copytree(t, d, ignore=shutil.ignore_patterns("template.md")); print(f"Read {t / 'template.md'}\nThen edit the four files in {d}"); return 0


def films(c):
    root = c.dir / "films"
    for d in sorted(root.iterdir()) if root.exists() else []:
        if not (d / "story.json").exists(): continue
        w, p = c.dir / "film_work" / d.name, read(d / "post.json"); done = [n for n, f in (("voices", "timeline.json"), ("pictures", "silent.mp4"), ("sound", "mix.wav"), ("finished", "final.mp4")) if (w / f).exists()]
        print(f"  {d.name:22} {p.get('template', ''):18} {'in ready_to_post' if (c.ready / (p.get('posted_as') or d.name)).exists() else ', '.join(done) or 'story only'}")


def voices(c, film):
    """Voices first: how long each line takes decides how long each shot is."""
    from core import timeline as TL
    d, w = places(c, film); ep = read(d / "story.json"); who = {k: (v["voice"], v["pitch"], v["speed"]) for k, v in read(HERE / "voices.json").items()}; ids = [s["id"] for s in ep["shots"]]; code = (d / "shots.js").read_text("utf-8")
    if len(set(ids)) != len(ids): raise SystemExit("Two shots have the same id in story.json")
    for i in ids:
        if not re.search(rf"^\s*{re.escape(i)}\s*\(", code, re.M): raise SystemExit(f"story.json has shot {i}, but shots.js doesn't")
    for s in ep["shots"]:
        for q in s.setdefault("say", []):
            if q["voice"] not in who: raise SystemExit(f"Unknown voice '{q['voice']}'. You have: {', '.join(who)}")
    TL.speak(ep, w / "v", who); tl = TL.compile_episode(ep); tl.update(fps=FPS, ending=bool(ep.get("ending"))); lips = {}
    for s in tl["shots"]:
        for q in s["say"]:
            if q.get("off_screen"): continue              # a voice over the picture: nobody's mouth moves
            a = np.abs(sf.read(w / q["file"])[0]); n = SR // FPS; e = np.array([a[i:i + n].mean() for i in range(0, len(a), n)]); e = np.convolve(e / np.percentile(e, 92), [.25, .5, .25], "same").clip(0, 1); lips.setdefault(q["voice"], []).append([q["t"], [round(float(x), 2) for x in e]])
    tl["lips"] = lips; (w / "timeline.json").write_text(json.dumps(tl), encoding="utf-8")
    for s in tl["shots"]: print(f"  {s['id']}  {s['t0']:5.1f} - {s['t1']:5.1f}  " + " / ".join(q["text"] for q in s["say"]))
    print(f"{tl['duration']} seconds, plus the 4.5 second ending")


def render(d, w, *args):
    if subprocess.run([NODE, str(HERE / "engine" / "render.mjs"), str(w / "timeline.json"), str(d / "shots.js"), *map(str, args)]).returncode: raise SystemExit("Drawing failed. The message above says why. A mistake in shots.js shows as 'film.js'.")


def look(c, film, times=None):
    """Still pictures on one sheet, to check before the slow part."""
    from PIL import Image, ImageDraw
    d, w, tl = timeline(c, film); T = [str(float(t)) for t in (times.split(",") if times else [f"{s['t0'] + (s['t1'] - s['t0']) * k:.2f}" for s in tl["shots"] for k in (.12, .5, .88)])]
    if max(map(float, T)) >= tl["duration"]: raise SystemExit(f"This film ends at {tl['duration']} seconds")
    render(d, w, w / "stills", "--stills", ",".join(T)); cols = min(6, len(T)); W, H = 270, 480; sheet = Image.new("RGB", (W * cols, H * -(-len(T) // cols))); g = ImageDraw.Draw(sheet)
    for i, t in enumerate(T):
        s = next(s["id"] for s in tl["shots"] if float(t) < s["t1"]); x, y = i % cols * W, i // cols * H; sheet.paste(Image.open(w / "stills" / f"{t}.jpg").resize((W, H)), (x, y)); g.rectangle((x, y, x + 74, y + 14), fill="black"); g.text((x + 4, y + 2), f"{s}  {t}s", fill="yellow")
    sheet.save(w / "look.jpg", quality=90); print("Open", w / "look.jpg")


def sound(c, film):
    from studios.blocks.score import mix
    d, w, tl = timeline(c, film); a = mix(tl, d, w)
    if film == "ending": sf.write(ENDING / "sound.wav", a, SR, subtype="FLOAT"); return
    sf.write(w / "raw.wav", np.tanh(np.concatenate([a, sf.read(ENDING / "sound.wav", always_2d=True)[0]]) * 1.1), SR); ff("-i", w / "raw.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000", w / "mix.wav")
    s = w / "silent.mp4"
    if not s.exists() or s.stat().st_mtime < (w / "timeline.json").stat().st_mtime: print(f"Sound ready. The pictures aren't drawn yet: studio build {c.id} {film}"); return
    (w / "list.txt").write_text("".join(f"file '{p.as_posix()}'\n" for p in (s, ENDING / "silent.mp4")), encoding="utf-8"); tmp = w / "final_part.mp4"
    ff("-f", "concat", "-safe", "0", "-i", w / "list.txt", "-i", w / "mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", tmp); os.replace(tmp, w / "final.mp4"); print("Finished:", w / "final.mp4")


def build(c, film):
    """Voices, every picture, sound, ending."""
    voices(c, film); d, w, _ = timeline(c, film); tmp = w / "silent_part.mp4"; render(d, w, tmp, "--workers", C.RENDER_WORKERS); os.replace(tmp, w / "silent.mp4"); sound(c, film)


def ready(c, film):
    """Moves a finished film into the normal path: ready_to_post, Telegram, YouTube."""
    from core import backlog, publish
    d, w, _ = timeline(c, film); v, p = w / "final.mp4", read(d / "post.json"); to = c.ready / (p.get("posted_as") or film)
    if to.exists(): raise SystemExit(f"{to} is already there. Nothing was copied.")
    if not v.exists() or v.stat().st_mtime < max((d / f).stat().st_mtime for f in ("story.json", "shots.js", "sound.py")): raise SystemExit(f"There is no finished video of the latest version. Run: studio build {c.id} {film}")
    if not isinstance(p.get("made_for_kids"), bool): raise SystemExit("post.json: set made_for_kids to true or false. True for children's cartoons, false only if the video is really for teens or adults")
    if "CHANGE" in json.dumps(p): raise SystemExit("post.json still has text marked CHANGE")
    to.mkdir(); shutil.copy2(v, to / "video.mp4"); (to / "episode.json").write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8"); title, desc, tags = publish.texts(c, p)
    (to / "upload_text.txt").write_text(f"TITLE\n{title}\n\nDESCRIPTION\n{desc}\n\nTAGS\n{', '.join(tags)}\n\nAUDIENCE\n{'Yes' if p['made_for_kids'] else 'No'}, it's {'' if p['made_for_kids'] else 'not '}made for kids\n", encoding="utf-8")
    backlog.update(); print(f"It's in {to}\nSend it to Telegram: studio phone")
