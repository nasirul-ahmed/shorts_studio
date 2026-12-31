"""Checks a screenplay (story.json) before anything slow runs: every word in it must be something the engine can do."""
import difflib
import hashlib
import json
import re
import subprocess

from core import config as C
from core.tools import NODE
from studios.blocks.autosound import MUSIC

HERE = C.BASE / "studios" / "blocks"; WORDS = HERE / "words.json"
SHOT = {"id", "dur", "say", "night", "set", "place", "time", "light", "on", "do", "camera", "weather", "music", "crowd", "card", "area", "dark", "note"}
CAST = {"kind", "look", "size", "wear", "hold", "mood", "voice", "alive", "c", "text", "label", "battery", "args", "flat", "note", "n"}
SET = {"place", "time", "options", "light", "add", "weather", "note"}
ON = {"at", "mood", "pose", "hold", "face", "wear", "size", "label", "battery"}
DO = {"who", "does", "at", "for", "to", "with", "from", "on", "thing", "mood", "text", "c", "emote", "by", "until", "speed", "slow", "catch", "fx", "note"}
SAY = {"voice", "who", "text", "speak", "off_screen", "mood", "to", "note"}
directed = lambda s: bool(s.get("set") or s.get("place"))
rows = lambda v: [] if v is None else v if isinstance(v, list) else [v]


def words():
    """What the engine can do, asked from the engine itself. It is worked out again whenever the engine changes."""
    files = sorted((HERE / "engine").rglob("*.js")); key = hashlib.sha1(b"".join(f.read_bytes().replace(b"\r\n", b"\n") for f in files)).hexdigest()
    if WORDS.exists():
        v = json.loads(WORDS.read_text("utf-8"))
        if v.get("key") == key: return v
    w = C.STATE / "words"; w.mkdir(parents=True, exist_ok=True); (w / "timeline.json").write_text('{"shots":[],"duration":1,"fps":30,"lips":{},"captions":[],"cast":{}}', "utf-8")
    if subprocess.run([NODE, str(HERE / "engine" / "render.mjs"), str(w / "timeline.json"), str(w / "none.js"), str(w / "words.json"), "--words", "1"], stdin=subprocess.DEVNULL).returncode: raise SystemExit("The engine doesn't start. The message above says why.")
    v = {"key": key, **json.loads((w / "words.json").read_text("utf-8"))}; WORDS.write_text(json.dumps(v, indent=1), "utf-8"); return v


def show(topic=None):
    v = words()
    if topic in v["places"]: p = v["places"][topic]; print(f"{topic}\n  spots: {', '.join(p['spots'])}\n  views: {', '.join(p['views'])}{chr(10) + '  has stairs: upstairs works here' if p['stairs'] else ''}"); return
    for k in ("people", "things", "big_things", "wear", "moods", "does", "effects", "weather", "emotes", "camera", "camera_moves", "times"): print(f"{k.replace('_', ' ')}\n  {', '.join(v[k])}\n")
    print(f"places\n  {', '.join(v['places'])}\n\nmusic\n  {', '.join(MUSIC)}\n\nPositions in every place\n  {', '.join(v['floor'])}\n\nThe spots of one place: studio words castle")


