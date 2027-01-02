"""Reads the whole story like a film composer. read() decides for every shot: what kind of moment it is, how strong, which light, which transition, which sound hits.
compose() writes the music: every film has its own theme, key, speed and instruments, made from its name. The theme stays, and changes with the story: slow and low when it's creepy, fast in a chase, bouncy for a joke."""
import re
import zlib

import numpy as np

from studios.blocks.score import M

KINDS = ("happy", "funny", "sneaky", "sad", "warm", "calm", "tense", "scary", "epic", "magic", "chase", "mystery", "triumph", "none")
CUTS = ("cut", "fade", "flash", "whip", "iris", "zoom", "flicker")
FEEL = {"happy": "happy", "excited": "happy", "proud": "triumph", "love": "warm", "shy": "warm", "relieved": "warm", "sad": "sad", "crying": "sad", "sick": "sad", "embarrassed": "funny", "tired": "calm", "sleepy": "calm", "bored": "calm", "scared": "tense", "terrified": "scary", "panicked": "scary", "shocked": "tense", "worried": "tense", "nervous": "tense", "angry": "tense", "furious": "tense", "evil": "scary", "smug": "funny", "mischievous": "sneaky", "confused": "mystery", "disgusted": "funny", "brave": "epic", "determined": "epic", "surprised": None, "neutral": None}
DARK, LIGHT = {"scary", "tense", "chase", "mystery", "sneaky"}, {"funny", "happy", "warm", "triumph", "magic"}
FEAR, SPOOK = {"scared", "terrified", "panicked", "worried", "nervous", "shocked"}, {"ghost", "shadow", "monster", "zombie"}
RUN = re.compile(r"\b(run|flee|get out|let'?s go|go go|hurry|escape)\b[^.?]*!|^\W*run\b[^?]*$", re.I)
NOT = re.compile(r"\b(not|never|don'?t|can'?t|won'?t|stop|no)\s+(\w+\s+)?(run|go|flee|escape)", re.I)
rows = lambda v: [] if v is None else v if isinstance(v, list) else [v]
people = lambda s: {k: v if isinstance(v, dict) else {} for k, v in (s["on"].items() if isinstance(s.get("on"), dict) else {})}


def moods(s): return [m for m in [*(o.get("mood") for o in people(s).values()), *(q.get("mood") for q in s.get("say", [])), *(a.get("mood") for a in rows(s.get("do")))] if m]


def chase(s):
    do = rows(s.get("do")); runs = {a.get("who") for a in do if a.get("does") == "run"}
    return any(a.get("does") == "chase" or a.get("does") == "follow" and (a.get("to") or a.get("with")) in runs for a in do) or any(RUN.search(q["text"]) and not NOT.search(q["text"]) for q in s.get("say", []) if not q.get("off_screen"))


def second(s, at):
    """Roughly when something in `do` happens, in seconds from the start of the shot."""
    if isinstance(at, (int, float)): return float(at)
    m = re.match(r"^(after |end of )?line (\d+)\s*([+-]\s*[\d.]+)?", str(at or "")); say = s.get("say", [])
    if m and int(m[2]) <= len(say): q = say[int(m[2]) - 1]; return q["t"] - s["t0"] + (q["len"] if m[1] else 0) + float((m[3] or "0").replace(" ", ""))
    return .2


