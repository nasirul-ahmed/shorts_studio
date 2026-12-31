"""Step 1: what is it about? Every source returns cards; plain code picks one. No AI, no tokens.
Card: {"subject", "why", "source", "score"}"""
import re
import tomllib
from collections import Counter
from datetime import date, datetime, timedelta

from core import config as C
from core.store import load

STOP = set("""a an and the of for to in on with at by from is are be my your our you i we it this that vs new best top part episode ep official video videos short shorts kids kid children child toddler toddlers
baby babies cartoon cartoons animation animated story stories song songs rhyme rhymes nursery learning learn funny cute fun full hd live how what when who why do does did can will not no yes roblox gameplay game games
play playing youtube viral trending tiktok ytshorts subscribe english hindi telugu tamil compilation preschool preschoolers moral bedtime time day make makes made get gets gone go goes one two""".split())
BRANDS = set("""disney pixar pokemon pikachu peppa elsa frozen mario sonic minecraft minion minions cocomelon bluey paw patrol spiderman spidey batman marvel barbie lego doraemon chhota bheem motu patlu shinchan
blippi pinkfong shark mickey minnie youtube netflix brookhaven adopt bloxburg fortnite skibidi labubu oggy tom jerry masha ben10 hulk superman avengers rainbow friends huggy wuggy""".split()) - {"rainbow", "friends", "shark", "tom", "adopt"}
key = lambda t: {w for w in re.findall(r"[a-z]{3,}", t.lower())} - STOP


def ideas(c, _):
    f = c.dir / "ideas.txt"
    used = {h.get("idea") for h in load(c.history, [])} | {s.get("idea") for s in load(c.state / "past_seasons.json", [])}
    lines = [l.strip() for l in f.read_text("utf-8-sig").splitlines()] if f.exists() else []
    return [{"subject": l, "why": "you asked for it", "source": "ideas", "score": 200 - n} for n, l in enumerate(l for l in lines if l and not l.startswith("#") and l not in used)][:3]


def trends(c, research):
    """Popular words, weighted by views a day. Titles themselves are never passed on as topics."""
    n = Counter()
    for v in research.get("trends", []):
        w = [x for x in re.findall(r"[a-z]{3,}", v["title"].lower())]
        good = [x not in STOP and x not in BRANDS for x in w]
        for t in {a for a, g in zip(w, good) if g} | {f"{a} {b}" for a, b, g, h in zip(w, w[1:], good, good[1:]) if g and h}: n[t] += v["views_per_day"] ** .5 * (1.4 if " " in t else 1)
    top = n.most_common(6)
    return [{"subject": t, "why": "popular on YouTube right now", "source": "trends", "score": 60 * s / top[0][1] + 20} for t, s in top]


def results(c, research):
    subject = {h["title"]: h.get("subject") for h in load(c.history, [])}; rows = research.get("results", [])
    return [{"subject": subject[r["title"]], "why": f"people watched {r['percent_watched']}% of '{r['title']}'", "source": "results", "score": 40 + r["percent_watched"] / 2} for r in rows[:3] if len(rows) >= 6 and subject.get(r["title"])]


def calendar(c, _, today=None):
    today, out = today or date.today(), []
    for e in tomllib.loads((C.BASE / "calendar.toml").read_text("utf-8-sig")).get("day", []):
        for y in ([today.year, today.year + 1] if len(e["date"]) == 5 else [None]):
            d = date.fromisoformat(f"{y}-{e['date']}" if y else e["date"]); left = (d - today).days
            if 0 <= left <= 8: out.append({"subject": f"{e['name']}: {e['mood']}", "why": f"{e['name']} is in {left} days" if left else f"{e['name']} is today", "source": "calendar", "score": 95 - left})
    return out


SOURCES = {"ideas": ideas, "trends": trends, "results": results, "calendar": calendar}


def pick(c, research, wish=None):
    if wish: return {"subject": wish, "source": "you", "why": "you asked for it", "score": 999, "idea": wish, "combine_with": [], "considered": []}
    cards = [x for s in c.topics if s in SOURCES for x in SOURCES[s](c, research)]
    month = f"{datetime.now() - timedelta(days=30):%Y-%m-%d}"; recent = [key(h.get("subject") or h["title"]) for h in load(c.history, []) if h["made"] >= month]
    for x in cards:
        k = key(x["subject"]); seen = max((len(k & r) / max(1, len(k)) for r in recent), default=0)
        if x["source"] != "ideas": x["score"] = round(x["score"] * (1 - .8 * seen), 1)
    cards.sort(key=lambda x: -x["score"])
    if not cards: return {"subject": "", "source": "writer", "why": "nothing suggested, so the writer invents one", "score": 0, "idea": None, "combine_with": [], "considered": []}
    best = cards[0]; mix = []
    for x in cards[1:]:
        if x["source"] != best["source"] and x["source"] not in {m["source"] for m in mix}: mix.append(x)
    return {**best, "idea": best["subject"] if best["source"] == "ideas" else None, "combine_with": [m["subject"] for m in mix[:2]], "considered": cards[:10]}
