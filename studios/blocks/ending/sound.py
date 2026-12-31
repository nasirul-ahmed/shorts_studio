"""Music and sound effects. Everything in lib/score.py can be used here. T[id] = (start, end) of a shot, a(id) = its start."""


def music(T, a, pop4):
    m = M(62); c = ['I', 'IV', 'V']; m.strum(0, 3.5, c, 24, 84, 1.25); m.bass(0, 3.5, c, 33, 100, (0, .5, .75), 1.25); m.drums(0, 3.5, 90, True); m.mel(0, 3.5, 11, 100, 12, [(1, 0), (1, 4), (1, 7), (2, 12), (1, 9), (2, 7), (1, 5), (1, 9), (1, 12), (2, 14), (1, 12), (2, 11)]); m.pad(0, 3.5, c, 61, 60, 0, 1.25); m.end(3.5, 24, 104)
    return m


def sfx(S, x, P, say, fin, steps, UP, SP):
    P('O1', whoosh(x, .6), 0, .5); P('O1', boing(180, .6), .4, .5); P('O1', bells(x, SP, .06), .9, .4); P('O1', pop(320, .12), 2.4, 1); P('O1', bells(x, [100, 100, 100, 103], .1), 2.5, .7); P('O1', pop(700), 2.5, .5)