def read(shots, cast=None, sets=None):
    """One reading for picture and sound. Each shot gets: kind, power 0..1, cut, grade, gloom, hits [(second, sound, loudness)], hush (the music stops before this shot)."""
    cast, sets, out, now = cast or {}, sets or {}, [], None; kind_of = lambda k: (cast[k].get("kind", k) if isinstance(cast.get(k), dict) else cast.get(k, k)); place = None
    for i, s in enumerate(shots):
        asked, found, prev = s.get("music"), [FEEL[m] for m in moods(s) if FEEL.get(m)], out[-1] if out else None; who = people(s); foes = {k for k, v in who.items() if v.get("mood") in ("evil", "furious") or kind_of(k) in SPOOK}; afraid = {k for k, v in who.items() if v.get("mood") in FEAR}
        kind = asked or (found[-1] if found else now or "funny"); hits = []
        if chase(s) and kind in DARK | {"epic"}: kind = "chase"
        elif prev and prev["kind"] in ("chase", "scary") and kind in DARK and (foes & afraid or {"confused"} & set(moods(s))): kind = "mystery"      # the monster stops, or is afraid itself
        for a in rows(s.get("do")):
            if a.get("does") in ("appear", "loom", "scare", "pop_up") and a.get("who") in foes and kind in DARK: hits.append((max(0, second(s, a.get("at")) - .05), "sting", .4))
        turn = bool(prev and prev["kind"] in DARK - {"sneaky"} and kind in LIGHT)
        if turn: hits.append((0, "scratch", .5))
        if kind == "chase" and (not prev or prev["kind"] != "chase"): hits.append((0, "hit", .8))
        base = {"chase": .8, "scary": .6, "tense": .5, "epic": .75, "triumph": .8, "happy": .65, "funny": .55, "sneaky": .4, "mystery": .35, "magic": .5, "sad": .4, "warm": .45, "calm": .25, "none": 0}[kind]; same = 0
        for p in reversed(out):
            if p["kind"] != kind: break
            same += 1
        power = min(1, base + .1 * same + .15 * i / max(1, len(shots) - 1)) if kind != "none" else 0
        d = sets.get(s.get("set")) or {}; d = {"place": d} if isinstance(d, str) else d; here = (s.get("place") or d.get("place"), s.get("time") or d.get("time")); moved = place is not None and here != place; place = here; night = here[1] == "night" or here[0] in ("haunted_house",)
        cut = s.get("transition") or ("cut" if not i else ("fade" if kind in ("sad", "calm", "warm", "mystery") else "iris" if s.get("card") or kind == "funny" else "flicker" if kind == "scary" else "whip") if moved else "zoom" if turn or kind == "chase" and prev["kind"] != "chase" else "flicker" if kind == "scary" and night and prev["kind"] != "scary" else "cut")
        if moved and cut == "whip": hits.append((0, "whoosh", .35))
        grade = "chase" if kind == "chase" else "dark" if kind in ("scary", "mystery", "tense") or kind == "sneaky" and night else "sad" if kind == "sad" else "warm" if kind == "warm" else None
        out.append({"kind": kind, "power": round(power, 2), "cut": cut, "grade": grade, "gloom": here, "hits": hits, "hush": turn, "night": night}); now = kind
    spooky = {r["gloom"] for r in out if r["night"] and r["kind"] in ("scary", "chase")}              # one place keeps one light, also in the funny shots
    for r in out: r["gloom"] = .34 if r["gloom"] in spooky else 0
    return out


def direct(tl):
    """Writes the choices for the picture into the timeline."""
    for s, r in zip(tl["shots"], read(tl["shots"], tl.get("cast"), tl.get("sets"))): s.update(cut=r["cut"], grade=r["grade"], gloom=r["gloom"])


# ---------- the music ----------
MAJOR, MINOR, HARM, EERIE = [0, 2, 4, 5, 7, 9, 11], [0, 2, 3, 5, 7, 8, 10], [0, 2, 3, 5, 7, 8, 11], [0, 1, 3, 5, 6, 8, 11]
RHYTHMS = [[1, .5, .5, 1, 1, 1.5, .5, 2], [.5, .5, 1, .5, .5, 1, 1, 1, 2], [1.5, .5, 1, 1, .5, .5, 1, 2], [1, 1, .5, .5, 1, .5, .5, 1, 2], [.75, .75, .5, 1, 1, .75, .75, .5, 2], [2, .5, .5, 1, 1, .5, .5, 2]]
# tempo, scale, chords (scale steps), instruments of the theme, chords and bass. The film picks one of each
STYLE = {
    "happy": (1.06, MAJOR, [[0, 4, 5, 3], [0, 3, 0, 4], [0, 5, 3, 4], [3, 4, 0, 5]], [11, 73, 80, 13, 78], [24, 25, 45, 4], [33, 32, 38]),
    "funny": (1.0, MAJOR, [[0, 3, 4, 0], [0, 1, 4, 0], [0, 5, 1, 4], [0, 0, 3, 4]], [71, 13, 70, 58, 105], [45, 12, 24, 106], [58, 32, 33]),
    "sneaky": (.92, HARM, [[0, 0, 5, 4], [0, 3, 0, 4], [0, 5, 0, 4]], [71, 12, 45, 70], [45, 12, 106], [32, 43]),
    "mystery": (.7, HARM, [[0, 5], [0, 3], [0, 6]], [11, 10, 79, 8], [45, 46, 89], [32, 43]),
    "sad": (.64, MINOR, [[0, 5, 2, 6], [0, 3, 5, 4], [5, 6, 0, 0]], [73, 40, 71, 0], [0, 46, 24], [32, 42]),
    "warm": (.8, MAJOR, [[3, 0, 1, 4], [0, 2, 3, 4], [0, 5, 3, 4]], [11, 73, 0, 60], [0, 24, 46], [32, 33]),
    "calm": (.66, MAJOR, [[0, 3], [0, 5], [3, 0]], [10, 11, 73], [89, 46, 4], [32]),
    "tense": (1.0, HARM, [[0, 5], [0, 1], [0, 3, 0, 5]], [42, 71, 48], [45, 48, 12], [43, 38, 32]),
    "scary": (.6, EERIE, [[0, 4], [0, 1], [0, 0, 1, 4]], [11, 10, 79], [52, 49, 91], [43, 42]),
    "chase": (1.42, HARM, [[0, 5, 3, 4], [0, 0, 5, 6], [0, 3, 5, 4], [0, 6, 5, 4]], [61, 48, 81, 40], [45, 48, 12], [38, 43, 33]),
    "epic": (1.06, MINOR, [[0, 5, 2, 6], [5, 6, 0, 0], [0, 3, 5, 6]], [60, 48, 61], [48, 61], [43, 38]),
    "triumph": (1.1, MAJOR, [[0, 4, 5, 3], [3, 4, 0, 0], [0, 3, 4, 0]], [61, 60, 80], [48, 24, 61], [33, 43]),
    "magic": (.86, MAJOR, [[0, 2, 3, 4], [3, 4, 2, 5], [0, 1, 3, 4]], [10, 11, 8, 79], [46, 89, 11], [32]),
}


