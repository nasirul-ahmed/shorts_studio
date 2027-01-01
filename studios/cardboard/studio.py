"""Cardboard stop-motion cartoons, drawn by engine/ in Chrome."""
import json
import os
import shutil
import subprocess

from core import config as C
from core import sound, timeline
from core.tools import NODE, X264, ff
from studios.cardboard.effects import effects
from studios.cardboard.workshop import script as W, sounds

HERE = C.BASE / "studios" / "cardboard"
OUTRO, OUTRO2 = HERE / "outro.mp4", W.HERE / "outro.mp4"

# Two looks. "look": "handmade" in a script (or look = "handmade" in channel.toml, for new scripts) uses workshop/. Without it, the first engine in engine/ films it.
handmade = lambda ep: ep.get("look") == "handmade"
new_look = lambda c: getattr(c, "look", "") == "handmade"

# Names must match engine/player.js
SETS = {"garden": "sunny garden with fence, flowers, tree", "factory": "pink candy factory with chocolate waterfalls",
        "conveyor": "riding a moving conveyor belt through the factory", "meadow": "pink candy meadow with a big rainbow",
        "cakeSet": "party place with bunting and pastel rays", "snow": "snowy hills and pine trees", "beach": "sandy beach, waves, palm trees",
        "space": "purple moon with planets and stars", "underwater": "sea floor with fish, seaweed and bubbles"}
CAST = {"boy": "curious little boy, the hero", "dragon": "tiny chocolate dragon, his best friend", "bunny": "pink", "bear": "orange", "cat": "purple",
        "chick": "yellow", "elephant": "small, blue", "frog": "green"}
DO = ["idle", "cheer", "wave", "point", "walk", "run", "jump", "dance", "spin", "look_around", "think", "shiver", "laugh", "sleep", "cry", "fly",
      "eat_lollipop", "sneeze", "hiccup"]
MOODS = ["happy", "amazed", "laughing", "puzzled", "sleepy", "sad", "surprised", "proud"]
LOOKS = ["camera", "up", "down", "left", "right", "up_left", "up_right", "down_left", "down_right"]
ENTERS = ["none", "pop_up", "drop_in", "zoom_in", "walk_in", "run_in", "fly_in"]
EXITS = ["none", "run_out", "fly_out"]
PROPS = {"golden_box": "treasure box, can open", "gift": "present, can open", "egg": "big spotted egg, can open", "cake": "huge rainbow cake behind everyone, can open",
         "balloon": "red balloon on a string", "star": "smiling star", "lollipop": "giant lollipop", "ice_cream": "smiling ice cream", "snowman": "snowman", "rocket": "toy rocket"}
CAN_OPEN = {"golden_box", "gift", "egg", "cake"}
PROP_DO = ["still", "shake", "bounce", "spin", "open", "fly_up", "grow", "float"]
FX = ["rays", "sparkles", "candy_fountain", "candy_rain", "confetti", "snowfall", "hearts", "bubbles", "splash"]
CAMERAS = ["push_in", "pull_out", "hold", "sway", "crane_down", "close_up"]
VOICES = {"narrator": ("af_bella", 1.2, 1.0), "boy": ("af_sky", 4, 1.0), "dragon": ("am_puck", 5, 1.05), "bunny": ("af_nicole", 5, 1.1), "bear": ("am_michael", 2, 1.0),
          "cat": ("bf_emma", 4, 1.0), "chick": ("af_sky", 7, 1.1), "elephant": ("am_adam", 3, .95), "frog": ("am_puck", 2, 1.1)}      # voice, semitones up, speed
VOICES.update(W.VOICES)        # validate() keeps the new characters out of first-engine scripts


def prepare(c):
    return {}


def short_list(c):
    if new_look(c): w = W.WORDS; return "\n".join(f"{a}: {', '.join(w[b])}" for a, b in (("places", "places"), ("characters", "cast"), ("objects", "things"), ("actions", "do")))
    return f"places: {', '.join(SETS)}\ncharacters: {', '.join(CAST)}\nobjects: {', '.join(PROPS)}"


def describe(c, ctx):
    return W.describe() if new_look(c) else first_words()


def first_words():
    rows = lambda m: "\n".join(f"  {k}: {v}" for k, v in m.items())
    return f"""set (place):
{rows(SETS)}
who (character, 1-4 in a shot; most stories need the boy and the dragon):
{rows(CAST)}
what (prop):
{rows(PROPS)}
do: {', '.join(DO)}
mood: {', '.join(MOODS)}
look: {', '.join(LOOKS)}
enter: {', '.join(ENTERS)}    exit: {', '.join(EXITS)}
prop do: {', '.join(PROP_DO)}
fx (0-2 in a shot): {', '.join(FX)}
camera: {', '.join(CAMERAS)}   (close_up needs "focus": a character)
voice: narrator, or a character who is in the shot
wipe: true hides a change of place behind candies, once or twice in an episode
At most 4 characters and props together in a shot."""


