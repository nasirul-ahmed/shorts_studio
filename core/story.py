"""Step 2 and 3: a recipe says what kind of story, a studio says what can be filmed, and one request writes both."""
import json
import tomllib
from datetime import datetime

from core import config as C
from core.llm import ask_json
from core.store import load, save

BANNED = set("""kill killed killing murder die dies dead death blood gun guns knife hate stupid ugly drug drugs beer wine bomb sexy suicide nazi""".split())


def recipe(name):
    """Settings between +++ lines, then ## PLAN and ## EPISODE in plain English."""
    _, head, body = (C.RECIPES / f"{name}.md").read_text("utf-8-sig").split("+++", 2)
    r = tomllib.loads(head); r["id"] = name
    r["plan"], r["episode"] = body.split("## EPISODE", 1)[0].replace("## PLAN", "").strip(), body.split("## EPISODE", 1)[1].strip()
    return r


def words_of(x):
    return "".join(ch if ch.isalnum() else " " for ch in json.dumps(x, ensure_ascii=False).lower()).split()


def unsuitable(x, r):
    hit = sorted((BANNED | set(r.get("banned", []))) & set(words_of(x)))
    return [f"not suitable: {', '.join(hit)}"] if hit else []


def topic_text(t):
    if not t.get("subject"): return "Invent the subject yourself."
    mix = f"\nIf it helps, blend in one of these: {'; '.join(t['combine_with'])}." if t.get("combine_with") else ""
    return f"SUBJECT: {t['subject']} ({t['why']}).{mix}\nThe subject is a starting point. Never copy an existing title, story, character, song or brand."


# ---------- a story told over several days ----------
def current(c, r):
    s = load(c.season); return s if s and s["next"] <= s["parts"] and s["recipe"] == r["id"] else None


def plan_problems(s, r):
    bad, n = [], r["parts"]
    for k in ("title", "problem", "ending", "lesson"):
        if not isinstance(s.get(k), str) or len(s[k]) < 3: bad.append(f"{k} is missing")
    if len(str(s.get("title", ""))) > 32: bad.append("title must be 32 characters or fewer")
    if not isinstance(s.get("episodes"), list) or len(s["episodes"]) != n: return bad + [f"episodes must have exactly {n} items"]
    for i, e in enumerate(s["episodes"], 1):
        bad += [f"episode {i}: {k} is missing" for k in ("title", "goal", "surprise", "small_ending", "question") if not isinstance(e.get(k), str) or len(e[k]) < 3]
        if len(str(e.get("title", ""))) > 34: bad.append(f"episode {i}: title must be 34 characters or fewer")
    return bad + unsuitable(s, r)


def plan(c, r, topic, research):
    past = load(c.state / "past_seasons.json", []); res = research.get("results", []); n = r["parts"]
    learn = "\nHOW EARLIER VIDEOS DID (percent of the video people watched). Do more of what the best ones share:\n" + json.dumps(res[:4] + res[-2:], ensure_ascii=False) if len(res) >= 6 else ""
    s = ask_json(f"""{r['plan']}

CHANNEL: {c.name}. {c.about}
TODAY: {datetime.now():%A %d %B %Y}. Viewers are worldwide, many in India.
{topic_text(topic)}{learn}
Different from these earlier stories: {json.dumps([p['title'] + ': ' + p['problem'] for p in past[-12:]], ensure_ascii=False) if past else 'none yet'}

WHAT CAN BE FILMED
{C.studio(c).short_list(c)}

Reply with JSON only:
{{"title": "32 characters at most", "problem": "what they want and why it is hard", "ending": "", "lesson": "what it shows, never said out loud", "running_joke": "",
 "episodes": [{{"title": "34 characters at most", "goal": "", "surprise": "", "small_ending": "", "question": "what viewers wonder until the next part; in part {n}, a happy goodbye"}}, ... exactly {n}]}}""", lambda s: plan_problems(s, r), what="plan")
    s.update(next=1, parts=n, recipe=r["id"], topic=topic, id=f"{datetime.now():%Y%m%d%H%M%S}"); save(c.season, s)
    save(c.state / "past_seasons.json", past + [{"title": s["title"], "problem": s["problem"], "idea": topic.get("idea")}]); return s


