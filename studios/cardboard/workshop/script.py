"""The handmade look: what a script may use, and the checks before filming. The word list comes from the engine itself (words.json)."""
import json
import os
import subprocess

from core import config as C
from core.tools import NODE

HERE = C.BASE / "studios" / "cardboard" / "workshop"
WORDS = json.loads((HERE / "words.json").read_text("utf-8")) if (HERE / "words.json").exists() else {}
# voice, semitones up, speed
VOICES = {"girl": ("af_sky", 3, 1.0), "friend": ("am_puck", 4, 1.0), "mum": ("bf_emma", 0, 1.0), "dad": ("am_michael", -1, 1.0), "grandma": ("bf_isabella", -1, .94), "grandpa": ("bm_george", -1, .94), "teacher": ("af_sarah", 1, 1.0), "baker": ("am_adam", 0, 1.0),
          "puppy": ("am_puck", 6, 1.1), "mouse": ("af_sky", 8, 1.1), "fox": ("bf_emma", 3, 1.05), "penguin": ("am_michael", 5, 1.05), "lion": ("am_adam", 2, .97)}


def draw(timeline, out, *extra):
    r = subprocess.run([NODE, str(HERE / "render.mjs"), str(timeline), str(out), *map(str, extra)], env=dict(os.environ))
    if r.returncode: raise RuntimeError("The handmade engine couldn't draw this. The reason is printed above.")
    return out


def refresh(tmp):
    """Reads the word list out of the engine again, after something was added to it."""
    f = tmp / "timeline.json"; f.write_text(json.dumps({"fps": 24, "duration": 1, "shots": [{"set": "garden", "t0": 0, "t1": 1, "say": [], "cast": []}], "captions": [], "talk": []}), encoding="utf-8")
    draw(f, HERE / "words.json", "--words"); WORDS.clear(); WORDS.update(json.loads((HERE / "words.json").read_text("utf-8")))


def describe():
    w = WORDS; rows = lambda m: "\n".join(f"  {k}: {v}" for k, v in m.items()); first = lambda s: s.split(",")[0]
    return f"""set (place). "stand" are spots for at/to, "on" are spots to sit, lie or put a thing on:
{chr(10).join(f"  {k}: {v['about']}. stand: {', '.join(v['spots']) or '-'}; on: {', '.join(v['on']) or '-'}" for k, v in w['places'].items())}
Spots that work in every place: {', '.join(w['spots'])}. Or [x, z] with x -3..3 (left to right) and z -2..2 (back to front). Or the name of a character or thing, to go next to it.
who (1-5 in a shot; the boy and the dragon are the heroes of most stories):
{rows(w['cast'])}
what (things for "props" and "holds"):
{chr(10).join(f"  {k}: {v['about']}{' [can open]' if v['opens'] else ''}{'' if v['hold'] else ' [too big to hold]'}" for k, v in w['things'].items())}
For each character: who, do, mood, look (a direction, or a character or thing), at, to (walks there), face (camera, back, left, right, or a name), enter, exit, holds (a thing in the hands), take (picks up a thing in the shot), put (puts the held thing at a spot, or "down"), give (hands it to a character), emote.
"then" changes what a character does in the middle of a shot: [{{"at": 1.5, "do": "cheer", "mood": "excited"}}]. at is in seconds.
do: {', '.join(w['do'])}
mood: {', '.join(w['mood'])}
look: {', '.join(w['look'])}
emote (paper sign over the head): {', '.join(w['emote'])}
enter: {', '.join(w['enter'])}    exit: {', '.join(w['exit'])}
For each prop: what, at, do, to, enter, size (0.4-1.5), into (only with become), opened (true: it is already open).
prop do:
{rows(w['prop_do'])}
fx (0-2 in a shot): {', '.join(w['fx'])}
light: {', '.join(w['light'])}   (leave it out for the normal light of a place)
shot (what the camera is for; "focus" names the character or thing for medium, close, detail and over):
{rows(w['shot'])}
move: {', '.join(f'{k} ({v})' for k, v in w['move'].items())}
voice: narrator, or a character who is in the shot
wipe: true slides coloured paper over a change of place
A new character: "cast" at the top of the script, for example {{"zara": {{"like": "girl", "top": "#3f9fd0", "hair": "bob", "wear": ["crown"]}}}}. hair: {', '.join(w['hair'])}. wear: {', '.join(w['wear'])}."""


MATCH = """- "camera" (push_in, pull_out, hold, sway, crane_down, close_up) is an older way to write shot and move. It works, so it is never a problem.
- Paper slides over a change of place by itself.
- Each shot shows ONLY its place, characters and things. Things in "holds" are in a character's hands.
- Things stay where they are put during a shot. "build" shows a thing being put together piece by piece, "become" turns it into another thing on camera, "open" opens it. An opened thing shows no contents unless a character or thing in the same shot comes out of it.
- Characters can pick up, carry, give and put down things, sit, lie in bed, walk from place to place, and change what they do in the middle of a shot ("then").
- Characters can't get inside things, ride on them or change size."""
REVIEW = """This is a handmade cardboard stop-motion Short for children aged 3-7. Visible cardboard edges, paper pins and tape are wanted. The last frames are the standard closing card; judge the story before it.
Fail it only for a real problem: a main character's face hidden or cut off in several frames, unreadable captions, an empty picture, a story that makes no sense, or anything frightening, unkind, unsafe for a child to copy, or resembling a known character or brand."""