def example(c=None):
    return ((W.HERE if c and new_look(c) else HERE) / "example.json").read_text("utf-8")


def rules(ep, c, ctx):
    """What the script check has to know: (how pictures work, what can be filmed), for the look this script uses."""
    return (W.MATCH, W.describe()) if handmade(ep) else (MATCH, first_words())


def review(ep):
    return W.REVIEW if handmade(ep) else REVIEW


def validate(ep, c, ctx):
    if c and new_look(c) and "look" not in ep: ep["look"] = "handmade"
    if ep.get("look", "first") not in ("first", "handmade"): return [f"unknown look {ep['look']!r}: use handmade, or leave it out"]
    if handmade(ep): return W.validate(ep)
    bad = []
    for i, s in enumerate(ep["shots"], 1):
        w = f"shot {i}: "; s["props"], s["fx"], s["cast"] = s.get("props") or [], s.get("fx") or [], s.get("cast") or []; s.setdefault("camera", "hold")
        need = lambda ok, msg: ok or bad.append(w + msg)
        need(s.get("set") in SETS, f"unknown set {s.get('set')!r}"); need(s["camera"] in CAMERAS, f"unknown camera {s['camera']!r}"); need(not s.get("subscribe") and not s.get("outro"), "leave out subscribe and outro")
        need(1 <= len(s["cast"]) <= 4, "needs 1-4 characters"); need(len(s["cast"]) + len([p for p in s["props"] if p.get("what") != "cake"]) <= 4, "too crowded, 4 characters and props at most")
        need(len({x.get("who") for x in s["cast"]}) == len(s["cast"]), "the same character appears twice"); need(len({p.get("what") for p in s["props"]}) == len(s["props"]), "the same prop appears twice")
        for x in s["cast"]:
            need(x.get("who") in CAST, f"unknown character {x.get('who')!r}")
            for k, ok, d in (("do", DO, "idle"), ("mood", MOODS, "happy"), ("look", LOOKS, "camera"), ("enter", ENTERS, "none"), ("exit", EXITS, "none")): need(x.setdefault(k, d) in ok, f"unknown {k} {x[k]!r}")
        for p in s["props"]:
            need(p.get("what") in PROPS, f"unknown prop {p.get('what')!r}"); need(p.setdefault("do", "still") in PROP_DO, f"unknown prop action {p['do']!r}"); need(p.setdefault("enter", "none") in ENTERS, f"unknown prop enter {p['enter']!r}")
            need(p["do"] != "open" or p.get("what") in CAN_OPEN, f"{p.get('what')} can't open")
        for f in s["fx"]: need(f in FX, f"unknown fx {f!r}")
        here = {x.get("who") for x in s["cast"]}
        for q in s["say"]: need(q.get("voice") == "narrator" or q.get("voice") in here, f"{q.get('voice')} speaks but isn't in the shot")
    return bad


def word_at(s):
    if any(p.get("do") == "build" for p in s.get("props") or []): return .74        # "TA-DA!" comes when the thing is finished
    return .55 if any(x.get("do") == "sneeze" for x in [*(s.get("cast") or []), *(s.get("props") or [])]) else None


def score(ep, folder, c):
    """Voices, timing, music and effects. Returns the timeline."""
    v = W.voices(ep, VOICES)
    if c and c.narrator: v["narrator"] = (c.narrator, 0, 1.0)
    timeline.speak(ep, folder / "voices", v); tl = timeline.compile_episode(ep, word_at); tl["fps"] = 15       # the hand-animated look; the file itself is 30 fps
    if handmade(ep): tl.update(fps=24, look="handmade", cast=ep.get("cast") or {})      # 24 pictures a second, taken on twos
    (folder / "timeline.json").write_text(json.dumps(tl, indent=1, ensure_ascii=False), encoding="utf-8"); sound.make_sound(tl, ep["title"], folder, sounds.effects if handmade(ep) else effects); return tl


def draw(folder, look=None):
    if look == "handmade": return W.draw(folder / "timeline.json", folder / "silent.mp4", "--workers", C.RENDER_WORKERS)
    env = dict(os.environ); silent = folder / "silent.mp4"
    subprocess.run([NODE, str(HERE / "engine" / "render.mjs"), str(folder / "timeline.json"), str(silent), "--workers", C.RENDER_WORKERS], check=True, env=env); return silent


