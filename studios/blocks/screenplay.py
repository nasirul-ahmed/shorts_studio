"""Checks a screenplay (story.json) before anything slow runs: every word in it must be something the engine can do."""
import difflib
import hashlib
import json
import re
import subprocess

from core import config as C
from core.tools import NODE
from studios.blocks.soundtrack import CUTS, FEAR, KINDS as MUSIC, NOT, RUN, chase

HERE = C.BASE / "studios" / "blocks"; WORDS = HERE / "words.json"
SHOT = {"id", "dur", "say", "night", "set", "place", "time", "light", "on", "do", "camera", "weather", "music", "crowd", "card", "area", "dark", "transition", "note"}
CAST = {"kind", "look", "size", "wear", "hold", "mood", "voice", "alive", "c", "text", "label", "battery", "args", "flat", "note", "n", "name", "outfit"}
SET = {"place", "time", "options", "light", "add", "weather", "note"}
ON = {"at", "mood", "pose", "hold", "face", "wear", "outfit", "size", "label", "battery"}
OUTFIT = {"top", "pants", "shoes", "sole", "hood", "jacket", "stripe", "suit", "pack", "off", "trim", "strap", "chain", "patch", "nameC", "art", "accent", "collar", "collarC", "bib", "bibC", "belt", "sash", "skirt", "skirtC", "robe", "robeC", "cape", "fur", "kerchief", "pin", "beads", "sleeve", "cuff", "vest", "long", "gloves", "band", "watch", "epaulet", "pad", "shorts", "sock", "side", "knee", "rolled", "boots", "toe", "lace", "hem", "hat", "hatC", "hatT"}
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


def name_of(k, c=None):
    """The name on somebody's clothes. The same rule as Dir.nameOf in 1_cast.js."""
    c = c if isinstance(c, dict) else {}; n = c.get("name")
    if n is False or n == "": return None
    return str(n).upper() if n else None if re.search(r"[#:]", k) or re.fullmatch(r"(person|child|extra)[ _]?\d*", k) else k.replace("_", " ").upper()


def identity(v, k):
    """Everything that makes one character look the same in every shot."""
    p = v["looks"][k]; get = lambda *q: {x: p[x] for x in q if p.get(x)}; line = lambda t, d: print(f"  {t:9} {', '.join(f'{a} {b}' if b not in (1, True) else a for a, b in d.items())}") if d else None
    voices = json.loads((HERE / "voices.json").read_text("utf-8")); print(f"{k}\n  name      {name_of(k)} on the clothes"); face = {"style", "hair", "shine", "streak", "tip", "tie", "pencil", "beard", "stache", "beardC"}, {"skin", "eyes", "iris", "iris2", "eyeC", "browC", "square", "ears"}, {"glasses", "round", "phones", "mic", "hoops", "clip", "headband", "antenna", "stalk", "hat", "hatC", "hatT", "cap", "crown"}, {"head", "broad"}, {"print", "nameC", "patch", "nameBox"}
    for t, keys_ in zip(("hair", "face", "on head", "body", "lettering"), face): line(t, get(*[x for x in p if x in keys_]))
    if p.get("f"): line("features", {a: b for a, b in p["f"].items()})
    line("clothes", get(*[x for x in p if x != "f" and not any(x in q for q in face)]))
    print(f"  {'voice':9} {k if k in voices else 'none of its own: give one in the cast'}\n\nSee it: studio characters {k}")


def show(topic=None):
    v = words()
    if topic in v["looks"]: identity(v, topic); return
    if topic in v["places"]: p = v["places"][topic]; print(f"{topic}\n  spots: {', '.join(p['spots'])}\n  views: {', '.join(p['views'])}{chr(10) + '  has stairs: upstairs works here' if p['stairs'] else ''}"); return
    for k in ("people", "things", "big_things", "wear", "outfits", "moods", "does", "effects", "weather", "emotes", "camera", "camera_moves", "times"): print(f"{k.replace('_', ' ')}\n  {', '.join(v[k])}\n")
    print(f"places\n  {', '.join(v['places'])}\n\nmusic\n  {', '.join(MUSIC)}\n\ntransition\n  {', '.join(CUTS)}\n\nPositions in every place\n  {', '.join(v['floor'])}\n\nThe spots of one place: studio words castle\nHow one person looks: studio words kai")


# words people use for a feeling the engine knows by another name
SAME = {"frightened": "scared", "afraid": "scared", "fearful": "scared", "horrified": "terrified", "petrified": "terrified", "panicking": "panicked", "panic": "panicked", "anxious": "nervous", "amazed": "surprised", "astonished": "surprised", "stunned": "shocked", "joyful": "happy", "cheerful": "happy", "thrilled": "excited", "mad": "angry", "annoyed": "angry", "enraged": "furious", "upset": "sad", "heartbroken": "crying", "calm": "neutral", "serious": "determined", "focused": "determined", "sneaky": "mischievous", "cheeky": "mischievous", "playful": "mischievous", "puzzled": "confused", "curious": "confused", "suspicious": "confused", "ashamed": "embarrassed", "loving": "love", "exhausted": "tired", "confident": "proud", "menacing": "evil", "grossed_out": "disgusted"}


