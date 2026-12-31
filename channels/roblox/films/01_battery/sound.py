"""Music and sound effects. Everything in lib/score.py can be used here. T[id] = (start, end) of a shot, a(id) = its start."""


def music(T, a, pop4):
    m = M(62); m.strum(0, a('A3'), pop4); m.bass(0, a('A3'), pop4, pat=(0, .75, 1, 1.5)); m.drums(0, a('A3'), 76); m.mel(0, a('A3'), 11, 88, 12, HOOK); m.arp(0, a('A3'), pop4, 45, 60)
    sad = ['vi', 'IV', 'I', 'V']; m.arp(a('A3'), a('A6'), sad, 0, 62, .5, 0); m.pad(a('A3'), a('A6'), sad, 48, 50); m.bass(a('A3'), a('A5'), sad, 32, 66, (0,)); m.mel(a('A5'), a('A6'), 73, 66, 12, [(4, 9), (4, 7), (4, 4), (4, 2)])
    w = ['IV', 'I', 'ii', 'V']; m.pad(a('A6'), a('A8'), w, 48, 66); m.arp(a('A6'), a('A8'), w, 0, 70, .25); m.arp(a('A6') + 1.2, a('A8'), w, 8, 58, .25, 24); m.bass(a('A6'), a('A8'), w, 32, 72, (0, 1))
    t = a('A7') + 1.3; k = 0
    while t < a('A8') - .02: m.n('drums', t, .05, 38, 30 + 9 * k * .6); t += .125; k += 1
    z = a('A8'); e = T['A8'][1]; m.n('drums', z, .1, 49, 100); m.strum(z, e, pop4, 24, 84); m.pad(z, e, pop4, 48, 76, 12); m.pad(z, e, pop4, 61, 64); m.bass(z, e, pop4, 33, 100, (0, .5, .75, 1, 1.5)); m.drums(z, e, 92, True); m.mel(z, e, 11, 100, 12, HOOK); m.mel(z, e, 56, 70, 0, HOOK)
    return m


def sfx(S, x, P, say, fin, steps, UP, SP):
    [P('A1', pop(420 + 70 * i), .1 + i * .07, .4, (i % 3 - 1) * .4) for i in range(8)]; P('A1', slide(500, 180, .35), 1.7, .4)
    P('A2', whoosh(x, .4), -.1, .4); P('A2', boing(210), .5, .5); P('A2', bells(x, UP, .06), .55, .55); P('A2', thud(80), 1.35, .6); P('A2', pop(700), .5, .5)
    [P('A3', pop(900, .05), q, .16) for q in np.arange(.3, 3.4, .6)]; P('A3', slide(700, 300, .5), 1.0, .22); P('A4', whoosh(x, .35), 0, .4); steps('A4', .7, 1.5, .1, .25); P('A4', slide(600, 250, .5), 2.0, .25)
    steps('A5', .1, 1.7, .32, .3); [P('A5', pop(700, .05), q, .22) for q in (.2, .5, .9, 1.3)]; P('A5', slide(520, 110, .8), 1.75, .5); P('A5', thud(70), 1.8, .5)
    steps('A6', 0, .7, .16, .3); P('A6', bells(x, SP + UP, .09), 1.35, .5); P('A6', bells(x, [88, 95], .1), 2.55, .6); P('A6', slide(500, 180, .5), 2.7, .25); P('A7', whoosh(x, .3), .5, .3); P('A7', riser(x, 1.95), 1.5, .8); [P('A7', pop(500 + 60 * i, .05), 1.6 + 1.35 * (i / 14) ** .7, .28) for i in range(14)]
    P('A8', thud(55, .8), 0, 1); P('A8', puff(x, .7), 0, .6); P('A8', bells(x, UP + SP, .06), .05, .8); P('A8', whoosh(x, .7), 0, .5); P('A8', thud(90), 3.78, .5); [P('A8', boing(200 + 20 * i, .35), 3.9 + i * .3, .22) for i in range(3)]; P('A8', bells(x, SP, .08), 3.85, .4)
