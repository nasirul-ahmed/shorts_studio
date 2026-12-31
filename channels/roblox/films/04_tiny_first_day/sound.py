"""Music and sound effects. Everything in lib/score.py can be used here. T[id] = (start, end) of a shot, a(id) = its start."""


def music(T, a, pop4):
    m = M(60); end = T['S12'][1]; sneak = ['i', 'i', 'VI', 'V']
    m.arp(0, a('S3'), sneak, 45, 74, .5, 0); m.bass(0, a('S3'), sneak, 32, 84, (0, 1)); m.pad(a('S3'), a('S4'), ['i', 'V'], 48, 66, -12); m.bass(a('S3'), a('S4'), ['i', 'V'], 58, 96, (0, 1))
    m.arp(a('S4'), a('S6'), sneak, 45, 78, .25, 0); m.bass(a('S4'), a('S6'), sneak, 32, 88, (0, 1, 1.5))
    m.mel(a('S6'), a('S7'), 9, 70, 24, [(4, 4), (4, 7), (4, 9), (4, 7)]); m.pad(a('S6'), a('S7'), ['I', 'IV'], 48, 46); m.strum(a('S7'), a('S8') + 1, ['I', 'V'], 45, 74); m.bass(a('S7'), a('S8') + 1, ['I', 'V'], 58, 98)
    sad = ['vi', 'IV', 'I', 'V']; m.pad(a('S9'), a('S10'), sad, 48, 58); m.arp(a('S9'), a('S10'), sad, 0, 62, .5, 0); m.mel(a('S9'), a('S10'), 73, 66, 12, [(4, 9), (4, 7), (4, 4), (4, 2)])
    w = ['IV', 'I', 'ii', 'V']; m.pad(a('S10'), a('S12'), w, 48, 62); m.arp(a('S10'), a('S12'), w, 0, 72, .25); m.bass(a('S10'), a('S12'), w, 32, 74, (0, 1)); m.mel(a('S11'), a('S12'), 11, 76, 12, HOOK)
    z = a('S12'); m.strum(z, end, pop4, 24, 82); m.pad(z, end, pop4, 48, 66, 12); m.bass(z, end, pop4, 33, 98, (0, .75, 1, 1.5)); m.drums(z, end, 86); m.mel(z, end, 11, 96, 12, HOOK)
    return m


def sfx(S, x, P, say, fin, steps, UP, SP):
    P('S1', slide(1100, 160, .8), .55, .45); P('S1', thud(42, 1.1), 1.35, 1.6); P('S1', puff(x, .8), 1.35, .7); P('S1', pop(760), 1.5, .4)
    P('S2', whoosh(x, 1.1), .05, .5); P('S2', slide(420, 130, 1), .15, .35)
    P('S3', thud(60, .6), .35, .8); P('S3', slide(120, 330, .9), .35, .5); P('S3', whoosh(x, .8), .4, .5); P('S3', thud(46, .7), 1.4, .8); P('S3', pop(300, .08), 1.8, .5); P('S3', pop(340, .08), 2.35, .5)
    [P('S4', knock(x, 520), .1 + .11 * i, .16, .2 * (-1) ** i) for i in range(28)]
    P('S5', whoosh(x, .35), .1, .4); steps('S5', .5, 1.5, .14, .28); P('S5', bells(x, UP, .06), fin('S5', 0) * .52 + .1, .5)
    [P('S6', slide(2300 + 300 * (i % 2), 2900, .09), .3 + i * .55, .1, .4 * (-1) ** i) for i in range(5)]
    P('S7', slide(700, 150, .8), .45, .5); P('S7', thud(38, 1.2), 1.25, 1.8); P('S7', puff(x, .8), 1.25, .7); P('S7', boing(130, .8), 1.3, .7); P('S7', knock(x, 300), 1.95, .5)
    for t in (.5, .8, 1.15, 1.7, 2.2, 2.72): P('S8', puff(x, .45), t, .6); P('S8', slide(900, 260, .22), t - .05, .5); P('S8', thud(70, .4), t, .6)
    [P('S9', slide(1300, 700, .12), .3 + i * .42, .18, .4 * (-1) ** i) for i in range(6)]
    P('S10', whoosh(x, .4), 0, .3); P('S11', whoosh(x, .8), 0, .45); P('S11', thud(52, .7), .65, .8); P('S11', pop(560), 1.1, .35, -.5); P('S11', pop(640), 1.3, .35, .5)
    h = fin('S12', 0) * .72; P('S12', bells(x, [88, 95], .1), .5, .4); P('S12', slide(1200, 200, .4), h - .4, .5); P('S12', thud(48, .9), h, 1.5); P('S12', boing(170, .7), h + .05, .7); P('S12', bells(x, UP + SP, .06), h + .35, .7)
