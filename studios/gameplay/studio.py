"""Your own gameplay recordings, cut into vertical Shorts with a voice, captions, effects and music.
Claude sees labelled pictures of an unused stretch of a recording, so the story matches what is really on screen."""
import json
import re
import shutil

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

from core import config as C
from core import sound, timeline
from core.sound import SR, Fx, bells, knock, pop, puff, slide, whoosh
from core.store import load, save
from core.tools import X264, ff, probe

HERE = C.BASE / "studios" / "gameplay"
FONT = C.BASE / "assets" / "Chango-Regular.ttf"
VIEWS = {"full": "fills the screen; the sides are cut off, so choose focus well", "framed": "shows more of the width over a blurred background; good for menus, text or wide action"}
FOCUS = {"left": 0.0, "center": 0.5, "right": 1.0}
EFFECTS = {"none": "", "zoom_in": "slow push in", "punch": "sudden zoom on the big moment", "shake": "impact or panic", "slow": "slow motion", "freeze": "the picture stops for a joke", "flash": "white flash at the start", "bw": "black and white, for a sad joke"}
VOICES = {"narrator": ("am_puck", 0, 1.12), "friend": ("af_sky", 0, 1.1), "deep": ("am_adam", -2, 1.0)}
CARD = "Subscribe for the next one!"
STRETCH, ENOUGH = 240, 90                           # seconds of recording shown at once, and how much of it must still be unused


# ---------- choosing footage ----------
def recordings(c):
    return sorted((p for p in c.sub("recordings").iterdir() if p.suffix.lower() in (".mp4", ".mov", ".mkv", ".webm")), key=lambda p: p.stat().st_mtime)


def unused(a, b, used):
    """Seconds between a and b that no video has shown yet."""
    n, at = 0.0, a
    for x, y in sorted(used):
        if y > at and x < b: n += max(0, x - at); at = max(at, y)
    return n + max(0, b - at)


def window(length, used):
    """The first stretch with enough new material, or None."""
    for a in range(0, max(1, int(length) - 40), 20):
        b = min(length, a + STRETCH)
        if unused(a, b, used) >= min(ENOUGH, max(40, length - 1) if not used else ENOUGH): return float(a), b
    return None


def left(c):
    """Unused seconds over all recordings that still have a usable stretch."""
    d = load(c.state / "footage.json", {}); return sum(unused(0, n, d.get(p.name, [])) for p in recordings(c) for n in [probe(p)[0]] if window(n, d.get(p.name, [])))


def prepare(c):
    d = load(c.state / "footage.json", {})
    for p in recordings(c):
        length, w, h, _ = probe(p); used = d.get(p.name, []); g = window(length, used)
        if g:
            if h < 700: print(f"  {p.name} is only {w}x{h}. Record at 1920x1080 for a sharp picture.", flush=True)
            a, b = g; near = [[x, y] for x, y in sorted(used) if y > a and x < b]; return {"recording": p.name, "from": round(a, 1), "to": round(b, 1), "used": near, "images": sheets(p, a, b, c.state / "scout", near)}
    raise RuntimeError(f"{c.name}: no unused gameplay left. Record 10 minutes or more and put the file in {c.sub('recordings')}")


