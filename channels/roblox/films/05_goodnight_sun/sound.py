"""Music and sound effects. Everything in lib/score.py can be used here. T[id] = (start, end) of a shot, a(id) = its start."""


def music(T, a, pop4):
    m = M(62); end = T['S10'][1]; w = ['I', 'vi', 'IV', 'V']
    m.arp(0, a('S2'), w, 8, 72, .5, 12); m.pad(0, a('S2'), w, 48, 54); m.bass(0, a('S2'), w, 32, 72, (0, 1)); m.mel(0, a('S2'), 11, 80, 12, [(2, 7), (2, 4), (4, 2), (2, 4), (2, 7), (4, 9)])
    m.strum(a('S3'), a('S7'), pop4, 24, 74); m.bass(a('S3'), a('S7'), pop4, 32, 88, (0, .75, 1, 1.5)); m.drums(a('S3'), a('S7'), 66); m.mel(a('S3'), a('S7'), 71, 80, 12, HOOK)
    sad = ['vi', 'IV', 'I', 'V']; m.pad(a('S7'), a('S8'), sad, 48, 56); m.arp(a('S7'), a('S8'), sad, 0, 62, .5, 0); m.mel(a('S7') + 2, a('S8'), 73, 64, 12, [(4, 9), (4, 7), (4, 4), (4, 2)])
    m.pad(a('S8'), a('S9'), ['IV', 'V'], 48, 50); m.arp(a('S8'), a('S9'), ['IV', 'V'], 8, 66, .5, 12)
    g = ['IV', 'I', 'ii', 'V']; m.pad(a('S9'), a('S10'), g, 48, 70); m.arp(a('S9'), a('S10'), g, 46, 74, .25); m.bass(a('S9'), a('S10'), g, 32, 76, (0, 1))
    z = a('S10'); m.pad(z, end, pop4, 48, 66, 12); m.pad(z, end, pop4, 52, 52); m.arp(z, end, pop4, 8, 74, .25, 12); m.bass(z, end, pop4, 32, 80, (0, 1)); m.mel(z, end, 11, 88, 12, HOOK)
    return m


def sfx(S, x, P, say, fin, steps, UP, SP):
    [P('S1', pop(420 + 60 * i), .2 + i * .18, .3, (i % 3 - 1) * .4) for i in range(6)]; P('S1', bells(x, UP, .09), .1, .35)
    P('S2', slide(900, 240, .5), .05, .5)
    for t, f in ((.55, 120), (1.3, 150), (1.85, 180), (2.2, 210)): P('S2', boing(f, .7), t, .9 if t < 1 else .6)
    [P('S3', knock(x, 900 if i % 2 else 700), .1 + i * .5, .3) for i in range(6)]; P('S3', bells(x, [72, 72], .5), .1, .45); P('S3', whoosh(x, .3), .1, .3)
    P('S4', pop(520), .1, .4); P('S4', bells(x, [84, 91], .08), .45, .35); [P('S4', pop(300, .06), 2.05 + i * .16, .35) for i in range(3)]; P('S4', knock(x, 640), 3.4, .6); P('S4', bells(x, [88, 95], .1), 3.7, .35)
    P('S5', slide(500, 180, .5), .1, .35); P('S5', slide(220, 150, .7), 1.8, .3); P('S6', pop(480), .1, .4); k = fin('S6', 0); P('S6', pop(1300, .07), k + .2, .7); P('S6', bells(x, UP, .06), k + .3, .4); P('S6', slide(420, 200, .4), k + .75, .35)
    [P('S7', knock(x, 260 + 30 * (i % 2)), .05 + i * .2, .4) for i in range(8)]; P('S7', whoosh(x, .4), 1.6, .3); P('S7', slide(1200, 500, .5), 3.3, .25); P('S7', pop(900, .06), 4.35, .3)
    P('S8', bells(x, SP, .16), 1.2, .3); P('S9', bells(x, UP + SP, .07), .25, .7); P('S9', slide(700, 180, 1.8), 1.2, .4); P('S9', bells(x, [96, 91, 88, 84], .2), 2.0, .4)
    [P('S10', bells(x, [n], .1), .3 + i * .45, .25, .5 * (-1) ** i) for i, n in enumerate((96, 100, 103, 108, 100, 96))]; P('S10', pop(300, .06), 2.1, .35); P('S10', pop(340, .06), 2.28, .35)
