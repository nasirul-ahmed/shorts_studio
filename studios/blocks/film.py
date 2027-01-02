"""3D block films. A film is a folder in channels/<channel>/films with story.json (the screenplay) and post.json.
shots.js (shots drawn by hand) and sound.py (own music and effects) are only needed when a film wants something the engine doesn't do by itself."""
import json
import os
import re
import shutil
import subprocess

import numpy as np
import soundfile as sf

from core import config as C
from core.store import lock
from core.tools import NODE, ff
from studios.blocks.screenplay import advise, check, directed, same, words
from studios.blocks.soundtrack import direct

HERE = C.BASE / "studios" / "blocks"
ENDING, TEMPLATES, FPS, SR = HERE / "ending", C.BASE / "templates", 30, 48000


ENDINGS = {"ending": ENDING, "ending_avatar": HERE / "ending_avatar"}      # one for each look


def read(p): return json.loads(p.read_text("utf-8"))


def folders(c, film):
    d = ENDINGS.get(film) or c.dir / "films" / film
    if not (d / "story.json").exists(): raise SystemExit(f"{c.name} has no film called '{film}'. Run: studio films {c.id}")
    w = c.sub("film_work") / film; w.mkdir(exist_ok=True); return d, w


def timeline(c, film):
    d, w = folders(c, film); f = w / "timeline.json"
    if not f.exists() or f.stat().st_mtime < (d / "story.json").stat().st_mtime: raise SystemExit(f"The story is new or has changed. Run: studio voices {c.id} {film}")
    return d, w, read(f)


def templates():
    for d in sorted(TEMPLATES.iterdir()):
        if (d / "template.md").exists() and not d.name.startswith("_"): print(f"  {d.name:20} {(d / 'template.md').read_text('utf-8').splitlines()[2]}")


def new(c, film, template):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", film) or film in ENDINGS: raise SystemExit("Use only letters, numbers and _ in the name, for example 04_salary")
    t, d = TEMPLATES / (template or ""), c.dir / "films" / film
    if not template or not (t / "template.md").exists(): print("Add --template and one of these:"); templates(); return 1
    if d.exists(): raise SystemExit("That film already exists")
    shutil.copytree(t, d, ignore=shutil.ignore_patterns("template.md")); print(f"Read {t / 'template.md'}\nThen write story.json and post.json in {d}. Everything a screenplay can use: studio words"); return 0


def films(c):
    root = c.dir / "films"
    for d in sorted(root.iterdir()) if root.exists() else []:
        if not (d / "story.json").exists(): continue
        w, p = c.dir / "film_work" / d.name, read(d / "post.json"); done = [n for n, f in (("voices", "timeline.json"), ("pictures", "silent.mp4"), ("sound", "mix.wav"), ("finished", "final.mp4")) if (w / f).exists()]
        print(f"  {d.name:22} {p.get('template', ''):18} {'in ready_to_post' if (c.ready / (p.get('posted_as') or d.name)).exists() else ', '.join(done) or 'story only'}")