def film(ep, folder, c):
    """Returns (video, seconds)."""
    if c and new_look(c) and "look" not in ep: ep["look"] = "handmade"
    tl = score(ep, folder, c); silent, out = draw(folder, ep.get("look")), folder / "video.mp4"; end = OUTRO2 if handmade(ep) else OUTRO
    if not end.exists(): make_outro(ep.get("look"))
    ff("-i", silent, "-i", folder / "mix.wav", "-i", end, "-filter_complex", "[0:v]setsar=1[a];[2:v]setsar=1[b];[a][b]concat=n=2:v=1:a=0[v];[1:a]aformat=sample_rates=48000:channel_layouts=stereo[c];[2:a]aformat=sample_rates=48000:channel_layouts=stereo[d];[c][d]concat=n=2:v=0:a=1[s]",
       "-map", "[v]", "-map", "[s]", *X264, "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out)
    from core.tools import probe
    shutil.rmtree(folder / "render", ignore_errors=True); return out, tl["duration"] + probe(end)[0]


def make_outro(look=None):
    """Films outro.json once; every episode reuses the result."""
    tmp = C.STATE / "outro"; shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir()
    ep = json.loads((HERE / "outro.json").read_text("utf-8")) | ({"look": look} if look else {}); out = OUTRO2 if look == "handmade" else OUTRO; score(ep, tmp, None)
    ff("-i", draw(tmp, look), "-i", tmp / "mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", out); shutil.rmtree(tmp, ignore_errors=True); return out


def look(c, d, at=None):
    """Test pictures of a handmade script, before filming: a contact sheet in the script's folder. Records the voices only when the words changed."""
    f = d / "scenes.json"; ep = json.loads(f.read_text("utf-8")); tmp = d / "look"; tmp.mkdir(exist_ok=True); from core import story
    bad = story.problems(ep, story.recipe(c.recipe), __import__("sys").modules[__name__], c, {})
    if not handmade(ep): print("Test pictures are for the handmade look. Add \"look\": \"handmade\" to scenes.json."); return 1
    for b in bad: print("fix:", b)
    if W.validate(ep): return 1
    said = json.dumps([[s["dur"], s.get("word"), s["say"]] for s in ep["shots"]] + [ep.get("cast")], ensure_ascii=False); old = tmp / "said.txt"; v = W.voices(ep, VOICES)
    if not old.exists() or old.read_text("utf-8") != said: timeline.speak(ep, tmp / "voices", v); (tmp / "voices.json").write_text(json.dumps([s["say"] for s in ep["shots"]], ensure_ascii=False), encoding="utf-8"); old.write_text(said, encoding="utf-8")
    for s, q in zip(ep["shots"], json.loads((tmp / "voices.json").read_text("utf-8"))): s["say"] = q
    tl = timeline.compile_episode(ep, word_at); tl.update(fps=24, look="handmade", cast=ep.get("cast") or {}); (tmp / "timeline.json").write_text(json.dumps(tl, ensure_ascii=False), encoding="utf-8")
    ts = at.split(",") if at else [f"{s['t0'] + (s['t1'] - s['t0']) * .62:.2f}" for s in tl["shots"]]; [x.unlink() for x in tmp.glob("*.jpg")]; W.draw(tmp / "timeline.json", tmp, "--stills", ",".join(ts)); shutil.rmtree(tmp / "render", ignore_errors=True)
    for i, t in enumerate(ts): (tmp / f"{t}.jpg").rename(tmp / f"p{i:03d}.jpg")
    cols = min(5, len(ts)); ff("-i", tmp / "p%03d.jpg", "-vf", f"scale=400:-1,tile={cols}x{-(-len(ts) // cols)}", "-frames:v", 1, d / "look.jpg"); print(f"{tl['duration'] + 5:g} seconds with the ending. Pictures: {d / 'look.jpg'}"); return 0


def filmed(c, ep, ctx=None):
    pass


REVIEW = """This is a cardboard stop-motion Short for children aged 3-7. The last few frames are the standard closing card with a subscribe sign; judge the story before it.
Fail it only for a real problem: a main character's face hidden or cut off in several frames, unreadable captions, an empty picture, a story that makes no sense, or anything frightening, unkind, unsafe for a child to copy, or resembling a known character or brand."""
FREEZE = 1.0
MATCH = """- Each shot shows ONLY its place, characters and props. Anything else that is talked about can't be seen. The place descriptions are complete: a place has no other objects.
- In "space" the characters stand ON the moon: it is only the purple ground under them. The moon is never seen as a round thing in the sky, has no face, and can't be looked at, covered, woken or put to sleep. The planets and stars there are painted background.
- Every character always has a normal soft shadow on the ground. Shadows can't be missing, move or act.
- A prop that is "still", "bounce", "shake", "float" or "spin" stays where it is. "fly_up" leaves the picture. Two props move separately: one never rides in or on another.
- Characters can't hold, wear or carry props, but they can stand beside them. An opened prop shows no contents, unless a character or prop in the same shot pops up."""


def doctor(line):
    line("Cardboard: renderer packages", (HERE / "engine/node_modules/three").exists(), "run setup.bat"); line("Cardboard: handmade look", bool(W.WORDS) and OUTRO2.exists(), "studio outro")
