"""Sounds for the handmade look: the first engine's sounds, plus paper, tape and footsteps for the new actions."""
import numpy as np

from core.sound import SR, T, bells, boing, knock, pop, puff, slide, whoosh
from studios.cardboard.effects import effects as first


def rustle(x, d=.18): t = T(d); return x.noise(d, 1800, 7500) * np.exp(-t * 16) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 47 * t)))
def snip(x): t = T(.09); return x.noise(.09, 3000, 9000) * (np.exp(-t * 90) + .7 * np.exp(-np.abs(t - .05) * 160))
def rip(x, d=.3): t = T(d); return x.noise(d, 1500, 8000) * np.sin(np.pi * t / d) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 70 * t)))
def clap(x): t = T(.07); return x.noise(.07, 900, 4200) * np.exp(-t * 70)


def effects(tl, n, folder):
    for s in tl["shots"]: s["cast"], s["props"], s["fx"] = s.get("cast") or [], s.get("props") or [], s.get("fx") or []
    x = first(tl, n, folder); from core.sound import Fx
    f = Fx(n, folder); f.cache = {}; put = f.put; say = [(q["t0"], q["t1"]) for q in tl["talk"]]
    for s in tl["shots"]:
        t, d = s["t0"], s["t1"] - s["t0"]
        for c in s["cast"]:
            p = f.r.uniform(-.3, .3)
            for i, q in enumerate([{**c, "at": 0}, *(c.get("then") or [])]):
                a = t + float(q.get("at") or 0); e = t + d; beats = c.get("then") or []
                if i < len(beats): e = t + float(beats[i]["at"])
                do, L = q.get("do"), e - a; rep = lambda step, snd, g, o=.1: [put(snd(k), a + o + k * step, g, p) for k in range(int(max(0, L - o) / step))]
                if q.get("to") or do in ("walk", "run") or c.get("enter") == "walk_in" and i == 0: step = .2 if do == "run" else .31; [put(rustle(f, .09) * .5 + np.pad(knock(f, 210 if k % 2 else 240), (0, 0))[:int(.09 * SR)] * .5, a + k * step, .22, p) for k in range(int(min(L, 2.2) / step))]
                if do == "clap": rep(.42, lambda k: clap(f), .5)
                if do == "craft": rep(.5, lambda k: snip(f) if k % 3 else rip(f), .32)
                if do == "knock": rep(.42, lambda k: knock(f, 260), .6)
                if do in ("stir", "sweep", "paint"): rep(.5, lambda k: rustle(f, .25), .25)
                if do == "eat": rep(.55, lambda k: rip(f, .1), .22, .3)
                if do == "stomp": rep(.42, lambda k: knock(f, 90), .6)
                if do == "fall_over": put(slide(900, 260, .35), a + .05, .25, p); put(knock(f, 95), a + .45, .9, p)
                if do in ("gasp",): put(slide(300, 760, .2), a + .1, .22, p)
                if do in ("hug", "show", "hold_up", "bow"): put(rustle(f, .3), a + .15, .3, p)
                if q.get("take") or q.get("put") or q.get("give"): put(rustle(f), a + .3, .5, p); put(pop(330, .07), a + .33, .35, p)
                if q.get("emote"): put(pop(760, .08), a + .05, .4, p); put(bells(f, [96, 103] if q["emote"] in ("idea", "star", "heart") else [88], .09), a + .07, .3)
        for c in s["props"]:
            do = c.get("do")
            if do == "build": [(put(rustle(f), t + .2 + k * d * .72 / 7, .45), put(knock(f, 180 + 20 * k), t + .42 + k * d * .72 / 7, .5)) for k in range(7)]; put(bells(f, [84, 88, 91, 96], .06), t + d * .9, .4)
            if do == "become": put(rip(f, .5), t + d * .5 - .5, .4); put(pop(240, .18), t + d * .5, .9); put(puff(f, .5), t + d * .5, .4); put(bells(f, [88, 91, 96, 100], .06), t + d * .5 + .1, .45)
            if do == "vanish": put(pop(300, .15), t + d * .5, .8); put(puff(f, .5), t + d * .5, .4)
            if do == "sneeze": put(slide(300, 900, d * .5), t + .1, .14); put(puff(f, .6), t + d * .55, .9); put(slide(700, 180, .5), t + d * .55, .32)
            if do == "fall": put(knock(f, 100), t + .8, .9)
            if do == "wobble": [put(knock(f, 200), t + k * .6, .2) for k in range(int(d / .6))]
            if c.get("to"): [put(rustle(f, .12), t + .2 + k * .25, .22) for k in range(int(d * .65 / .25))]
        for q in s["fx"]:
            if q == "pop": put(pop(260, .16), t + .35, .9); put(bells(f, [96, 91, 88, 84], .07), t + .4, .4)
            if q == "rain": [put(pop(f.r.uniform(900, 1700), .03), t + k * .07, .06, f.r.uniform(-.7, .7)) for k in range(int(d / .07))]
            if q == "dust": put(puff(f, .5), t + .15, .5)
    return x + f.bus
