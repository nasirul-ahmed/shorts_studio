"""Which sound belongs to which action, prop and effect."""
import numpy as np

from core.sound import Fx, bells, boing, knock, pop, puff, slide, whoosh


def effects(tl, n, folder):
    x = Fx(n, folder); UP, FALL = [84, 88, 91, 96, 100, 103], [96, 91, 88, 84, 88, 91, 96]; prev = None
    for i, s in enumerate(tl["shots"]):
        t, d = s["t0"], s["t1"] - s["t0"]
        if i and s["set"] != prev:
            x.put(whoosh(x, .4), t - .15, .3)
        prev = s["set"]
        for e in s["cast"] + s["props"]:
            t0, en, do, p = t + e.get("delay", 0), e.get("enter"), e.get("do"), x.r.uniform(-.35, .35)
            if en == "pop_up": x.put(boing(210, .5), t0 + .05, .5, p); x.put(pop(420), t0 + .05, .6, p)
            if en == "drop_in": x.put(slide(1100, 350, .45), t0, .2, p); x.put(knock(x, 120), t0 + min(1, d * .4) * .62, .8, p)
            if en == "zoom_in": x.put(slide(300, 1000, .35), t0, .2, p); x.put(pop(600), t0 + .3, .5, p)
            if en in ("walk_in", "run_in"): [x.put(pop(290 if k % 2 else 350, .06), t0 + k * (.17 if en == "walk_in" else .1), .25, p) for k in range(6)]
            if en == "fly_in": x.put(slide(400, 900, .5), t0, .15, p); x.put(whoosh(x, .5), t0, .25, p)
            if do == "sneeze": x.put(slide(300, 900, d * .5), t + .1, .12); x.put(puff(x, .6), t + d * .55, .8); x.put(slide(700, 180, .5), t + d * .55, .3)
            if do == "hiccup": [x.put(slide(420, 1150, .14), t + k * .9 + .02, .45, p) for k in range(int(np.ceil(d / .9)))]
            if do in ("jump", "bounce"): [x.put(boing(190 + 25 * (k % 3), .4), t + k * (.62 if do == "jump" else .5), .32, p) for k in range(int(d / .6))]
            if do == "shake": [x.put(knock(x, x.r.uniform(170, 260)), t + k * .075, .22, p) for k in range(int(d / .075))]
            if do == "open": x.put(pop(260, .16), t + .35, 1); x.put(puff(x, .6), t + .35, .35); x.put(bells(x, UP, .06), t + .4, .5)
            if do == "fly_up": x.put(slide(250, 1400, max(.6, d - .5)), t + .5, .2, p); x.put(whoosh(x, .8), t + .5, .4, p)
            if do == "grow": x.put(slide(180, 620, .9), t + .1, .35, p)
            if do == "spin": x.put(whoosh(x, .5), t + .1, .22, p)
            if do == "eat_lollipop": [x.put(slide(500, 900, .15), t + .4 + k * .9, .15, p) for k in range(int(d / .9))]
            if do == "sleep": x.put(slide(150, 110, .7), t + .5, .2, p)
            if e.get("exit") in ("run_out", "fly_out"): x.put(slide(500, 1300, .5), t + d - .75, .18, p)
        for f in s["fx"]:
            if f == "candy_fountain": x.put(bells(x, FALL, .07), t + .4, .55); [x.put(pop(x.r.uniform(450, 1300)), t + .4 + k * .07, x.r.uniform(.1, .25), x.r.uniform(-.7, .7)) for k in range(int(max(0, d - .5) / .07))]
            if f == "sparkles": x.put(bells(x, UP, .06), t + .15, .3)
            if f == "confetti": x.put(pop(700), t + .1, .5); x.put(bells(x, FALL, .07), t + .15, .4)
            if f == "splash": x.put(pop(230, .2), t + .5, 1); x.put(puff(x, .4), t + .5, .4)
            if f == "bubbles": [x.put(pop(x.r.uniform(300, 700), .07), t + k * .33, .14, x.r.uniform(-.6, .6)) for k in range(int(d / .33))]
        if s.get("wipe"): x.put(whoosh(x, .8), s["t1"] - .4, .55); [x.put(pop(x.r.uniform(500, 1000)), s["t1"] - .35 + k * .07, .2, x.r.uniform(-.6, .6)) for k in range(9)]
        if s.get("outro"):
            x.put(whoosh(x, .8), t + .05, .4); x.put(slide(1000, 420, .8), t + .05, .15); x.put(boing(210, .5), t + .12, .5); x.put(boing(260, .4), t + .3, .3, -.4); x.put(boing(240, .4), t + .45, .3, .4)
            x.put(slide(300, 800, .28), t + 2.7, .3); x.put(knock(x, 130), t + 3.0, .9); x.put(bells(x, [96, 100, 103, 108], .08), t + 3.0, .9); x.put(pop(260, .16), t + 3.02, .8); [x.put(pop(x.r.uniform(450, 1300)), t + 3.1 + k * .06, .18, x.r.uniform(-.6, .6)) for k in range(16)]
        if s.get("subscribe"): x.put(knock(x, 120), t + .3, .7); x.put(bells(x, [96, 100], .12), t + .9, .7)
    return x.bus