def part_text(s):
    n, e = s["next"], s["episodes"][s["next"] - 1]; told = " ".join(f"Part {i}: {x['small_ending']}" for i, x in enumerate(s["episodes"][:n - 1], 1))
    return f"""THIS IS PART {n} OF {s['parts']} OF "{s['title']}"
The whole story: {s['problem']} It ends like this: {s['ending']} It shows: {s['lesson']} Running joke: {s.get('running_joke', '')}
{'So far: ' + told if told else 'This is the beginning.'}
Today: {e['title']}. Goal: {e['goal']} Surprise: {e['surprise']} Small ending: {e['small_ending']}
- Start inside today's problem. A new viewer must understand it alone; at most one short line looks back. Don't give away later parts.
- The last scene {'is the big happy ending of the whole story' if n == s['parts'] else f'wonders: {e["question"]}'}.
- title: "{e['title']}" (you may add one emoji)."""


def moved_on(c, ep):
    s = load(c.season)
    if s and ep.get("season") == s["id"] and ep["part"] == s["next"]: s["next"] += 1; save(c.season, s)


def redo(c, season, part):
    s = load(c.season)
    if s and season == s["id"] and s["next"] == part + 1: s["next"] = part; save(c.season, s); return True
    return False


# ---------- one episode ----------
def problems(ep, r, st, c, ctx):
    bad = []
    if not isinstance(ep.get("title"), str) or not 5 <= len(ep["title"]) <= (100 if ep.get("season") else 70): bad.append("title must be 5-70 characters")
    if not isinstance(ep.get("description"), str) or len(ep["description"]) < 40: bad.append("description must be at least 40 characters")
    if not isinstance(ep.get("tags"), list) or not 5 <= len(ep["tags"]) <= 20 or not all(isinstance(t, str) for t in ep["tags"]): bad.append("tags must be 5-20 strings")
    if r["made_for_kids"] == "per_video" and not isinstance(ep.get("made_for_kids"), bool): bad.append("made_for_kids must be true or false")
    if not isinstance(ep.get("shots"), list) or not all(isinstance(s, dict) for s in ep["shots"]): return bad + ["shots must be a list of objects"]
    lo, hi = r["shots"]
    if not lo <= len(ep["shots"]) <= hi: bad.append(f"use {lo}-{hi} shots")
    n = 0
    for i, s in enumerate(ep["shots"], 1):
        s["say"] = [s["say"]] if isinstance(s.get("say"), dict) else s.get("say") or []
        if not isinstance(s.get("dur"), (int, float)) or not 1.5 <= s["dur"] <= 5: bad.append(f"shot {i}: dur must be 1.5-5 seconds"); s["dur"] = 3
        for q in s["say"]:
            k = len(str(q.get("text", "")).split()); n += k
            if not 1 <= k <= 16: bad.append(f"shot {i}: each line must be 1-16 words")
            if q.get("voice") not in st.VOICES and q.get("voice") not in (ep.get("cast") or {}): bad.append(f"shot {i}: unknown voice {q.get('voice')!r}")
            if "subscribe" in str(q.get("text")).lower(): bad.append(f"shot {i}: nobody says subscribe, the closing card does")
        if len(str(s.get("word") or "")) > 12: bad.append(f"shot {i}: word must be 12 characters or fewer")
    if not ep["shots"][0]["say"]: bad.append("the first shot needs a spoken line")
    if n > r["max_words"]: bad.append(f"{n} spoken words, {r['max_words']} at most")
    lo, hi = r["seconds"]; t = sum(s["dur"] for s in ep["shots"])
    if not lo <= t <= hi: bad.append(f"shots add up to {t:g} seconds, must be {lo}-{hi}")
    said = {"title": ep.get("title"), "description": ep.get("description"), "tags": ep.get("tags"), "say": [q.get("text") for s in ep["shots"] for q in s["say"]]}
    return bad + st.validate(ep, c, ctx) + unsuitable(said, r)


