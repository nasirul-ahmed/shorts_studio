"""Music and sound effects. Everything in lib/score.py can be used here. T[id] = (start, end) of a shot, a(id) = its start."""


def music(T, a, pop4):
    m = M(60); sn = ['I', 'I', 'V', 'V']; tune = [(1, 0), (1, 4), (1, 7), (1, None), (1, 6), (1, 7), (2, 4), (1, 2), (1, 5), (1, 9), (1, None), (1, 7), (1, 5), (2, 2)]
    z = a('B5'); m.strum(0, z, sn, 45, 78); m.bass(0, z, sn, 32, 92, (0, .5, 1, 1.5)); m.mel(0, z, 71, 84, 12, tune); m.mel(0, z, 12, 70, 24, tune)
    t = 0
    while t < z: m.n('drums', t, .05, 76, 52); m.n('drums', t + .25, .05, 77, 44); m.n('drums', t + .5, .05, 39, 46); t += .5 if False else 1
    y = a('B7'); g = ['i', 'VI', 'iv', 'V']; m.pad(z, y, g, 61, 78, -12); m.bass(z, y, g, 58, 104, (0, .5, 1, 1.5)); m.arp(z, y, g, 45, 84, .25); [m.n('drums', z + .5 * k, .1, 47 if k % 2 else 41, 92) for k in range(int((y - z) * 2))]
    x = a('B8'); q = ['IV', 'V', 'I', 'I']; m.arp(y, x, q, 0, 66, .25, 0); m.pad(y, x, q, 48, 58); m.mel(y, x, 73, 72, 12, [(4, 9), (4, 11), (4, 12), (4, 7)])
    e = a('B8') + 2.9; m.strum(x, e, sn, 45, 78); m.bass(x, e, sn, 32, 92, (0, .5, 1, 1.5)); m.mel(x, e, 70, 84, 0, tune)
    [m.n(p, e + .05, .7, n, 104) for p in (61, 48) for n in (48, 54, 60, 66)]; m.n('drums', e + .05, .1, 49, 90); [m.n(71, e + 1.1 + i * .16, .15, 72 - i, 92) for i in range(4)]; m.end(e + 1.75, 45)
    return m


def sfx(S, x, P, say, fin, steps, UP, SP):
    P('B1', boing(140, .8), 1.75, .8); P('B1', slide(250, 800, .4), 1.72, .4); P('B2', whoosh(x, .35), .1, .4); [P('B2', pop(1100, .05), q, .18) for q in (.6, 1.0, 1.4, 1.8, 2.2)]
    for i in (0, 1): P('B3', boing(150 - 25 * i, .8), fin('B3', i), .9); P('B3', slide(220, 900 + 200 * i, .4), fin('B3', i) - .05, .5)
    P('B4', bells(x, [79, 86], .05), .25, .7); P('B4', knock(x, 420), .25, 1); P('B4', bells(x, SP, .12), .6, .22)
    for i, q in enumerate((.35, .95, 1.55)): P('B5', thud(52 - 4 * i, .8), q, 1.2); P('B5', puff(x, .5), q, .4); P('B5', slide(200, 520, .3), q, .3)
    steps('B5', .1, 3, .13, .15); [P('B6', slide(2300 + 300 * (i % 2), 2900, .09), .3 + i * .33, .1, .4 * (-1) ** i) for i in range(8)]; P('B6', whoosh(x, .8), .4, .25); P('B6', pop(600), 1.7, .5); z = fin('B7', 1) - .05
    P('B7', slide(1300, 220, .75), z, .7); P('B7', thud(75), z + .72, .7); P('B7', puff(x, .5), z + .6, .5); steps('B7', z + .75, z + 1.25, .11, .3); P('B7', bells(x, UP, .08), z + 1.2, .5)
    e = fin('B8', 0) + .1; P('B8', boing(110, 1), e, 1.1); P('B8', slide(180, 1100, .45), e - .02, .6); P('B8', knock(x, 420), e + .18, 1); P('B8', bells(x, [79, 86], .05), e + .18, .6)
