"""studio fix: an AI reads a finished story.json against what the engine really can do, and repairs the directing.
The words people say never change, and neither do the people or the order. That is checked here by the program, not left to the AI.
The AI is Claude (Claude Code or an API key) or a model on this PC through Ollama."""
import json
import re
import shutil
import urllib.request

from core import config as C
from studios.blocks import film as F
from studios.blocks.screenplay import advise, check, directed, rows, same, words

KEEP = ("who", "voice", "text", "off_screen")


def provider(want=None):
    """Which AI: what was asked for, else the one from .env, else Claude, else Ollama. Gives (name, problem)."""
    def claude(): return None if shutil.which("claude") else "Claude Code isn't installed on this PC"
    def api(): return None if C.env("ANTHROPIC_API_KEY") else "there is no ANTHROPIC_API_KEY in .env"
    def ollama():
        try: have = [m["name"] for m in json.load(urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=3))["models"]]
        except Exception: return "Ollama isn't running. Install it from ollama.com and start it"
        if C.OLLAMA_MODEL in have or f"{C.OLLAMA_MODEL}:latest" in have: return None
        q = next((m for m in have if "qwen" in m.lower()), None)
        if q: C.OLLAMA_MODEL = q; return None
        return f"Ollama has no model '{C.OLLAMA_MODEL}'. Run: ollama pull {C.OLLAMA_MODEL}"
    able = {"claude_cli": claude, "anthropic": api, "ollama": ollama}
    if want in ("ollama", "anthropic"): return want, able[want]()
    if want == "claude":
        p = claude(); return ("anthropic", None) if p and not api() else ("claude_cli", p)
    order = [C.LLM, *(k for k in able if k != C.LLM)]; why = []
    for k in order:
        p = able[k]()
        if not p: return k, None
        why.append(p)
    return None, "; ".join(why)


def spoken(ep): return [[q.get(k) for k in KEEP] for s in ep.get("shots", []) for q in s.get("say", [])]


def moved(old, new):
    """What the AI was not allowed to change."""
    bad = []
    if not isinstance(new.get("shots"), list) or not new["shots"]: return ["there are no shots"]
    a, b = spoken(old), spoken(new)
    if a != b:
        n = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b))); bad.append(f"the spoken lines changed at line {n + 1}. It must be exactly: {a[n] if n < len(a) else 'no more lines'}. Keep every line, its words, its speaker and the order")
    who = lambda ep: {k for s in ep["shots"] for k in (s["on"] if isinstance(s.get("on"), (dict, list)) else rows(s.get("on")))}
    lost = who(old) - who(new)
    if lost: bad.append(f"{', '.join(sorted(lost))} disappeared from the story")
    for k in (old.get("cast") or {}):
        if k not in (new.get("cast") or {}): bad.append(f"cast: {k} is missing")
    if new.get("style") != old.get("style"): bad.append("\"style\" must stay the same")
    return bad