def picture_problems(ep, st, c, ctx):
    """Reads the script before filming: can a viewer see what the words talk about? Costs one short question to Claude."""
    if not getattr(st, "MATCH", "") or not C.AI_REVIEW: return []
    how, what = st.rules(ep, c, ctx) if hasattr(st, "rules") else (st.MATCH, st.describe(c, ctx))
    shots = [{"shot": i, **{k: v for k, v in s.items() if v not in ([], None, "", "none")}} for i, s in enumerate(ep["shots"], 1)]
    r = ask_json(f"""Check the script of a short film before it is filmed. Will the pictures show the story that the words tell?

HOW THE PICTURES WORK
{how}

WHAT CAN BE FILMED
{what}

First name the one to three things or characters the story is mainly about: who or what has the problem, and what they want or lose. For each, say in which shots it can really be seen. Then list the problems.

A problem is serious only if a viewer who watches the whole film can't follow the story:
- Something the story is mainly about is never seen, or can't be seen the way the words need.
- The problem is solved in words only: the last shots show it still unsolved, such as something that went home still standing there.
Everything else is not serious: one shot that doesn't fit, how something moves, an object mentioned once, a joke's detail. Imagination and pretend play, feelings, sounds, and a narrator filling a gap aren't problems at all.

TITLE: {ep['title']}
SHOTS: {json.dumps(shots, ensure_ascii=False)}

Reply with JSON only: {{"about": [{{"thing": "", "seen": "in which shots, or never"}}], "problems": [{{"text": "shot 4: short plain sentence, and how to fix it with what can be filmed", "serious": true or false}}]}}""", lambda d: [] if isinstance(d.get("problems"), list) and all(isinstance(p, dict) and isinstance(p.get("text"), str) and isinstance(p.get("serious"), bool) for p in d["problems"]) else ["problems must be a list of objects with text and serious"], tries=2, what="script check")
    for p in r["problems"]:
        if not p["serious"]: print(f"  note: {p['text']}", flush=True)
    return [p["text"] for p in r["problems"] if p["serious"]]


def write(c, r, topic, season=None, tries=4):
    asked = 0

    def check(e):
        nonlocal asked
        bad = problems(e, r, st, c, ctx)
        if bad or asked == 2: return bad                    # after two rounds the check of the finished film decides
        asked += 1; return picture_problems(e, st, c, ctx)

    st = C.studio(c); ctx = st.prepare(c); hist = [h["title"] for h in load(c.history, [])][-20:]
    kids = '\n- made_for_kids: true if children under 13 are a main audience (young characters, simple language, child-like themes), false only if it is clearly made for teens or older. When unsure, true. Put the reason in "audience_reason".' if r["made_for_kids"] == "per_video" else ""
    ep = ask_json(f"""{r['episode']}

CHANNEL: {c.name}. {c.about}
{part_text(season) if season else topic_text(topic)}
Different from these recent videos: {json.dumps(hist, ensure_ascii=False) if hist else 'none yet'}

WHAT CAN BE FILMED. Use only these words and values.
{st.describe(c, ctx)}

LIMITS: {r['shots'][0]}-{r['shots'][1]} shots, 1.5-5 s each, {r['seconds'][0]}-{r['seconds'][1]} s in total, at most {r['max_words']} spoken words, lines of 16 words at most. "word" is one optional big word on screen, 12 characters at most. Nobody says subscribe; a closing card is added later.
- title: under 60 characters, true to the video, one emoji at most. description: 2-3 honest sentences, then 3 hashtags including #Shorts. tags: 8-15.{kids}
- Avoid continuity mistakes: in the same place everybody keeps their side, and people, things, weather and light don't change during a cut unless the viewer sees it happen.

EXAMPLE OF THE FORMAT. Never reuse its story.
{st.example(c) if hasattr(st, "rules") else st.example()}

Reply with the JSON object only.""", check, images=ctx.get("images", ()), tries=tries, what="script")
    ep["made_for_kids"] = True if r["made_for_kids"] == "yes" else ep["made_for_kids"]; ep["idea"], ep["subject"] = topic.get("idea"), topic.get("subject")
    if season:
        n = season["next"]; ep["title"] = f"{season['episodes'][n - 1]['title']} | {season['title']} Part {n}"[:98]; ep["description"] = f"Part {n} of {season['parts']} of \"{season['title']}\".\n\n{ep['description']}"; ep["season"], ep["part"] = season["id"], n
    return ep
