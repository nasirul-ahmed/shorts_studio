"""Music and sound effects. Everything in lib/score.py can be used here. T[id] = (start, end) of a shot, a(id) = its start."""


def music(T, a, pop4):
    m = M(62); end = max(t1 for _, t1 in T.values())          # 62 = the key. 57 is darker, 65 is brighter
    m.strum(0, end, pop4); m.bass(0, end, pop4, pat=(0, .75, 1, 1.5)); m.drums(0, end, 74); m.mel(0, end, 11, 88, 12, HOOK)
    return m


def sfx(S, x, P, say, fin, steps, UP, SP):
    # P(shot, sound, seconds after the shot starts, loudness, left -1 to right 1)
    P("X1", pop(500), .1, .4); P("X1", pop(600), .3, .4); P("X1", slide(500, 180, .35), 1.6, .4)
    P("X2", whoosh(x, .35), 0, .4); P("X2", boing(180), .3, .3)
    P("X3", bells(x, UP, .06), .1, .6); P("X3", puff(x, .5), .1, .5)