def voices(c, film):
    """Voices first: how long each line takes decides how long each shot is."""
    from core import timeline as TL
    d, w = folders(c, film); ep = same(read(d / "story.json")); who = {k: (v["voice"], v["pitch"], v["speed"]) for k, v in read(HERE / "voices.json").items()}; ids = [s["id"] for s in ep["shots"]]; code = (d / "shots.js").read_text("utf-8") if (d / "shots.js").exists() else ""; cast_voices(ep, who)
    if len(set(ids)) != len(ids): raise SystemExit("Two shots have the same id in story.json")
    for i in [s["id"] for s in ep["shots"] if not directed(s)]:
        if not re.search(rf"^\s*{re.escape(i)}\s*\(", code, re.M): raise SystemExit(f"Shot {i} has no \"set\" or \"place\" in story.json, and shots.js doesn't draw it either")
    if ep.get("style") not in (None, "toy", "avatar"): raise SystemExit("\"style\" in story.json can be \"avatar\" (the block look) or \"toy\" (the first look)")
    if any(map(directed, ep["shots"])):
        bad = check(ep, list(who), code)
        if bad: raise SystemExit("The screenplay has mistakes:\n- " + "\n- ".join(bad) + "\nEverything you can use: studio words")
    for t in advise(ep): print("tip:", t)
    for s in ep["shots"]:
        for q in s.setdefault("say", []):
            if q["voice"] not in who: raise SystemExit(f"Unknown voice '{q['voice']}'. You have: {', '.join(who)}")
    lines = [q for s in ep["shots"] for q in s["say"]]; said = [[q.get("speak") or q["text"], list(who[q["voice"]])] for q in lines]; memo = w / "v" / "said.json"; old = read(memo) if memo.exists() else {}
    if json.loads(json.dumps(said)) == old.get("said") and all((w / f).exists() for f, _ in old["files"]):          # only the pictures changed: the recorded voices stay
        for q, (f, n) in zip(lines, old["files"]): q["file"], q["len"] = f, n
    else: TL.speak(ep, w / "v", who); memo.write_text(json.dumps({"said": said, "files": [[q["file"], q["len"]] for q in lines]}), encoding="utf-8")
    tl = TL.compile_episode(ep); tl.update(fps=FPS, style=ep.get("style"), ending=bool(ep.get("ending")), cast=ep.get("cast") or {}, sets=ep.get("sets") or {}); lips = {}
    for s in tl["shots"]:
        for q in s["say"]:
            if q.get("off_screen"): continue              # a voice over the picture: nobody's mouth moves
            a = np.abs(sf.read(w / q["file"])[0]); n = SR // FPS; e = np.array([a[i:i + n].mean() for i in range(0, len(a), n)]); e = np.convolve(e / np.percentile(e, 92), [.25, .5, .25], "same").clip(0, 1); lips.setdefault(q.get("who") or q["voice"], []).append([q["t"], [round(float(x), 2) for x in e]])
    tl["lips"] = lips; direct(tl); (w / "timeline.json").write_text(json.dumps(tl), encoding="utf-8")
    for s in tl["shots"]: print(f"  {s['id']}  {s['t0']:5.1f} - {s['t1']:5.1f}  " + " / ".join(q["text"] for q in s["say"]))
    print(f"{tl['duration']} seconds, plus the 4.5 second ending")


def cast_voices(ep, who):
    """A line may name a person instead of a voice: {"who": "tiny", "text": "..."}. The person's voice is in the cast: a name from voices.json, or its own settings."""
    for k, c in (ep.get("cast") or {}).items():
        if isinstance(c, dict) and isinstance(c.get("voice"), dict): v = c["voice"]; who[k] = (v["voice"], v.get("pitch", 0), v.get("speed", .85))
    for s in ep["shots"]:
        for q in s.setdefault("say", []):
            if "voice" in q: continue
            k = q.get("who"); c = (ep.get("cast") or {}).get(k); v = c.get("voice") if isinstance(c, dict) else None; q["voice"] = k if isinstance(v, dict) or not v and k in who else v or f"none for {k}"


def render(d, w, *args):
    if subprocess.run([NODE, str(HERE / "engine" / "render.mjs"), str(w / "timeline.json"), str(d / "shots.js"), *map(str, args)]).returncode: raise SystemExit("Drawing failed. The message above says why. It names the shot in story.json, or 'film.js' for a mistake in shots.js.")


