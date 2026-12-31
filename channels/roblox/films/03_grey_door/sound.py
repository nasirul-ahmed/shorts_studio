"""Music and sound effects. Everything in lib/score.py can be used here. T[id] = (start, end) of a shot, a(id) = its start."""


def music(T, a, pop4):
    m = M(57); g = ['i', 'VI', 'VII', 'v']; z = a('C3'); m.arp(0, z, g, 10, 84, .25, 24); m.pad(0, z, g, 89, 70); m.bass(0, z, g, 33, 84, (0, 1)); m.drums(0, z, 58, hat=False)
    y = a('C6'); u = ['VI', 'VII', 'i', 'VII']; m.pad(z, y, u, 61, 68, 0, 1); m.strum(z, y, u, 27, 82, 1); m.bass(z, y, u, 33, 102, (0, .25, .5, .75), 1); m.drums(z, y, 90, True); m.arp(z, y, u, 11, 76, .125, 24, 1)
    x = a('C8'); m.pad(y, x, ['i', 'i', 'iv', 'i'], 48, 50, -12); m.pad(y, x, ['i', 'i', 'iv', 'i'], 89, 62); [m.n('drums', y + k + o, .1, 36, 74) for k in range(int(x - y)) for o in (0, .22)]; m.mel(y, x, 10, 72, 24, [(4, 0), (4, 3), (4, 2), (4, None), (4, 7), (4, 8), (8, 7)])
    m.root = 60; w = ['IV', 'V', 'I', 'vi']; q = a('C9'); e = T['C9'][1]; m.pad(x, q, w, 52, 78); m.pad(x, q, w, 48, 66, 12); m.arp(x, q, w, 46, 74, .125, 12); m.bass(x, q, w, 32, 78, (0,)); n = ['I', 'V', 'vi', 'IV', 'I']; f0 = e - .9; m.arp(q, f0, n, 0, 78, .25, 0); m.pad(q, f0, n, 48, 70); m.bass(q, f0, n, 32, 80, (0, 1)); m.mel(q, f0, 73, 82, 12, HOOK); m.mel(q, f0, 8, 62, 24, HOOK); m.end(f0, 0, 80)
    return m


def sfx(S, x, P, say, fin, steps, UP, SP):
    steps('C1', 0, .7, .17, .25); [(P('C1', thud(90 + 20 * i), .1 + .3 * i, .6), P('C1', bells(x, [84 + 4 * i, 91 + 4 * i], .05), .12 + .3 * i, .5)) for i in range(3)]; P('C2', whoosh(x, .4), 0, .35); [P('C2', pop(900, .05), q, .2) for q in (.2, .7, 1.2, 1.7, 2.2)]
    P('C3', whoosh(x, .35), -.15, .35); [P('C3', bells(x, [int(r.choice([96, 100, 103, 105, 108]))], .05), q, .13 if q < 1.7 else .25, r.uniform(-.6, .6)) for q in np.arange(.1, 2.3, .13)]; P('C4', whoosh(x, .4), -.1, .6); P('C4', bells(x, UP, .06), .1, .4); [P('C4', puff(x, .12), q, .6) for q in (.7, 1.15, 1.5)]; P('C5', whoosh(x, .4), 0, .4); P('C5', pop(500), .15, .5)
    steps('C6', .1, 1.4, .2, .28); P('C6', whoosh(x, .4), .45, .35); e = fin('C7', 0)
    for q in (.02, .16, .3, e + .1, e + .26, e + .42): P('C7', knock(x, 130) + np.pad(thud(95, .12), (0, max(0, 0))), q, 1.7)
    P('C8', slide(260, 190, .8), .1, .3); P('C8', knock(x, 300), .05, .7); P('C8', riser(x, 1.0), .1, .5); P('C8', bells(x, UP + SP, .09), .9, .7); steps('C8', 1.1, 2.1, .1, .22); [P('C8', slide(620, 380, .13), q, .7) for q in (2.3, 2.6)]; P('C8', whoosh(x, .7), 3.0, .6); P('C9', bells(x, SP, .12), .1, .5); [P('C9', slide(640, 400, .12), q, .5) for q in (2.4, 2.65)]; [P('C9', slide(2500, 3000, .1), q, .08, .5) for q in (.6, .9, 3, 3.3)]