def same(ep):
    """Feelings with another name become the engine's word, so a small difference never stops a film."""
    fix = lambda o: o.__setitem__("mood", SAME[o["mood"]]) if isinstance(o, dict) and o.get("mood") in SAME else None
    for c in (ep.get("cast") or {}).values(): fix(c)
    for s in ep.get("shots", []):
        on = s.get("on")
        for o in [*(on.values() if isinstance(on, dict) else []), *s.get("say", []), *rows(s.get("do")), s.get("crowd")]: fix(o)
    return ep


def continuity(ep):
    """What changes during a cut although nobody did it: places, people, things, time of day."""
    out, shots, sets = [], [s for s in ep.get("shots", []) if directed(s)], ep.get("sets") or {}
    where = lambda s: (s.get("set"), s.get("place")); who = lambda s: {k: (v if isinstance(v, dict) else {"at": v}) for k, v in s["on"].items()} if isinstance(s.get("on"), dict) else {}
    sky = lambda s: [s.get(k) or ((sets.get(s.get("set")) or {}).get(k) if isinstance(sets.get(s.get("set")), dict) else None) for k in ("time", "weather")]
    v, cast = words(), ep.get("cast") or {}; kind = lambda k: cast[k] if isinstance(cast.get(k), str) else (cast.get(k) or {}).get("kind") or re.sub(r"[ _]?\d+$", "", k); alive = lambda k: kind(k) in v["people"]
    small = ("close", "face"); tight = lambda s: isinstance(s.get("camera"), str) and s["camera"].split()[:1] and s["camera"].split()[0] in small
    for n, s in enumerate(shots):
        i, now, do = f"shot {s['id']}", who(s), rows(s.get("do")); before = next((p for p in shots[:n][::-1] if len(who(p)) > 1 or not tight(p)), None) if n else None
        if chase(s) and n + 1 < len(shots) and where(shots[n + 1]) == where(s) and any(a.get("does") == "chase" for a in do) and not any(a.get("to") == "door" for a in do): out.append(f"{i}: people run for their lives, but the next shot is in the same place, so they can't get away. Let the next shot be in another place, such as a hallway")
        if not before or where(before) != where(s): continue
        if sky(before) != sky(s) and not s.get("card") and s.get("transition") not in ("fade", "iris"): out.append(f"{i}: the time of day or the weather changes during a cut in the same place. If time has passed, add a fade as transition")
        left = {a.get("who") for a in rows(before.get("do")) if a.get("does") in ("exit", "vanish")}; gone = [k for k in who(before) if k not in now and k not in left and alive(k)]; after = who(shots[n + 1]) if n + 1 < len(shots) and where(shots[n + 1]) == where(s) else {}
        whole = isinstance(s.get("camera"), str) and s["camera"].split()[:1] and s["camera"].split()[0] in ("wide", "full"); blink = [k for k in gone if whole or k in after and sum(map(alive, now)) > 1]      # leaving somebody out of a close picture is normal
        if blink: out.append(f"{i}: {' and '.join(blink)} stood here in shot {before['id']} and is missing now. Keep them in \"on\", or let them exit first")
    return out