class Film:
    """The musical identity of one film: the same name always gives the same music."""
    def __init__(s, name):
        r = s.r = np.random.RandomState(zlib.crc32(name.encode())); s.root, s.bpm = 55 + int(r.randint(0, 9)), float(r.choice([100, 106, 112, 118, 124, 130])); s.seed = zlib.crc32(name.encode()); s.m = M(s.root)
        s.rhythm = RHYTHMS[r.randint(len(RHYTHMS))]; start, step, line = int(r.choice([0, 2, 4])), [-2, -1, -1, 1, 1, 2, 3], []; n = start
        for _ in s.rhythm: line.append(n); n = int(np.clip(n + r.choice(step), -2, 8))
        line[-1] = int(r.choice([0, 2, 4])); s.line, s.answer = line, [*line[:len(line) // 2], *(int(np.clip(x + r.choice([-2, -1, 1, 2]), -3, 9)) for x in line[len(line) // 2:-1]), 0]; s.tr, s.seen = set(), {}
        s.pick = {k: [v[0], v[1], v[2][r.randint(len(v[2]))], *(int(q[r.randint(len(q))]) for q in v[3:])] for k, v in STYLE.items()}
    def n(s, prog, t, d, note, v):
        if prog != "drums" and prog not in s.tr:
            if len(s.tr) >= 14: prog = min(s.tr, key=lambda q: abs(q - prog))           # a MIDI file has 15 places for instruments
            s.tr.add(prog)
        s.m.n(prog, t, d, note, v)
    def deg(s, scale, d, up=0): return s.root + up + scale[d % 7] + 12 * (d // 7)
    def part(s, kind, a, b, power, last, cutoff):
        """One moment of the film, from second a to b. power(t) says how strong it is right then; cutoff = seconds of silence at its end."""
        if kind == "none": return
        tempo, scale, prog, lead, comp, bass = s.pick[kind]; D = b - a; beats = max(2, int(round(D * s.bpm * tempo / 60))); sb = D / beats; again = s.seen.get(kind, 0); s.seen[kind] = again + 1; stop = b - cutoff; slow = kind in ("scary", "calm", "mystery"); per = 8 if kind == "scary" else 4
        n = lambda p, beat, d, note, v: a + beat * sb < stop - .03 and s.n(p, a + beat * sb, min(d * sb, stop - a - beat * sb), note, v)
        chord = lambda beat: prog[int(beat // per + again) % len(prog)]; tones = lambda c: [s.deg(scale, c + k) for k in (0, 2, 4)]; pw = lambda beat: power(a + beat * sb)
        for q in range(0, beats, per):                                                 # held chords
            c = chord(q); long = min(per, beats - q); v = {"scary": 50, "tense": 46, "sad": 54, "warm": 50, "calm": 50, "epic": 66, "chase": 52, "magic": 50, "triumph": 60, "mystery": 36}.get(kind, 0)
            if v: [n({"scary": comp, "calm": 89, "magic": 89, "mystery": 89, "warm": 48}.get(kind, 48), q, long, x - (12 if kind in ("scary", "tense", "chase") else 0), v + 18 * pw(q)) for x in tones(c)]
            if kind == "scary": n(44, q + 2, long - 2, s.deg(scale, c, 24), 34 + 20 * pw(q)); n(44, q + 4, max(1, long - 4), s.deg(scale, c, 24) + 1, 30 + 30 * pw(q)); n(47, q, 2, s.deg(scale, c, -24), 84)
        for k in range(beats * 4):                                                     # the moving part under the theme
            q = k / 4; c = chord(q); t = tones(c); on, half, p = k % 4 == 0, k % 2 == 0, pw(q)
            if kind == "chase": n(comp, q, .22, t[[0, 1, 2, 1, 0, 2, 1, 2][k % 8]] + (12 if p > .85 and k % 8 > 3 else 0), 70 + 22 * p + (14 if on else 0))
            elif kind == "tense" and half: n(comp, q, .3, t[0] + (1 if k % 16 == 14 else 0) - 12 * (k % 8 == 0), 62 + 22 * p)
            elif kind in ("sneaky", "funny") and (k % 8 == 4 or kind == "sneaky" and k % 16 in (10, 14)): [n(comp, q, .3, x, 70) for x in t]
            elif kind in ("happy", "triumph") and (half and not on or k % 8 == 0): [n(comp, q + .006 * j, .35, x, 68 + 8 * p) for j, x in enumerate(t)]
            elif kind in ("warm", "sad", "magic") and half: n(comp, q, 1, [t[0], t[1], t[2], t[1] + 12][k // 2 % 4], 58 + 10 * (k % 8 == 0))
            elif kind in ("calm",) and on: n(comp if comp != 89 else 46, q, 2, t[k // 4 % 3] + 12, 48)
            elif kind == "mystery" and k % 8 == 0: n(comp if comp != 89 else 45, q, .4, t[k // 8 % 3], 58)
            elif kind == "epic" and (on or k % 8 == 6): n(comp, q, .4, t[k // 2 % 3], 72 + 16 * p)
        lo = {"chase": (0, .5, 1, 1.5, 2, 2.5, 3, 3.5), "epic": (0, .5, 1.5, 2, 3), "tense": (0, .5, 2, 2.5), "funny": (0, 2), "sneaky": (0, 1, 2, 3), "happy": (0, .75, 1.5, 2, 3), "triumph": (0, 1, 1.5, 2, 3), "warm": (0, 2), "sad": (0,), "magic": (0,), "calm": (0,), "mystery": (0, 2), "scary": ()}[kind]
        for bar in range(0, beats, 4):
            c = chord(bar)
            for j, q in enumerate(lo):
                if bar + q < beats: n(bass, bar + q, .45 if len(lo) > 2 else 1.6, s.deg(scale, c + (4 if kind in ("funny", "happy", "sneaky") and j % 2 else 0), -24), 82 + 16 * pw(bar + q))
        hit = lambda q, note, v: n("drums", q, .1, note, v)                               # drums
        for k in range(beats * 4):
            q, p, x = k / 4, pw(k / 4), k % 16
            if kind == "chase":
                if k % 4 == 0: hit(q, 36, 96)
                if x in (4, 12): hit(q, 38, 84)
                if p > .84: hit(q, 42, 46 + 16 * (k % 2 == 0))
                if x in (10, 14): hit(q, 41 if x == 10 else 43, 74)
            elif kind in ("happy", "triumph"):
                if x in (0, 6, 8): hit(q, 36, 82)
                if x in (4, 12): hit(q, 39, 74)
                if k % 2 == 0: hit(q, 42, 44)
            elif kind == "funny":
                if x in (0, 8): hit(q, 36, 62)
                if x in (4, 12): hit(q, 76 if x == 4 else 77, 62)
                if x == 15 and bar_end(k, beats): hit(q, 56, 50)
            elif kind == "sneaky" and x in (4, 12): hit(q, 37, 46)
            elif kind == "epic" and x in (0, 3, 8, 11): hit(q, 41, 92)
            elif kind == "tense" and (x in (0, 2) or p > .6 and k % 2 == 0): hit(q, 36 if x in (0, 2) else 42, 70 if x in (0, 2) else 32 + 24 * p)
        # the theme of the film, in the mood of this moment
        rate = {"chase": .5 if beats > 12 else 1, "scary": 2, "calm": 2, "mystery": 1.5, "sad": 1.5, "warm": 1.25}.get(kind, 1); up = {"scary": 24, "mystery": 24, "chase": 12, "tense": 0, "epic": 12, "triumph": 12, "sad": 12, "warm": 12, "sneaky": 12}.get(kind, 12 if lead in (58, 70, 60, 61) else 24 if lead in (10, 11, 8, 13, 78) else 12); up -= 12 if up + s.root > 82 else 0
        v, q, turn = {"scary": 56, "mystery": 64, "sad": 72, "calm": 60, "tense": 60, "warm": 72}.get(kind, 84), 4. if kind == "chase" and beats > 16 else 2. if kind in ("tense", "scary") else 0., again
        while q < beats - .5:
            for d, x in zip(s.rhythm, s.answer if turn % 2 else s.line):
                if q >= beats - .25: break
                if not (kind in ("scary", "mystery", "tense") and (d <= .5 or (int(q * 2) + turn) % 5 == 0)):
                    note = s.deg(scale, x, up)
                    if d >= 1: near = [y + 12 * o for y in tones(chord(q)) for o in (-1, 0, 1, 2, 3)]; note = min(near, key=lambda y: abs(y - note))       # long notes sit on the chord
                    n(lead, q, d * rate * (.5 if kind in ("funny", "sneaky") else .92), note, v + 10 * pw(q))
                    if kind == "chase" and pw(q) > .88 and d >= 1: n(61, q, .5, note - 12, 74)
                q += d * rate
            turn += 1
        if last:
            if kind in DARK: s.n(43, b - .9, 1.2, s.deg(scale, 0, -24), 90)
            else: [s.n(p, max(a, b - .5), 1.3, s.root + x, 88) for p, x in ((lead, 12), (comp, 4), (comp, 7), (11, 24), (bass, -24))]; s.n("drums", max(a, b - .5), .1, 49, 62)


bar_end = lambda k, beats: k // 16 == (beats - 1) // 4


def compose(shots, name, cast=None, sets=None):
    R, f, i = read(shots, cast, sets), Film(name), 0
    while i < len(shots):
        j = i
        while j + 1 < len(shots) and R[j + 1]["kind"] == R[i]["kind"]: j += 1
        def power(t, i=i, j=j): return next((R[k]["power"] for k in range(i, j + 1) if t < shots[k]["t1"] - .001), R[j]["power"])
        f.part(R[i]["kind"], shots[i]["t0"], shots[j]["t1"], power, j == len(shots) - 1, .45 if j + 1 < len(shots) and R[j + 1]["hush"] else 0)
        if j + 1 < len(shots) and R[j + 1]["kind"] == "chase": [f.n("drums", shots[j]["t1"] - .5 + k * .0833, .08, (38, 38, 45, 45, 41, 41)[k], 60 + 9 * k) for k in range(6)]      # a fill into the chase
        i = j + 1
    if not f.m.tr: f.m.n(0, 0, .1, 60, 1)                       # a film with "music": "none" everywhere still needs one silent note
    return f.m


LOUD = {"chase": .2, "epic": .2, "triumph": .19, "happy": .16, "funny": .135, "tense": .125, "sad": .12, "warm": .13, "magic": .12, "scary": .1, "sneaky": .09, "calm": .085, "mystery": .075}


def balance(a, shots, sr, cast=None, sets=None):
    """A chase is loud and a creepy moment is quiet, whatever the instruments of this film are."""
    R, g = read(shots, cast, sets), np.ones(len(a)); i = 0
    while i < len(shots):
        j = i
        while j + 1 < len(shots) and R[j + 1]["kind"] == R[i]["kind"]: j += 1
        x, y = int(shots[i]["t0"] * sr), int(shots[j]["t1"] * sr); rms = float(np.sqrt((a[x:y] ** 2).mean())) if y > x else 0
        if rms > 1e-4: g[x:y] = np.clip(LOUD.get(R[i]["kind"], .12) / rms, .3, 3)
        i = j + 1
    k = int(.06 * sr); c = np.cumsum(np.pad(g, (k, k), "edge")); g = (c[2 * k:] - c[:-2 * k]) / (2 * k); return np.clip(a * g[:len(a), None], -1.2, 1.2)


def hits(shots, cast=None, sets=None):
    """Sounds that belong to the story and to nobody's action: (shot, second, name, loudness)."""
    R, out = read(shots, cast, sets), []
    for i, (s, r) in enumerate(zip(shots, R)):
        d = s["t1"] - s["t0"]; out += [(s["id"], t, n, g) for t, n, g in r["hits"]]
        if r["kind"] in ("scary", "tense") and r["power"] > .55: out += [(s["id"], float(t), "heart", .34 + .3 * r["power"]) for t in np.arange(.3, d - .3, 1.05 - .4 * r["power"])]
        if r["night"] and r["grade"] == "dark": out.append((s["id"], 0, "wind", .5)); i % 2 == 0 and out.append((s["id"], d * .62, "creak", .28))
        if i + 1 < len(R) and R[i + 1]["kind"] in ("scary", "chase") and r["kind"] not in ("scary", "chase"): out.append((s["id"], max(0, d - 1.1), "rise", .5))
    return out