def notes(c, film, ep):
    """What the engine itself says about the story: people hidden, inside each other, no free way. Nothing is drawn, so it takes seconds."""
    d, w = F.folders(c, film); work = w / "fix"; work.mkdir(exist_ok=True); from core import timeline as TL
    from studios.blocks.soundtrack import direct
    ep = same(json.loads(json.dumps(ep)))
    for s in ep["shots"]:
        for q in s.setdefault("say", []): q.setdefault("voice", q.get("who")); q["file"], q["len"] = "", max(.6, len(q["text"].split()) * .38)
    tl = TL.compile_episode(ep); tl.update(fps=30, style=ep.get("style"), ending=False, cast=ep.get("cast") or {}, sets=ep.get("sets") or {}, lips={}); direct(tl); (work / "timeline.json").write_text(json.dumps(tl), encoding="utf-8")
    import subprocess
    from core.tools import NODE
    r = subprocess.run([NODE, str(F.HERE / "engine" / "render.mjs"), str(work / "timeline.json"), str(d / "shots.js"), str(work), "--check", "1"], capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    out = [x[6:] for x in r.stdout.splitlines() if x.startswith("note: ")]
    if r.returncode: out.append("the engine stopped: " + next((x for x in r.stderr.splitlines() if "Error:" in x or "PAGE ERROR" in x), "no reason given").replace("PAGE ERROR", "").replace("page.evaluate: ", "").strip())
    return out


def prompt(ep, found):
    v = words(); places = {(s.get("place") if isinstance(s, dict) else s) for s in (ep.get("sets") or {}).values()} | {s.get("place") for s in ep["shots"]}; rules = (C.BASE / "docs" / "for_ai" / "roblox" / "1_rules.md").read_text("utf-8"); near = "\n".join(f"- {k}: spots {', '.join(v['places'][k]['spots'])}" for k in places if k in v["places"])
    from studios.blocks.soundtrack import CUTS, KINDS
    lists = "\n".join(f"{k.replace('_', ' ')}: {', '.join(v[k])}" for k in ("people", "things", "big_things", "wear", "outfits", "moods", "does", "effects", "weather", "emotes", "camera", "camera_moves", "times", "floor")) + f"\nplaces: {', '.join(v['places'])}\nmusic: {', '.join(KINDS)}\ntransition: {', '.join(CUTS)}\nthese actions need \"to\": {', '.join(v['needs_other'])}"
    return f"""You are the director of a 3D film studio. A writer gives you story.json. The story is good. Your job is the directing: make it work on this engine and look like a real film. Answer with the whole corrected story.json and nothing else.

NEVER change: what anybody says, who says it, the order of the lines, who is in the story, the idea, the jokes, "style".
YOU MAY change: positions, actions, feelings, faces, things in hands, camera, music, length of shots, effects, transitions. You may split one shot into two, or add a short shot without words, when a moment needs it.

Think about every shot before you write it:
1. What does the viewer have to see to understand this line? Is it in the picture, and not behind somebody?
2. Does the action match the words? "Run!" means everybody who is in danger has a "run", and the hunter has a "chase" with "to". Scared people ESCAPE: they run out of the place, and the next shot is somewhere else, such as a hallway or another room, with the hunter behind them. In a chase leave "to" out of the runs, or write "to": "door" in a place that has that spot. Never keep a frightening chase in one room. Without a hunter, a "run" needs "to". "Look!" means somebody points.
3. Is the feeling as strong as the moment? Use the strong words: terrified, panicked, shocked, furious, relieved, determined, mischievous. Let it change inside a shot with {{"who": "kai", "mood": "terrified", "at": 1.5}}.
4. Where does everybody stand? 2 metres between people, x between -2.2 and 2.2. Don't leave them in the same places for the whole film. Small animals stand in front (z 1 or more) and at the side, so nobody hides them.
5. What is still in their hands? "hold": null when it isn't needed.
6. Camera: mostly leave it out. If the line is about two things, both must be in it ("mid ghost cat"). Never "close" on somebody with another person standing right beside them.
7. Music follows the story: quiet before a scare, "chase" when they run, "mystery" when something is strange, "funny" when the joke lands.
8. Avoid continuity mistakes: nothing may change during a cut unless the viewer sees it happen. Two shots in the same place: everybody stays on their own side, left or right, and near the same spot. Nobody appears or disappears without enter or exit. Things in hands, clothes, time of day and weather stay the same.
9. Rhythm: fast moments 2.5-3 seconds, big moments 4-5. Keep the whole film about as long as it is now, and never over 175 seconds.

WHAT THE STUDIO FOUND IN THIS STORY. Solve all of it:
{chr(10).join('- ' + x for x in found) or '- nothing. Still go through the nine questions'}

ONLY THESE WORDS EXIST:
{lists}

Spots in the places of this story (for "at" and "to"):
{near}

HOW THE FILE WORKS:
{rules}

THE STORY:
{json.dumps(ep, ensure_ascii=False, indent=1)}
"""


def changes(a, b):
    """In plain words, what is different now."""
    out, old = [], {s.get("id"): s for s in a["shots"]}
    for s in b["shots"]:
        o = old.get(s.get("id"))
        if not o: out.append(f"{s.get('id')}: new shot"); continue
        t = [f"{k} {o.get(k, 'not set')} -> {s.get(k, 'not set')}" for k in ("dur", "music", "camera", "transition") if o.get(k) != s.get(k)]
        act = lambda q: [f"{x.get('who', '')} {x.get('does') or x.get('fx') or 'feels ' + str(x.get('mood'))}".strip() + (f" to {x['to']}" if x.get("to") else "") for x in rows(q.get("do"))]; new = [x for x in act(s) if x not in act(o)]
        if new: t.append("does: " + ", ".join(new))
        p, q = (x.get("on") if isinstance(x.get("on"), dict) else {} for x in (o, s))
        for k, v in q.items():
            w = p.get(k); v = v if isinstance(v, dict) else {}; w = w if isinstance(w, dict) else {}
            if k not in p: t.append(f"{k} is here too"); continue
            d = [f"{n} {w.get(n, 'not set')} -> {v.get(n, 'not set')}" for n in ("mood", "at", "hold") if w.get(n) != v.get(n)]
            if d: t.append(f"{k}: " + ", ".join(d))
        if t: out.append(f"{s['id']}: " + "; ".join(t))
    return out


def fix(c, film, ai=None):
    from core import llm
    d, w = F.folders(c, film); f = d / "story.json"; text = f.read_text("utf-8")
    try: ep = json.loads(text)
    except ValueError as e: raise SystemExit(f"story.json isn't complete JSON: {e}. Copy it again from the first {{ to the last }}")
    if not all(directed(s) for s in ep["shots"]): raise SystemExit("This film draws some shots itself (shots.js), so its story can't be fixed this way.")
    who, problem = provider(ai)
    if problem: raise SystemExit(f"No AI can do this: {problem}. You can also send ChatGPT the prompt docs\\prompts\\roblox\\8_direct_it_better.md")
    voices = list(F.read(F.HERE / "voices.json")); C.LLM = who; same(ep)
    def broken(e):
        try: return check(json.loads(json.dumps(e)), names(e, voices))
        except (KeyError, TypeError, AttributeError, ValueError) as x: return [f"the format is wrong near {x}"]
    found = broken(ep); print("Reading the story against the engine"); found += advise(ep) + (notes(c, film, ep) if not found else [])
    for x in found: print("  found:", x)
    print(f"{'Ollama, ' + C.OLLAMA_MODEL if who == 'ollama' else 'Claude'} is directing it. This takes a few minutes", flush=True)
    def test(new):
        bad = moved(ep, new) or broken(same(new))
        return bad or [x for x in advise(new) if "nobody runs" in x or "add up to" in x] or [x for x in notes(c, film, new) if x.startswith("the engine stopped")]
    best = llm.ask_json(prompt(ep, found), test, what="version"); left = notes(c, film, best)
    if left:                                    # one more round with what the engine says about the new version
        print("  the engine still says:", "; ".join(left[:4]), flush=True)
        try:
            second = llm.ask_json(prompt(best, left), lambda n: moved(ep, n) or test(n), tries=2, what="version"); rest = notes(c, film, second)
            if len(rest) < len(left): best, left = second, rest
        except RuntimeError as e: print(f"  kept the first version: {e}")
    n = 1
    while (w / f"story_before_fix_{n}.json").exists(): n += 1
    old = w / f"story_before_fix_{n}.json"; old.write_text(text, encoding="utf-8"); f.write_text(json.dumps(best, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\nWhat changed (every spoken word is the same):"); [print("  " + x) for x in changes(ep, best)]
    for x in left: print("  still:", x)
    print(f"\nThe old story is saved in {old}\nNow look at the test pictures: studio look {c.id} {film}"); return 0


def names(ep, voices):
    who = {k: 1 for k in voices}; ep = json.loads(json.dumps(ep)); F.cast_voices(ep, who)
    none = sorted({q["voice"] for s in ep["shots"] for q in s["say"] if q["voice"] not in who})
    if none: raise ValueError(f"{', '.join(none)}: this person speaks, so give them a \"voice\" in the cast")
    return list(who)