def sheets(p, a, b, out, used=()):
    """Pages of 24 pictures, each marked with its second in the recording."""
    shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True); step = max(3, (b - a) / 48)
    ff("-ss", f"{a:.2f}", "-t", f"{b - a:.2f}", "-i", p, "-vf", f"fps=1/{step:.3f}:round=down,scale=400:-2", "-q:v", 4, out / "f%03d.jpg")
    f = sorted(out.glob("f*.jpg")); font, pages, last = ImageFont.truetype(str(FONT), 26), [], None
    for k in range(0, len(f), 24):
        first = Image.open(f[0]); w, h = first.size; page = Image.new("RGB", (w * 4, h * 6), "black")
        for i, x in enumerate(f[k:k + 24]):
            im = Image.open(x).convert("RGB"); g = np.asarray(im.convert("L").resize((40, 24)), float); still = last is not None and np.abs(g - last).mean() < 1.2; last = g
            d = ImageDraw.Draw(im); d.text((8, 6), f"{(sec := a + (k + i) * step):.0f}s" + (" USED" if any(x <= sec <= y for x, y in used) else " still" if still else ""), font=font, fill="#ffe94a", stroke_width=4, stroke_fill="black"); page.paste(im, (i % 4 * w, i // 4 * h))
        n = len(f[k:k + 24]); page.crop((0, 0, w * 4, h * ((n + 3) // 4))).save(out / f"page{k // 24 + 1}.jpg", quality=82); pages.append(out / f"page{k // 24 + 1}.jpg")
    for x in f: x.unlink()
    return pages


# ---------- what the writer may use ----------
def short_list(c):
    names = ", ".join(re.sub(r"[^\w -]", " ", p.stem) for p in recordings(c)) or "none yet"
    return f"Real gameplay recorded by the channel owner. Files: {names}. Each part is written later to fit what is really on screen, so plan feelings, running jokes and questions, not exact events."


def describe(c, ctx):
    rows = lambda m: "\n".join(f"  {k}: {v}" for k, v in m.items() if v)
    already = f" Earlier videos already used seconds {', '.join(f'{x:g}-{y:g}' for x, y in ctx['used'])}: don't use those again." if ctx["used"] else ""
    return f"""The pictures show seconds {ctx['from']:g} to {ctx['to']:g} of one recording. Each picture has its second in the corner; "still" means nothing moved.{already}
at: the second where the shot starts. The shot must end before {ctx['to']:g}. Shots never overlap. Choose moments with action and skip menus, loading and still pictures.
Only describe what the pictures really show; make the voice funny with feelings and thoughts, not with events that didn't happen. Don't read out or mention other players' names, and avoid shots where their chat fills the screen. Don't claim facts about the game.
view:
{rows(VIEWS)}
focus: left, center, right (which part stays in the picture)
effect:
{rows(EFFECTS)}
badge: optional short label at the top such as DAY 3 or TRY 7, 12 characters at most
voice: narrator (the player, excited), friend, deep (dramatic)"""


def example():
    return (HERE / "example.json").read_text("utf-8")


def validate(ep, c, ctx):
    bad, spans = [], []
    if ctx: ep["recording"] = ctx["recording"]
    for i, s in enumerate(ep["shots"], 1):
        w = f"shot {i}: "; s.setdefault("view", "full"); s.setdefault("focus", "center"); s.setdefault("effect", "none")
        if s["view"] not in VIEWS: bad.append(w + f"unknown view {s['view']!r}")
        if s["focus"] not in FOCUS: bad.append(w + f"unknown focus {s['focus']!r}")
        if s["effect"] not in EFFECTS: bad.append(w + f"unknown effect {s['effect']!r}")
        if len(str(s.get("badge") or "")) > 12: bad.append(w + "badge must be 12 characters or fewer")
        if not isinstance(s.get("at"), (int, float)): bad.append(w + "at must be a number of seconds"); continue
        a, b = s["at"], s["at"] + s["dur"] * use(s)
        if ctx and not (ctx["from"] - .1 <= a and b <= ctx["to"] + .1): bad.append(w + f"must stay between {ctx['from']:g} and {ctx['to']:g} s")
        if any(a < y - .4 and b > x + .4 for x, y in spans): bad.append(w + "overlaps another shot")
        if ctx and any(a < y - .4 and b > x + .4 for x, y in ctx["used"]): bad.append(w + "that moment was already used in an earlier video")
        spans.append((a, b))
    return bad


use = lambda s: {"slow": .5, "freeze": .6}.get(s["effect"], 1)      # how much recording a second of film needs


# ---------- filming ----------
def shot_filter(s, d, w, h):
    f = FOCUS[s["focus"]]; e = s["effect"]
    cut = f"setpts={'2*' if e == 'slow' else ''}(PTS-STARTPTS),fps=30"
    if e == "freeze": cut += f",tpad=stop_mode=clone:stop_duration={d:.3f}"
    if s["view"] == "full":
        cw = min(w, h * 9 / 16); g = f"[0:v]{cut},crop={int(cw)}:{int(min(h, cw * 16 / 9))}:(iw-ow)*{f}:(ih-oh)/2,scale=1080:1920:flags=lanczos,setsar=1[p]"
    else:
        cw = min(w, h * 4 / 3); g = (f"[0:v]{cut},split[x][y];[x]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=26:2,eq=brightness=-.12[b];"
                                     f"[y]crop={int(cw)}:{int(h)}:(iw-ow)*{f}:0,scale=1080:-2:flags=lanczos[z];[b][z]overlay=0:(H-h)/2-40,setsar=1[p]")
    zoom = {"zoom_in": f"1+.16*on/{d * 30:.1f}", "punch": f"1+if(gte(on,{d * 12:.1f}),.24*exp(-(on-{d * 12:.1f})/11),0)+.04*on/{d * 30:.1f}", "shake": "1.07"}.get(e)
    if zoom:
        sx, sy = ("+sin(on*2.9)*22*exp(-on/22)", "+cos(on*2.3)*26*exp(-on/22)") if e == "shake" else ("", "")
        g += f";[p]scale=2160:3840,zoompan=z='{zoom}':d=1:x='iw/2-iw/zoom/2{sx}':y='ih/2-ih/zoom/2{sy}':s=1080x1920:fps=30[q]"
    else: g += ";[p]null[q]"
    tail = {"flash": "fade=t=in:st=0:d=.22:color=white", "bw": "hue=s=0,eq=contrast=1.1"}.get(e, "null")
    return g + f";[q]{tail},eq=saturation=1.12:contrast=1.04,trim=duration={d:.4f},setpts=PTS-STARTPTS,format=yuv420p[v]"


def stamp(t):
    c = int(round(t * 100)); return f"{c // 360000}:{c // 6000 % 60:02}:{c // 100 % 60:02}.{c % 100:02}"


def captions(tl, path):
    safe = lambda t: re.sub(r"[{}\\]", "", t); ev = []
    style = lambda name, size, col, y, out: f"Style: {name},Chango,{size},{col},{col},&H00140A05,&H80000000,0,0,0,0,100,100,0,0,1,{out},4,5,40,40,40,1"
    head = "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
    head += "\n".join([style("Cap", 88, "&H00FFFFFF", 0, 10), style("Big", 170, "&H0040E8FF", 0, 14), style("Badge", 62, "&H00FFFFFF", 0, 8), style("Card", 132, "&H00FFFFFF", 0, 12)]) + "\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    add = lambda a, b, st, text, layer=1: ev.append(f"Dialogue: {layer},{stamp(a)},{stamp(b)},{st},,0,0,0,,{text}")
    pop_in = r"\fscx60\fscy60\t(0,90,\fscx112\fscy112)\t(90,160,\fscx100\fscy100)"
    for c in tl["captions"]:
        w = [(x, t, n) for n, row in enumerate(c["lines"]) for x, t in row]
        if c["size"] > 150:
            size = min(170, int(980 / max(3, len(w[0][0])) / .74)); add(c["t0"], c["t1"], "Big", rf"{{\pos(540,640)\fs{size}{pop_in}}}" + safe(w[0][0]), 3); continue
        big = min(104, int(990 / max(sum(len(x) + 1 for x, _ in r) for r in c["lines"]) / .74))
        for i, (_, t, _) in enumerate(w):
            end = w[i + 1][1] if i + 1 < len(w) else c["t1"]; txt, row = "", 0
            for j, (y, _, n) in enumerate(w):
                txt += r"\N" if n != row else (" " if j else ""); row = n
                txt += (r"{\alpha&HFF&}" if j > i else r"{\alpha&H00&\c&H40E8FF&}" if j == i else r"{\alpha&H00&\c&HFFFFFF&}") + safe(y)
            if end > t: add(t, end, "Cap", rf"{{\pos(540,1270)\fs{big}}}" + txt)
    for s in tl["shots"]:
        if s.get("badge"): add(s["t0"], s["t1"], "Badge", rf"{{\pos(540,230)\3c&H1E3CFF&\4a&HFF&}}" + safe(str(s["badge"]).upper()), 2)
        if s.get("outro"): add(s["t0"] + .1, s["t1"], "Card", rf"{{\pos(540,820)\3c&H2020E8&\bord26{pop_in}}}SUBSCRIBE", 4); add(s["t0"] + .45, s["t1"], "Cap", rf"{{\pos(540,1010)\fs74{pop_in}}}FOR THE NEXT ONE!", 4)
    path.write_text(head + "\n".join(ev) + "\n", encoding="utf-8")


def effects(tl, n, folder):
    x = Fx(n, folder)
    for i, s in enumerate(tl["shots"]):
        t, d, e = s["t0"], s["t1"] - s["t0"], s["effect"]
        if i: x.put(whoosh(x, .3), t - .12, .3)
        if e == "punch": x.put(slide(200, 90, .3), t + d * .4, .5); x.put(knock(x, 90), t + d * .4, 1)
        if e == "zoom_in": x.put(slide(180, 420, max(.5, d - .3)), t + .1, .1)
        if e == "shake": x.put(puff(x, .7), t, .8); x.put(knock(x, 80), t, 1)
        if e == "slow": x.put(slide(420, 130, .7), t, .3)
        if e == "freeze": x.put(knock(x, 300), t + d * .6, .8); x.put(bells(x, [96, 91, 84], .09), t + d * .6, .5)
        if e == "flash": x.put(whoosh(x, .4), t, .5); x.put(pop(700), t, .5)
        if e == "bw": x.put(slide(330, 160, .9), t + .1, .25)
        if s.get("word"): x.put(pop(380, .12), t + .3, .8)
        if s.get("outro"): x.put(knock(x, 120), t + .1, .8); x.put(bells(x, [96, 100, 103], .09), t + .15, .8)
    return x.bus


def film(ep, folder, c):
    """Returns (video, seconds)."""
    src = c.sub("recordings") / ep["recording"]
    if not src.exists(): raise RuntimeError(f"The recording {src} is missing")
    length, w, h, has_sound = probe(src); ep = json.loads(json.dumps(ep)); last = ep["shots"][-1]
    ep["shots"].append({"at": last["at"], "dur": 2.5, "view": "full", "focus": last["focus"], "effect": "none", "outro": True, "say": [{"voice": "narrator", "text": CARD}]})
    v = dict(VOICES)
    if c.narrator: v["narrator"] = (c.narrator, 0, 1.1)
    timeline.speak(ep, folder / "voices", v); tl = timeline.compile_episode(ep); tl["fps"] = 30; (folder / "timeline.json").write_text(json.dumps(tl, indent=1, ensure_ascii=False), encoding="utf-8")
    parts, bed = [], np.zeros((int(tl["duration"] * SR), 2))
    for i, s in enumerate(tl["shots"]):
        d = s["t1"] - s["t0"]; need = d * use(s); a = max(0, min(s["at"], length - need - .1)); out = folder / f"part{i}.mp4"
        if s.get("outro"): ff("-sseof", "-0.2", "-i", folder / f"part{i - 1}.mp4", "-filter_complex", f"[0:v]tpad=stop_mode=clone:stop_duration={d:.3f},boxblur=22:2,eq=brightness=-.16,trim=duration={d:.4f},setpts=PTS-STARTPTS,format=yuv420p[v]", "-map", "[v]", "-r", 30, *X264, "-an", out)
        else:
            ff("-ss", f"{a:.3f}", "-t", f"{need + .2:.3f}", "-i", src, "-filter_complex", shot_filter(s, d, w, h), "-map", "[v]", "-r", 30, *X264, "-an", out)
            if c.game_sound and has_sound and s["effect"] not in ("slow", "freeze"):
                ff("-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", src, "-vn", "-ac", 2, "-ar", SR, folder / "bed.wav"); g = sf.read(folder / "bed.wav", always_2d=True)[0]; k = int(s["t0"] * SR); g = g[:len(bed) - k]; bed[k:k + len(g)] += g * c.game_sound
        s["used"] = None if s.get("outro") else [round(a, 2), round(a + need, 2)]; parts.append(out)
    (folder / "timeline.json").write_text(json.dumps(tl, indent=1, ensure_ascii=False), encoding="utf-8")
    sound.make_sound(tl, ep["title"], folder, effects, bed=bed if c.game_sound else None, lead_with=[80, 81, 11, 73], comp_with=[28, 4, 45, 24])
    (folder / "parts.txt").write_text("\n".join(f"file '{p.name}'" for p in parts), encoding="utf-8"); captions(tl, folder / "captions.ass"); shutil.copy(FONT, folder / FONT.name)
    ff("-f", "concat", "-safe", 0, "-i", "parts.txt", "-i", "mix.wav", "-vf", "ass=captions.ass:fontsdir=.", "-map", "0:v", "-map", "1:a", *X264, "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", "video.mp4", cwd=folder)
    for x in [*parts, folder / FONT.name, folder / "parts.txt", folder / "bed.wav"]: x.unlink(missing_ok=True)
    return folder / "video.mp4", tl["duration"]


def filmed(c, ep, folder):
    """Remembers which seconds were used, so no video repeats them."""
    f = c.state / "footage.json"; d = load(f, {}); d.setdefault(ep["recording"], []).extend(s["used"] for s in load(folder / "timeline.json")["shots"] if s.get("used")); save(f, d)


REVIEW = """This is a gameplay Short: real game footage with a voice, captions and effects. The last frame is the standard closing card with a subscribe sign.
Fail it only for a real problem: the spoken lines clearly don't match the pictures, the action is cut off in several frames, captions can't be read, mostly menus or loading screens, another player's name or chat is featured, a real person's face appears, or anything unkind or unsuitable for a 10-year-old."""
FREEZE = 3.5


def doctor(line):
    from core.tools import FFMPEG
    import subprocess
    line("Gameplay: caption support in FFmpeg", " ass " in subprocess.run([FFMPEG, "-hide_banner", "-filters"], capture_output=True, text=True).stdout, "install FFmpeg from ffmpeg.org")
