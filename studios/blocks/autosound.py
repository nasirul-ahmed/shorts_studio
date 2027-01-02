"""Sound effects for films without their own sound.py. The music is in soundtrack.py.
Effects come from cues.json: the engine writes there which action happens at which second."""
import json

import numpy as np

from core.sound import bells, boing, knock, osc, pop, puff, slide, whoosh
from studios.blocks.score import T_, riser, thud
from studios.blocks import soundtrack

MUSIC = soundtrack.KINDS


def music(shots, name, cast=None, sets=None): return soundtrack.compose(shots, name, cast, sets)


def balance(a, tl, sr): return soundtrack.balance(a, tl["shots"], sr, tl.get("cast"), tl.get("sets"))


# the sound behind each cue name. x makes noise, i changes a little each time so repeated sounds don't feel like a machine
UP, SP = [84, 88, 91, 96, 100, 103], [96, 100, 103, 108]
hiss = lambda x, d, lo, hi, a=6: x.noise(d, lo, hi) * np.exp(-T_(d) * a)
SOUNDS = {
    "step": lambda x, i: knock(x, 150 + 30 * (i % 2)), "tiptoe": lambda x, i: knock(x, 420 + 60 * (i % 2)) * .7, "giant": lambda x, i: thud(46, .5), "land": lambda x, i: thud(75, .25), "thud": lambda x, i: thud(52, .6), "boom": lambda x, i: thud(40, 1.1), "whoosh": lambda x, i: whoosh(x, .45), "pop": lambda x, i: pop(520 + 70 * (i % 4)), "boing": lambda x, i: boing(170 + 25 * (i % 3), .55), "clap": lambda x, i: np.concatenate([hiss(x, .15, 900, 5200, 38) for _ in range(9)]), "clap1": lambda x, i: hiss(x, .22, 700, 6000, 26), "cheer": lambda x, i: bells(x, UP, .06), "party": lambda x, i: bells(x, UP + SP, .05), "slap": lambda x, i: hiss(x, .16, 500, 4200, 32),
    "laugh": lambda x, i: np.concatenate([slide(620 - 40 * k, 430, .11) * .8 for k in range(5)]), "cry": lambda x, i: np.concatenate([slide(760, 520, .4), slide(700, 430, .5)]) * .6, "gasp": lambda x, i: slide(420, 900, .22), "shiver": lambda x, i: np.concatenate([knock(x, 700) for _ in range(9)]) * .6, "sigh": lambda x, i: slide(520, 260, .7) * .6, "sneeze": lambda x, i: hiss(x, .4, 900, 7000, 9), "wobble": lambda x, i: slide(520, 380, .8) * .7, "freeze": lambda x, i: bells(x, [103, 98, 94], .05), "rattle": lambda x, i: np.concatenate([knock(x, 330 + 90 * (k % 2)) for k in range(8)]), "knock": lambda x, i: knock(x, 210), "fall": lambda x, i: slide(1200, 260, .6), "slip": lambda x, i: slide(420, 1300, .3), "crunch": lambda x, i: hiss(x, .16, 1200, 5000, 20), "gulp": lambda x, i: slide(240, 460, .13), "type": lambda x, i: np.concatenate([knock(x, 900 + 200 * (k % 3)) for k in range(12)]) * .6, "scribble": lambda x, i: np.concatenate([hiss(x, .12, 2500, 7000, 14) for _ in range(9)]) * .6, "dig": lambda x, i: hiss(x, .35, 400, 2600, 10), "strain": lambda x, i: slide(150, 250, .9), "strum": lambda x, i: bells(x, [60, 64, 67, 72], .03), "sing": lambda x, i: bells(x, [76, 79, 83, 79], .3), "snore": lambda x, i: np.concatenate([slide(95, 150, .6), slide(320, 210, .5) * .4]), "aww": lambda x, i: bells(x, [79, 84, 88], .1), "magic": lambda x, i: bells(x, SP, .05), "sparkle": lambda x, i: bells(x, [96, 103, 108], .07), "grow": lambda x, i: slide(200, 900, .6), "shrink": lambda x, i: slide(900, 200, .6), "puff": lambda x, i: puff(x, .5), "splash": lambda x, i: hiss(x, .7, 500, 6000, 6), "coins": lambda x, i: bells(x, [100, 103, 108, 103, 108, 112], .08), "powerdown": lambda x, i: slide(500, 60, .8), "powerup": lambda x, i: slide(80, 620, .6), "rumble": lambda x, i: x.noise(.8, 40, 180) * np.exp(-T_(.8) * 3) * 2, "thunder": lambda x, i: x.noise(1.6, 40, 500) * np.exp(-T_(1.6) * 2.4) * 2.2, "ghost": lambda x, i: osc(np.interp(T_(1.5), [0, .5, 1.5], [420, 690, 300]) * (1 + .035 * np.sin(T_(1.5) * 34))) * np.sin(np.pi * T_(1.5) / 1.5) ** 1.2 * .75 + x.noise(1.5, 500, 1800) * np.sin(np.pi * T_(1.5) / 1.5) * .25, "sting": lambda x, i: sum(osc(f * (1 - .03 * T_(1.5))) * g for f, g in ((55, 1), (58.3, .8), (110, .6), (116.5, .5), (622, .22), (659, .22), (933, .14))) * np.exp(-T_(1.5) * 2.6) + x.noise(1.5, 200, 5000) * np.exp(-T_(1.5) * 16) * .9, "hit": lambda x, i: thud(44, .9) + x.noise(.9, 300, 4000) * np.exp(-T_(.9) * 14) * .6, "heart": lambda x, i: np.concatenate([thud(50, .16), np.zeros(int(.06 * 48000)), thud(44, .2) * .7]), "scratch": lambda x, i: np.concatenate([x.noise(.1, 700, 3000), x.noise(.09, 1400, 6000), x.noise(.16, 500, 2400) * np.exp(-T_(.16) * 12)]), "creak": lambda x, i: osc(np.interp(T_(.9), [0, .3, .6, .9], [210, 330, 260, 390])) * (.4 + .6 * (np.sin(T_(.9) * 190) > 0)) * np.sin(np.pi * T_(.9) / .9) * .5, "rise": lambda x, i: riser(x, 1.1), "bird": lambda x, i: np.concatenate([slide(2300 + 200 * (k % 2), 3000, .1) for k in range(4)]) * .5,
}


def sfx(shots, cues, x, P, story=None):
    n = 0; cast, sets = story or ({}, {})
    for id_, t, name, g in soundtrack.hits(shots, cast, sets):
        s = next(q for q in shots if q["id"] == id_); P(id_, x.noise(s["t1"] - s["t0"], 120, 700) * .5 if name == "wind" else SOUNDS[name](x, n), t, g * (.35 if name == "wind" else .8), 0)
    for s in shots:
        d = s["t1"] - s["t0"]
        for name, t, g in cues.get(s["id"], []):
            if t >= d: continue
            if name in ("rain", "wind"): P(s["id"], x.noise(d, *((900, 7000) if name == "rain" else (150, 900))) * .5, 0, g * .35); continue
            if name in SOUNDS: P(s["id"], SOUNDS[name](x, n), max(0, t), g * .8, .3 * (-1) ** n); n += 1


def cues(work):
    f = work / "cues.json"; return json.loads(f.read_text("utf-8")) if f.exists() else {}


__all__ = ["MUSIC", "music", "sfx", "cues"]