def advise(ep):
    """Things the engine can film but that won't look good. Not mistakes: `studio fix` gives this list to the AI, and `look` prints it."""
    out, still, held, last = [], 0, {}, {}; shots = [s for s in ep.get("shots", []) if directed(s)]; total = sum(float(s.get("dur", 4)) for s in ep.get("shots", []))
    if total > 175: out.append(f"the shots add up to {total:g} seconds. 175 is the most, because the ending adds 4.5 and a Short can be 3 minutes")
    if len(shots) > 4 and len({s.get("dur") for s in shots}) == 1: out.append(f"every shot is {shots[0].get('dur')} seconds. Make fast moments shorter (2.5-3) and big moments longer")
    for s in shots:
        i, on, do = f"shot {s['id']}", s.get("on") if isinstance(s.get("on"), dict) else {}, rows(s.get("do")); moves = {a.get("who") for a in do if a.get("does")}; words_ = sum(len(q["text"].split()) for q in s.get("say", []))
        for q in s.get("say", []):
            if not q.get("off_screen") and RUN.search(q["text"]) and not NOT.search(q["text"]) and not any(a.get("does") in ("run", "chase", "exit") for a in do): out.append(f"{i}: somebody says \"{q['text']}\" but nobody runs. Add a run for each person, with \"to\"")
        for a in do:
            if a.get("does") in ("run", "walk", "sneak") and a.get("to") is None and not chase(s): out.append(f"{i}: {a.get('who')} does '{a['does']}' but where to? Add \"to\"")
            if a.get("does") == "chase" and not any(b.get("who") == (a.get("to") or a.get("with")) and b.get("does") in ("run", "exit") for b in do): out.append(f"{i}: {a.get('who')} chases {a.get('to') or a.get('with')}, who doesn't run. Add a run for them")
        here = {k: tuple(v["at"]) for k, v in on.items() if isinstance(v, dict) and isinstance(v.get("at"), list)}; still = still + 1 if here and all(last.get(k) is not None and abs(last[k][0] - p[0]) < .35 and abs(last[k][1] - p[1]) < .6 for k, p in here.items() if k in last) and set(here) & set(last) and not moves else 0
        if still == 3: out.append(f"{i}: for four shots everybody has stood in the same places and done nothing. Move somebody, or use another part of the place")
        last = {**last, **here}
        for k, v in on.items():
            if isinstance(v, dict) and "hold" in v: held[k] = [v["hold"], 0] if v["hold"] not in (None, "nothing") else None
            elif held.get(k):
                held[k][1] += 1
                if held[k][1] == 2: out.append(f"{i}: {k} still holds the {held[k][0]}. If it isn't needed any more, add \"hold\": null")
        for a in do:
            if a.get("does") in ("give", "drop", "put_down", "throw"): held[a.get("who")] = None
        if words_ and float(s.get("dur", 4)) - words_ * .38 > 2.2: out.append(f"{i}: about {float(s['dur']) - words_ * .38:.0f} silent seconds. Make it shorter, or add an action after the line")
    return out + continuity(ep)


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
    def outfit(where, o):
        if isinstance(o, dict): keys(f"{where}, outfit", o, OUTFIT)
        else: one(where, "outfit", o, v["outfits"])
    names = {name_of(k): k for k in {*cast, *(k for s in ep["shots"] if isinstance(s.get("on"), (dict, list)) for k in s["on"])} if not (isinstance(cast.get(k), dict) and cast[k].get("name"))}
    kind_of = lambda k: (cast[k] if isinstance(cast.get(k), str) else (cast.get(k) or {}).get("kind")) or re.sub(r"[ _]?\d+$", "", k.split(":")[-1])
    for k, c in cast.items():
        c = {"kind": c} if isinstance(c, str) else c; keys(f"cast {k}", c, CAST); one(f"cast {k}", "person or thing", kind_of(k), kinds); one(f"cast {k}", "mood", c.get("mood"), v["moods"]); wear(f"cast {k}", c.get("wear"))
        outfit(f"cast {k}", c.get("outfit"))
        if c.get("name"):
            n = name_of(k, c)
            if kind_of(k) not in v["people"] or c.get("alive"): bad.append(f"cast {k}: only people and animals can wear a name")
            if not re.fullmatch(r"[A-Z0-9 .'&!-]{1,14}", n): bad.append(f"cast {k}: the name '{n}' can't be printed. Use at most 14 letters, numbers and spaces")
            if n in names: bad.append(f"cast {k}: {names[n]} already wears the name '{n}'")
            names[n] = k
        if isinstance(c.get("voice"), str): one(f"cast {k}", "voice", c["voice"], voices)
    for k, s in sets.items():
        s = {"place": s} if isinstance(s, str) else s; keys(f"set {k}", s, SET); one(f"set {k}", "place", s.get("place"), v["places"]); one(f"set {k}", "time of day", s.get("time"), v["times"]); one(f"set {k}", "weather", s.get("weather"), [*v["weather"], "none"])
        for a in rows(s.get("add")): one(f"set {k}", "thing", a.get("thing"), kinds)
    here, last = {}, {}
    for s in ep["shots"]:
        i = f"shot {s['id']}"
        for q in s.get("say", []): keys(i, q, SAY)
        if not directed(s): continue
        keys(i, s, SHOT); one(i, "set", s.get("set"), sets); one(i, "place", s.get("place"), v["places"]); one(i, "time of day", s.get("time"), v["times"]); one(i, "weather", s.get("weather"), [*v["weather"], "none"]); one(i, "music", s.get("music"), MUSIC); one(i, "transition", s.get("transition"), CUTS)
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
                keys(f"{i}, {k}", o, ON); one(f"{i}, {k}", "mood", o.get("mood"), v["moods"]); one(f"{i}, {k}", "pose", o.get("pose"), v["does"]); wear(f"{i}, {k}", o.get("wear")); outfit(f"{i}, {k}", o.get("outfit")); h = o.get("hold"); h = h.get("thing") if isinstance(h, dict) else h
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