def check(ep, voices, code=""):
    """Every mistake at once, in plain words. code = the film's own shots.js: a place or kind made there is allowed too."""
    v, bad, cast, sets = words(), [], ep.get("cast") or {}, ep.get("sets") or {}; kinds = {*v["people"], *v["things"], *v["big_things"], *v["env"]}
    def near(x, L): m = difflib.get_close_matches(str(x), [str(q) for q in L], 3, .5); return f" Did you mean {' or '.join(m)}?" if m else ""
    def one(where, what, x, L):
        if x is not None and x not in L and not (isinstance(x, str) and x in code): bad.append(f"{where}: no {what} called '{x}'.{near(x, L)}")
    def keys(where, o, L):
        for k in o:
            if k not in L: bad.append(f"{where}: I don't know '{k}'.{near(k, L)}")
    def wear(where, w):
        for q in rows(w): one(where, "thing to wear", q.get("thing") if isinstance(q, dict) else q, v["wear"])
    kind_of = lambda k: (cast[k] if isinstance(cast.get(k), str) else (cast.get(k) or {}).get("kind")) or re.sub(r"[ _]?\d+$", "", k.split(":")[-1])
    for k, c in cast.items():
        c = {"kind": c} if isinstance(c, str) else c; keys(f"cast {k}", c, CAST); one(f"cast {k}", "person or thing", kind_of(k), kinds); one(f"cast {k}", "mood", c.get("mood"), v["moods"]); wear(f"cast {k}", c.get("wear"))
        if isinstance(c.get("voice"), str): one(f"cast {k}", "voice", c["voice"], voices)
    for k, s in sets.items():
        s = {"place": s} if isinstance(s, str) else s; keys(f"set {k}", s, SET); one(f"set {k}", "place", s.get("place"), v["places"]); one(f"set {k}", "time of day", s.get("time"), v["times"]); one(f"set {k}", "weather", s.get("weather"), [*v["weather"], "none"])
        for a in rows(s.get("add")): one(f"set {k}", "thing", a.get("thing"), kinds)
    here, last = {}, {}
    for s in ep["shots"]:
        i = f"shot {s['id']}"
        for q in s.get("say", []): keys(i, q, SAY)
        if not directed(s): continue
        keys(i, s, SHOT); one(i, "set", s.get("set"), sets); one(i, "place", s.get("place"), v["places"]); one(i, "time of day", s.get("time"), v["times"]); one(i, "weather", s.get("weather"), [*v["weather"], "none"]); one(i, "music", s.get("music"), MUSIC)
        key = (s.get("set"), s.get("place")); on = s.get("on"); on = {on: {}} if isinstance(on, str) else {k: {} for k in on} if isinstance(on, list) else on
        added = {a.get("id") for a in rows((sets.get(s.get("set")) or {}).get("add") if isinstance(sets.get(s.get("set")), dict) else None)}
        doers = [a["who"] for a in rows(s.get("do")) if a.get("who")]; talkers = [q.get("who") or q["voice"] for q in s.get("say", []) if not q.get("off_screen")]
        people = set(on) if on is not None else set(here.get(key) or [*doers, *talkers]); 
        for k, o in (on or {}).items():
            if isinstance(o, dict) and isinstance(o.get("hold"), str) and o["hold"] != "nothing": people.add(o["hold"] if o["hold"] in cast else f"{k}:{o['hold']}")
        people |= {a["thing"] for a in rows(s.get("do")) if a.get("does") in ("take", "pick_up") and a.get("thing")}
        for k in people:
            if k not in added: one(i, "person or thing", kind_of(k), kinds)
        for k, o in (on or {}).items():
            if isinstance(o, dict):
                keys(f"{i}, {k}", o, ON); one(f"{i}, {k}", "mood", o.get("mood"), v["moods"]); one(f"{i}, {k}", "pose", o.get("pose"), v["does"]); wear(f"{i}, {k}", o.get("wear")); h = o.get("hold"); h = h.get("thing") if isinstance(h, dict) else h
                if h and h != "nothing": one(f"{i}, {k}", "thing to hold", kind_of(h), kinds)
        for q in s.get("say", []): one(i, "mood", q.get("mood"), v["moods"])
        for k in talkers:
            if k not in people | added: bad.append(f"{i}: {k} talks but isn't in the shot. Add {k} to 'on', or use \"off_screen\": true")
        for a in rows(s.get("do")):
            keys(i, a, DO)
            if a.get("fx"): one(i, "effect", a["fx"], v["effects"]); continue
            k = a.get("who")
            if k not in people | added: bad.append(f"{i}: '{k}' does something but isn't in the shot. Add them to 'on'")
            one(i, "action", a.get("does"), v["does"]); one(i, "mood", a.get("mood"), v["moods"])
            if a.get("does") == "wear": one(i, "thing to wear", a.get("thing"), v["wear"])
            if a.get("does") in v["needs_other"] and not (a.get("to") or a.get("with")): bad.append(f"{i}: {k} does '{a['does']}' but with whom? Add \"to\": \"name\"")
        c = s.get("crowd")
        if isinstance(c, dict): one(i, "action", c.get("does"), v["does"]); one(i, "mood", c.get("mood"), v["moods"]); [one(i, "kind of people", q, v["people"]) for q in rows(c.get("kind"))]
        gone = {a["who"] for a in rows(s.get("do")) if a.get("does") in ("exit", "vanish")}; here[key] = people - gone
    return bad