def look(c, film, times=None):
    """Still pictures on one sheet, to check before the slow part."""
    from PIL import Image, ImageDraw
    d, w = folders(c, film); f = w / "timeline.json"
    if not f.exists() or f.stat().st_mtime < (d / "story.json").stat().st_mtime: voices(c, film)
    d, w, tl = timeline(c, film); T = [str(float(t)) for t in (times.split(",") if times else [f"{s['t0'] + (s['t1'] - s['t0']) * k:.2f}" for s in tl["shots"] for k in (.12, .5, .88)])]
    if max(map(float, T)) >= tl["duration"]: raise SystemExit(f"This film ends at {tl['duration']} seconds")
    render(d, w, w / "stills", "--stills", ",".join(T)); cols = min(6, len(T)); W, H = 270, 480; sheet = Image.new("RGB", (W * cols, H * -(-len(T) // cols))); g = ImageDraw.Draw(sheet)
    for i, t in enumerate(T):
        s = next(s["id"] for s in tl["shots"] if float(t) < s["t1"]); x, y = i % cols * W, i // cols * H; sheet.paste(Image.open(w / "stills" / f"{t}.jpg").resize((W, H)), (x, y)); g.rectangle((x, y, x + 74, y + 14), fill="black"); g.text((x + 4, y + 2), f"{s}  {t}s", fill="yellow")
    sheet.save(w / "look.jpg", quality=90); print("Open", w / "look.jpg")


def places(only=None, time="day"):
    """Draws every finished place from every ready camera onto one sheet for each place."""
    all_ = {n: p["views"] for n, p in words()["places"].items()}
    names = [n.strip() for n in only.split(",")] if only else list(all_)
    for n in names:
        if n not in all_: raise SystemExit(f"No place called '{n}'. There are: {', '.join(all_)}")
    w = C.BASE / "studios" / "blocks" / "places"; w.mkdir(exist_ok=True); run = w / f"work_{time}_{names[0]}"; run.mkdir(exist_ok=True)
    shots = [{"id": f"P{i}", "place": n, "time": time, "t0": i * 10, "t1": i * 10 + 10, "say": [], "night": time == "night"} for i, n in enumerate(names)]
    (run / "timeline.json").write_text(json.dumps({"shots": shots, "duration": len(names) * 10, "fps": FPS, "lips": {}, "captions": [], "ending": False}), encoding="utf-8"); (run / "shots.js").write_text((HERE / "catalog.js").read_text("utf-8"), encoding="utf-8")
    T = [(n, v, f"{i * 10 + k + .5}") for i, n in enumerate(names) for k, v in enumerate(all_[n])]; render(run, run, run / "stills", "--stills", ",".join(t for *_, t in T))
    for n in names:
        mine = [(v, t) for m, v, t in T if m == n]; sheet(run / "stills", [(t, f"{n}: {v}") for v, t in mine], w / f"{n}_{time}.jpg", 3 if len(mine) < 7 else 4, 360, 640)
    print("Open", w)


def characters(only=None, c=None, film=None):
    """Draws characters from six sides (front, corner, side, back, whole body, face): names, all of them, or the cast of one film. What you see here is what every shot uses."""
    from studios.blocks.screenplay import identity, rows
    v = words()
    if film:
        ep = read(folders(c, film)[0] / "story.json"); cast = {k: q if isinstance(q, dict) else {"kind": q} for k, q in (ep.get("cast") or {}).items()}
        ids = dict.fromkeys([*(k for s in ep["shots"] for k in ([s["on"]] if isinstance(s.get("on"), str) else s.get("on") or [])), *cast]); who = {k: {"id": k, "kind": k, **cast.get(k, {})} for k in ids}; who = {k: q for k, q in who.items() if q["kind"] in v["people"] and not q.get("alive")}; name = film
    else:
        ids = [n.strip() for n in only.split(",")] if only else list(v["looks"]); who = {k: {"id": k, "kind": k} for k in ids}; name = "_".join(ids)[:60] if only else "everybody"
        for k in ids:
            if k not in v["people"]: raise SystemExit(f"Nobody called '{k}'. There are: {', '.join(v['people'])}")
    w = HERE / "characters"; run = w / f"work_{name}"; run.mkdir(parents=True, exist_ok=True); views = ("front", "corner", "side", "back", "whole", "face")
    (run / "timeline.json").write_text(json.dumps({"style": "avatar", "shots": [{"id": f"P{i}", "who": k, "def": q, "t0": i * 6, "t1": i * 6 + 6, "say": []} for i, (k, q) in enumerate(who.items())], "duration": len(who) * 6, "fps": FPS, "lips": {}, "captions": [], "ending": False}), encoding="utf-8"); (run / "shots.js").write_text((HERE / "people.js").read_text("utf-8"), encoding="utf-8")
    T = [(f"{i * 6 + n + .5}", f"{k}: {s}") for i, k in enumerate(who) for n, s in enumerate(views)]; render(run, run, run / "stills", "--stills", ",".join(t for t, _ in T)); sheet(run / "stills", T, w / f"{name}.jpg", 6 if len(who) < 4 else 12, 270, 480)
    if only and len(ids) == 1 and only in v["looks"]: identity(v, only)
    print("Open", w / f"{name}.jpg")


def sheet(stills, items, out, cols=6, W=270, H=480):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (W * min(cols, len(items)), H * -(-len(items) // cols))); g = ImageDraw.Draw(im)
    for i, (t, label) in enumerate(items):
        x, y = i % cols * W, i // cols * H; im.paste(Image.open(stills / f"{t}.jpg").resize((W, H)), (x, y)); g.rectangle((x, y, x + 8 + 6 * len(label), y + 14), fill="black"); g.text((x + 4, y + 2), label, fill="yellow")
    im.save(out, quality=90)


def sound(c, film):
    from studios.blocks.score import mix
    d, w, tl = timeline(c, film); a = mix(tl, d, w)
    if film in ENDINGS: sf.write(d / "sound.wav", a, SR, subtype="FLOAT"); (w / "silent.mp4").exists() and shutil.copy2(w / "silent.mp4", d / "silent.mp4"); return
    end = ENDINGS["ending_avatar" if tl.get("style") == "avatar" else "ending"]
    sf.write(w / "raw.wav", np.tanh(np.concatenate([a, sf.read(end / "sound.wav", always_2d=True)[0]]) * 1.1), SR); ff("-i", w / "raw.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000", w / "mix.wav")
    s = w / "silent.mp4"
    if not s.exists() or s.stat().st_mtime < (w / "timeline.json").stat().st_mtime: print(f"Sound ready. The pictures aren't drawn yet: studio build {c.id} {film}"); return
    (w / "list.txt").write_text("".join(f"file '{p.as_posix()}'\n" for p in (s, end / "silent.mp4")), encoding="utf-8"); tmp = w / "final_part.mp4"
    ff("-f", "concat", "-safe", "0", "-i", w / "list.txt", "-i", w / "mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", tmp)
    try: os.replace(tmp, w / "final.mp4")
    except PermissionError: raise SystemExit(f"The new film is ready, but the old final.mp4 is open in another program, so it can't be replaced. Close it, then run build again. The new film is here: {tmp}")
    print("Finished:", w / "final.mp4")


def build(c, film):
    """Voices, every picture, sound, ending."""
    with lock(C.STATE / "filming.lock", wait=3 * 3600): _build(c, film)


def _build(c, film):
    voices(c, film); d, w, _ = timeline(c, film); tmp = w / "silent_part.mp4"; render(d, w, tmp, "--workers", C.RENDER_WORKERS); os.replace(tmp, w / "silent.mp4"); sound(c, film)


def ready(c, film):
    """Moves a finished film into the normal path: ready_to_post, Telegram, YouTube."""
    from core import backlog, publish
    d, w, _ = timeline(c, film); v, p = w / "final.mp4", read(d / "post.json"); to = c.ready / (p.get("posted_as") or film)
    if to.exists(): raise SystemExit(f"{to} is already there. Nothing was copied.")
    if not v.exists() or v.stat().st_mtime < max((d / f).stat().st_mtime for f in ("story.json", "shots.js", "sound.py") if (d / f).exists()): raise SystemExit(f"There is no finished video of the latest version. Run: studio build {c.id} {film}")
    if not isinstance(p.get("made_for_kids"), bool): raise SystemExit("post.json: set made_for_kids to true or false. True for children's cartoons, false only if the video is really for teens or adults")
    if "CHANGE" in json.dumps(p): raise SystemExit("post.json still has text marked CHANGE")
    to.mkdir(); shutil.copy2(v, to / "video.mp4"); (to / "episode.json").write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8"); title, desc, tags = publish.texts(c, p)
    (to / "upload_text.txt").write_text(f"TITLE\n{title}\n\nDESCRIPTION\n{desc}\n\nTAGS\n{', '.join(tags)}\n\nAUDIENCE\n{'Yes' if p['made_for_kids'] else 'No'}, it's {'' if p['made_for_kids'] else 'not '}made for kids\n", encoding="utf-8")
    backlog.update(); print(f"It's in {to}\nSend it to Telegram: studio phone")