def validate(ep):
    bad, w = [], WORDS; own = ep.get("cast") or {}
    for k, c in own.items():
        if not isinstance(c, dict) or c.get("like", k) not in w["cast"]: bad.append(f"cast {k}: \"like\" must be one of the characters")
        elif set(c.get("wear") or []) - set(w["wear"]): bad.append(f"cast {k}: unknown wear {', '.join(set(c['wear']) - set(w['wear']))}")
        elif c.get("hair") and c["hair"] not in w["hair"]: bad.append(f"cast {k}: unknown hair {c['hair']!r}")
    people = set(w["cast"]) | set(own)
    for i, s in enumerate(ep["shots"], 1):
        s["props"], s["fx"], s["cast"] = s.get("props") or [], s.get("fx") or [], s.get("cast") or []
        def need(ok, msg): ok or bad.append(f"shot {i}: {msg}")
        if s.get("set") not in w["places"]: need(False, f"unknown set {s.get('set')!r}"); continue
        P = w["places"][s["set"]]; here = {x.get("who") for x in s["cast"]}; things = {p.get("id") or p.get("what") for p in s["props"]} | {x["holds"] for x in s["cast"] if x.get("holds")}
        spot = lambda q: isinstance(q, list) and len(q) in (2, 3) and all(isinstance(v, (int, float)) for v in q) or isinstance(q, str) and q in {*P["spots"], *P["on"], *w["spots"], *here, *things}
        need(not s.get("subscribe") and not s.get("outro"), "leave out subscribe and outro"); need("shot" not in s or s["shot"] in w["shot"], f"unknown shot {s.get('shot')!r}"); need("move" not in s or s["move"] in w["move"], f"unknown move {s.get('move')!r}"); need("camera" not in s or s["camera"] in w["camera"], f"unknown camera {s.get('camera')!r}"); need(not s.get("light") or s["light"] in w["light"], f"unknown light {s.get('light')!r}")
        need(s["cast"] or s["props"], "nobody and nothing is in the shot"); need(len(s["cast"]) <= 5, "5 characters at most"); need(len(here) == len(s["cast"]), "the same character appears twice"); need(len({p.get("id") or p.get("what") for p in s["props"]}) == len(s["props"]), "the same thing appears twice (give the second one an id)")
        need(not s.get("focus") or s["focus"] in here | things, f"focus {s.get('focus')!r} isn't in the shot"); need(s.get("shot") != "over" or len(here) > 1, "an over shot needs two characters"); need(not s.get("from") or s["from"] in here, f"from {s.get('from')!r} isn't in the shot")
        for x in s["cast"]:
            n = x.get("who"); need(n in people, f"unknown character {n!r}"); need(x.get("enter", "none") in w["enter"], f"unknown enter {x.get('enter')!r}"); need(x.get("exit", "none") in w["exit"], f"unknown exit {x.get('exit')!r}"); need(not x.get("at") or spot(x["at"]), f"{n}: unknown spot {x.get('at')!r}"); need(x.get("holds") is None or w["things"].get(x["holds"], {}).get("hold") or x["holds"] in {p.get("id") for p in s["props"]}, f"{n} can't hold {x.get('holds')!r}")
            for q in [x, *(x.get("then") or [])]:
                for k, ok in (("do", w["do"]), ("mood", w["mood"]), ("emote", w["emote"])): need(q.get(k) is None or q[k] in ok, f"{n}: unknown {k} {q.get(k)!r}")
                need(q.get("look") is None or q["look"] in w["look"] or q["look"] in here | things, f"{n}: can't look at {q.get('look')!r}"); need(not q.get("to") or spot(q["to"]), f"{n}: unknown spot {q.get('to')!r}"); need(not q.get("take") or q["take"] in things, f"{n}: {q.get('take')!r} isn't in the shot"); need(not q.get("give") or q["give"] in here, f"{n}: can't give to {q.get('give')!r}"); need(not q.get("put") or q["put"] == "down" or spot(q["put"]), f"{n}: unknown spot {q.get('put')!r}")
                need(q is x or isinstance(q.get("at"), (int, float)), f"{n}: every \"then\" needs \"at\" in seconds"); need(q.get("face") is None or isinstance(q["face"], (int, float)) or q["face"] in {"camera", "back", "left", "right", *here, *things}, f"{n}: unknown face {q.get('face')!r}")
        for p in s["props"]:
            n = p.get("what"); need(n in w["things"], f"unknown thing {n!r}"); need(p.get("do", "still") in w["prop_do"], f"{n}: unknown do {p.get('do')!r}"); need(p.get("enter", "none") in w["enter"], f"{n}: unknown enter {p.get('enter')!r}"); need(p.get("do") not in ("open", "close") or w["things"].get(n, {}).get("opens"), f"{n} can't open"); need(p.get("do") != "become" or p.get("into") in w["things"], f"{n}: become needs \"into\" with a known thing")
            for k in ("at", "to"): need(not p.get(k) or spot(p[k]), f"{n}: unknown spot {p.get(k)!r}")
        for f in s["fx"]: need(f in w["fx"], f"unknown fx {f!r}")
        for q in s["say"]: need(q.get("voice") == "narrator" or q.get("voice") in here, f"{q.get('voice')} speaks but isn't in the shot")
    return bad


def voices(ep, base):
    """Everybody's voice, with the film's own characters."""
    v = {**base, **VOICES}
    for k, c in (ep.get("cast") or {}).items(): v[k] = tuple(c["voice"]) if isinstance(c.get("voice"), list) else v.get(c.get("like", k), v["boy"])
    return v
