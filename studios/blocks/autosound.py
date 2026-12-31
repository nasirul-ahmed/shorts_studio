"""Music and sound effects for films without their own sound.py.
Music follows "music" in each shot, or the feelings in it. Effects come from cues.json: the engine writes there which action happens at which second."""
import json

import numpy as np

from core.sound import bells, boing, knock, osc, pop, puff, slide, whoosh
from studios.blocks.score import HOOK, M, T_, riser, thud

MOODS = {"happy": "happy", "excited": "happy", "proud": "happy", "love": "warm", "shy": "warm", "sad": "sad", "crying": "sad", "tired": "calm", "sleepy": "calm", "bored": "calm", "scared": "tense", "worried": "tense", "sick": "sad", "angry": "tense", "evil": "sneaky", "smug": "funny", "confused": "funny", "surprised": None, "brave": "epic", "neutral": None}
MUSIC = ("happy", "funny", "sneaky", "sad", "warm", "calm", "tense", "scary", "epic", "magic", "none")


def moods(shot):
    on = shot.get("on"); on = on.values() if isinstance(on, dict) else []
    acts = shot.get("do") or []; acts = [acts] if isinstance(acts, dict) else acts
    return [m for m in [*(o.get("mood") for o in on if isinstance(o, dict)), *(q.get("mood") for q in shot.get("say", [])), *(a.get("mood") for a in acts)] if m]


def plan(shots):
    """One kind of music for every shot. A shot without a feeling keeps what was playing."""
    out, now = [], "funny"
    for s in shots:
        found = [MOODS[m] for m in moods(s) if MOODS.get(m)]
        now = s.get("music") or (found[-1] if found else now); out.append(now)
    return out


def play(m, kind, a, b, last):
    """Writes music of one kind from second a to b."""
    pop4, sad, dark = ["I", "V", "vi", "IV"], ["vi", "IV", "I", "V"], ["i", "VI", "iv", "v"]
    if kind == "happy": m.strum(a, b, pop4, 24, 80); m.bass(a, b, pop4, 33, 96, (0, .75, 1, 1.5)); m.drums(a, b, 80); m.mel(a, b, 11, 92, 12, HOOK)
    if kind == "funny": m.strum(a, b, ["I", "IV", "V", "I"], 45, 78); m.bass(a, b, ["I", "IV", "V", "I"], 58, 88, (0, 1)); m.drums(a, b, 58, snare=False); m.mel(a, b, 71, 78, 12, [(1, 4), (1, 7), (2, 9), (1, 7), (1, 4), (2, 2), (2, 0), (2, 4), (4, None)])
    if kind == "sneaky": m.arp(a, b, ["i", "i", "VI", "V"], 45, 76, .25, 0); m.bass(a, b, ["i", "i", "VI", "V"], 32, 90, (0, 1, 1.5))
    if kind == "sad": m.pad(a, b, sad, 48, 58); m.arp(a, b, sad, 0, 64, .5, 0); m.mel(a, b, 73, 68, 12, [(4, 9), (4, 7), (4, 4), (4, 2)])
    if kind == "warm": w = ["IV", "I", "ii", "V"]; m.pad(a, b, w, 48, 62); m.arp(a, b, w, 0, 72, .25); m.bass(a, b, w, 32, 74, (0, 1)); m.mel(a, b, 11, 70, 12, [(4, 4), (2, 7), (2, 9), (4, 7), (4, 4)])
    if kind == "calm": m.pad(a, b, ["I", "IV"], 89, 54); m.arp(a, b, ["I", "IV"], 11, 58, .5)
    if kind == "tense": m.pad(a, b, ["i", "VI"], 48, 62, -12); m.arp(a, b, ["i", "VI"], 45, 72, .25, -12); m.bass(a, b, ["i", "VI"], 32, 96, (0, .5, 1, 1.5))
    if kind == "scary": m.pad(a, b, ["i", "v"], 52, 60, -12); m.mel(a, b, 11, 58, 24, [(4, 0), (4, 3), (4, 2), (4, None)]); m.bass(a, b, ["i", "v"], 58, 84, (0,))
    if kind == "epic": m.pad(a, b, dark, 61, 84); m.pad(a, b, dark, 48, 70, 12); m.bass(a, b, dark, 58, 100, (0, .5, 1, 1.5)); m.drums(a, b, 92, k4=True)
    if kind == "magic": m.pad(a, b, ["I", "iii", "IV", "V"], 89, 58, 12); m.arp(a, b, ["I", "iii", "IV", "V"], 11, 74, .25)
    if last and kind not in ("none", "scary", "tense"): m.end(max(a, b - .5), 11, 80)


def music(T, a, pop4, shots=()):
    m = M(60); kinds = plan(shots); i = 0
    while i < len(shots):
        j = i
        while j + 1 < len(shots) and kinds[j + 1] == kinds[i]: j += 1
        play(m, kinds[i], shots[i]["t0"], shots[j]["t1"], j == len(shots) - 1); i = j + 1
    if not m.tr: m.n(0, 0, .1, 60, 1)                       # a film with "music": "none" everywhere still needs one silent note
    return m


