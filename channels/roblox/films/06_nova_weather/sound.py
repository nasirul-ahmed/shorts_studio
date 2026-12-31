"""Music and sound effects. Everything in lib/score.py can be used here. T[id] = (start, end) of a shot, a(id) = its start."""


def music(T, a, pop4):
    m = M(62); end = T['S10'][1]; sn = ['I', 'I', 'V', 'V']; dark = ['i', 'VI', 'iv', 'V']; y = a('S5') + 2.6
    m.strum(0, y, sn, 45, 76); m.bass(0, y, sn, 32, 90, (0, .5, 1, 1.5)); m.drums(0, y, 68); m.mel(0, y, 11, 84, 12, HOOK); m.mel(a('S3'), a('S5'), 71, 66, 12, HOOK)
    m.pad(y, a('S7'), dark, 48, 74, -12); m.bass(y, a('S7'), dark, 58, 96, (0, 1)); m.arp(a('S6'), a('S7'), dark, 45, 78, .25)
    sad = ['vi', 'IV', 'I', 'V']; m.arp(a('S7'), a('S9'), sad, 0, 64, .5, 0); m.pad(a('S7'), a('S9'), sad, 48, 54); m.mel(a('S8'), a('S9'), 73, 66, 12, [(4, 9), (4, 7), (4, 4), (4, 2)])
    w = ['IV', 'I', 'ii', 'V']; m.pad(a('S9'), a('S10'), w, 48, 66); m.arp(a('S9'), a('S10'), w, 0, 74, .25); m.bass(a('S9'), a('S10'), w, 32, 76, (0, 1))
    z = a('S10'); m.strum(z, end, sn, 45, 80); m.bass(z, end, sn, 32, 94, (0, .5, 1, 1.5)); m.drums(z, end, 78); m.mel(z, end, 11, 92, 12, HOOK)
    return m


def sfx(S, x, P, say, fin, steps, UP, SP):
    P('S1', whoosh(x, .35), .25, .3); P('S1', pop(420), 1.75, .8); P('S1', bells(x, UP, .06), 1.8, .5); [P('S1', pop(1500, .03), 2.4 + i * .19, .16) for i in range(7)]
    e = fin('S2', 0); P('S2', bells(x, [91, 96], .07), e, .5); P('S2', slide(900, 300, .4), e + .05, .35); P('S2', puff(x, .25), e + .5, .8)
    [P('S3', puff(x, .22), .15 + i * .24, .4, (i % 3 - 1) * .5) for i in range(13)]; [P('S3', boing(260 + 30 * (i % 3), .3), .4 + i * .7, .22) for i in range(4)]
    [P('S4', puff(x, .22), .1 + i * .4, .4, (i % 3 - 1) * .5) for i in range(8)]; P('S4', boing(190, .6), fin('S4', 0) * .45, .6)
    t = fin('S5', 0) * .6; [P('S5', pop(700 + 120 * (i % 3), .06), t - .3 + i * .13, .35, .6 * (-1) ** i) for i in range(9)]; P('S5', slide(600, 120, 1), t + .4, .5); P('S5', thud(50, .8), t + 1.2, .8)
    t = fin('S6', 0) * .62; [P('S6', slide(900, 250, .3), t + i * .16, .35) for i in range(5)]; [P('S6', thud(80, .3), t + .32 + i * .16, .5) for i in range(5)]; P('S6', thud(44, 1.1), .05, .9); [P('S6', pop(1500, .03), t + .7 + i * .1, .14) for i in range(12)]
    steps('S7', .05, 1, .3, .35); [P('S7', pop(1500, .03), .1 + i * .13, .14) for i in range(20)]; P('S7', whoosh(x, .3), .95, .5); [P('S8', pop(1500, .03), .1 + i * .14, .13) for i in range(26)]; P('S8', pop(820, .07), fin('S8', 0) + .1, .3)
    P('S9', bells(x, UP + SP, .1), .4, .6); P('S9', whoosh(x, 1), .4, .25); P('S9', pop(620), 1.7, .3); P('S9', pop(700), 1.95, .3)
    e = fin('S10', 0); P('S10', slide(1400, 420, 1.6), e * .55, .3); moo = np.concatenate([np.linspace(165, 205, int(.25 * SR)), np.linspace(205, 145, int(.75 * SR))]); P('S10', (osc(moo) + .5 * osc(2 * moo) + .3 * osc(3 * moo)) * np.sin(np.pi * np.linspace(0, 1, len(moo))) ** .5, min(e + .1, S['S10']['t1'] - S['S10']['t0'] - 1.05), .45)