# the sound behind each cue name. x makes noise, i changes a little each time so repeated sounds don't feel like a machine
UP, SP = [84, 88, 91, 96, 100, 103], [96, 100, 103, 108]
hiss = lambda x, d, lo, hi, a=6: x.noise(d, lo, hi) * np.exp(-T_(d) * a)
SOUNDS = {
    "step": lambda x, i: knock(x, 150 + 30 * (i % 2)), "tiptoe": lambda x, i: knock(x, 420 + 60 * (i % 2)) * .7, "giant": lambda x, i: thud(46, .5), "land": lambda x, i: thud(75, .25), "thud": lambda x, i: thud(52, .6), "boom": lambda x, i: thud(40, 1.1), "whoosh": lambda x, i: whoosh(x, .45), "pop": lambda x, i: pop(520 + 70 * (i % 4)), "boing": lambda x, i: boing(170 + 25 * (i % 3), .55), "clap": lambda x, i: np.concatenate([hiss(x, .15, 900, 5200, 38) for _ in range(9)]), "clap1": lambda x, i: hiss(x, .22, 700, 6000, 26), "cheer": lambda x, i: bells(x, UP, .06), "party": lambda x, i: bells(x, UP + SP, .05), "slap": lambda x, i: hiss(x, .16, 500, 4200, 32),
    "laugh": lambda x, i: np.concatenate([slide(620 - 40 * k, 430, .11) * .8 for k in range(5)]), "cry": lambda x, i: np.concatenate([slide(760, 520, .4), slide(700, 430, .5)]) * .6, "gasp": lambda x, i: slide(420, 900, .22), "shiver": lambda x, i: np.concatenate([knock(x, 700) for _ in range(9)]) * .6, "sigh": lambda x, i: slide(520, 260, .7) * .6, "sneeze": lambda x, i: hiss(x, .4, 900, 7000, 9), "wobble": lambda x, i: slide(520, 380, .8) * .7, "freeze": lambda x, i: bells(x, [103, 98, 94], .05), "rattle": lambda x, i: np.concatenate([knock(x, 330 + 90 * (k % 2)) for k in range(8)]), "knock": lambda x, i: knock(x, 210), "fall": lambda x, i: slide(1200, 260, .6), "slip": lambda x, i: slide(420, 1300, .3), "crunch": lambda x, i: hiss(x, .16, 1200, 5000, 20), "gulp": lambda x, i: slide(240, 460, .13), "type": lambda x, i: np.concatenate([knock(x, 900 + 200 * (k % 3)) for k in range(12)]) * .6, "scribble": lambda x, i: np.concatenate([hiss(x, .12, 2500, 7000, 14) for _ in range(9)]) * .6, "dig": lambda x, i: hiss(x, .35, 400, 2600, 10), "strain": lambda x, i: slide(150, 250, .9), "strum": lambda x, i: bells(x, [60, 64, 67, 72], .03), "sing": lambda x, i: bells(x, [76, 79, 83, 79], .3), "snore": lambda x, i: np.concatenate([slide(95, 150, .6), slide(320, 210, .5) * .4]), "aww": lambda x, i: bells(x, [79, 84, 88], .1), "magic": lambda x, i: bells(x, SP, .05), "sparkle": lambda x, i: bells(x, [96, 103, 108], .07), "grow": lambda x, i: slide(200, 900, .6), "shrink": lambda x, i: slide(900, 200, .6), "puff": lambda x, i: puff(x, .5), "splash": lambda x, i: hiss(x, .7, 500, 6000, 6), "coins": lambda x, i: bells(x, [100, 103, 108, 103, 108, 112], .08), "powerdown": lambda x, i: slide(500, 60, .8), "powerup": lambda x, i: slide(80, 620, .6), "rumble": lambda x, i: x.noise(.8, 40, 180) * np.exp(-T_(.8) * 3) * 2, "thunder": lambda x, i: x.noise(1.6, 40, 500) * np.exp(-T_(1.6) * 2.4) * 2.2, "bird": lambda x, i: np.concatenate([slide(2300 + 200 * (k % 2), 3000, .1) for k in range(4)]) * .5,
}


def sfx(shots, cues, x, P):
    n = 0
    for s in shots:
        d = s["t1"] - s["t0"]
        for name, t, g in cues.get(s["id"], []):
            if t >= d: continue
            if name in ("rain", "wind"): P(s["id"], x.noise(d, *((900, 7000) if name == "rain" else (150, 900))) * .5, 0, g * .35); continue
            if name in SOUNDS: P(s["id"], SOUNDS[name](x, n), max(0, t), g * .8, .3 * (-1) ** n); n += 1


def cues(work):
    f = work / "cues.json"; return json.loads(f.read_text("utf-8")) if f.exists() else {}


__all__ = ["MUSIC", "music", "sfx", "cues", "plan", "osc", "riser"]
