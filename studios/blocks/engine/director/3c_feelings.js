/* ================= director: strong feelings =================
   A feeling is more than a face. kick = what the body does in the first moment (v = seconds since it began), legs = the knees, sweat = drops at the head.
   A new feeling here is at once a word for story.json. Its music is in soundtrack.py (FEEL). */
{
  const A = AVATAR, bump = (v, d) => v > 0 && v < d ? sin(PI * v / d) : 0, fall = (v, d) => v > 0 ? 1 - ez(sg(v, 0, d)) : 0;
  const M = (f, o = {}) => ({ f, L: [0, .12], R: [0, .12], h: [0, 0, 0], b: [0, 0, 0], ...o });
  const jumpBack = (y, lean) => (P, v) => { P.y += y * bump(v, .3) * P.s; P.b[0] -= lean * fall(v, .55); P.h[0] -= lean * .5 * fall(v, .4); };
  Object.assign(Dir.moods, {
    terrified: M({ mouth: 'scream', eyes: 'terror', tilt: 1.5, up: 1.2 }, { L: A ? [-.55, .62] : [-1.9, .3], R: A ? [-.55, .62] : [-1.9, .3], h: [-.1, 0, 0], b: [-.2, 0, 0], shake: .045, legs: .13, sweat: 1, kick: jumpBack(.34, .3) }),
    panicked: M({ mouth: 'open', eyes: 'terror', tilt: 1.3, up: 1.1 }, { L: [-2.5, .5], R: [-2.5, .5], b: [-.05, 0, 0], shake: .02, legs: .2, flail: .5, sweat: 1, kick: jumpBack(.2, .15) }),
    shocked: M({ mouth: 'scream', eyes: 'terror', up: 1.3 }, { L: [-.5, .75], R: [-.5, .75], h: [-.14, 0, 0], b: [-.16, 0, 0], kick: jumpBack(.3, .28) }),
    furious: M({ mouth: 'open', eyes: 'cool', tilt: -1.7, up: -.7 }, { L: [-.35, .42], R: [-.35, .42], h: [.14, 0, 0], b: [.2, 0, 0], shake: .026, kick: (P, v) => { P.b[0] += .3 * bump(v, .35); P.y += .12 * bump(v, .22) * P.s; } }),
    nervous: M({ mouth: 'flat', eyes: 'wide', tilt: 1, up: .5, look: [.7, 0] }, { L: [-.75, -.3], R: [-.75, -.3], b: [.05, 0, 0], shake: .008, legs: .05, sweat: 1 }),
    relieved: M({ mouth: 'smile', eyes: 'shut', tilt: .6, up: .3 }, { L: [-.1, .2], R: [-.1, .2], h: [-.12, 0, .05], b: [.05, 0, 0], slow: .7, kick: (P, v) => { P.y -= .07 * bump(v, .7) * P.s; P.b[0] += .18 * bump(v, .9); } }),
    determined: M({ mouth: 'flat', tilt: -1.1, up: -.2 }, { L: [-.15, .38], R: [-.15, .38], h: [.07, 0, 0], b: [.1, 0, 0], kick: (P, v) => { P.b[0] += .16 * bump(v, .3); } }),
    mischievous: M({ mouth: 'smirk', eyes: 'cool', tilt: -.9, up: .5, look: [.6, 0] }, { L: [-1.0, -.38], R: [-1.05, -.34], h: [.08, 0, .1], b: [.1, 0, 0], bob: .02, rate: 7 }),
    embarrassed: M({ mouth: 'flat', eyes: 'shut', tilt: 1.1, up: .4 }, { L: [-.3, -.1], R: [-.3, -.1], h: [.26, .2, .06], b: [.1, 0, 0], sweat: 1 }),
    disgusted: M({ mouth: 'sad', eyes: 'cool', tilt: -.5, up: .2 }, { L: [-.9, .3], R: [-.9, .3], h: [-.08, .3, .06], b: [-.14, 0, 0], kick: jumpBack(0, .16) }),
  });
  Object.assign(Dir.moods.surprised, { kick: jumpBack(.24, .2) }); Object.assign(Dir.moods.scared, { kick: jumpBack(.14, .16), legs: .06, b: [-.13, 0, 0] }); Object.assign(Dir.moods.angry, { b: [.13, 0, 0], shake: .016, kick: (P, v) => { P.b[0] += .2 * bump(v, .3); } }); Object.assign(Dir.moods.excited, { kick: (P, v) => { P.y += .35 * bump(v, .35) * P.s; } }); Object.assign(Dir.moods.confused, { kick: (P, v) => { P.h[2] += .2 * bump(v, .5); } });
  const X = (d, run, sfx = [], o = {}) => ({ d, run, sfx, ...o }), arms = (P, v, w) => { P.L = P.L.map((q, i) => mix(q, v[i], w)); P.R = P.R.map((q, i) => mix(q, v[i], w)); }, look = (P, v) => { P.f = { ...P.f, ...v }; };
  Object.assign(Dir.acts, {
    tremble: X(2, (P, c) => { P.x += .04 * sin(c.v * 58) * c.w; P.l += .16 * sin(c.v * 47) * c.w; P.r -= .16 * sin(c.v * 47 + 1) * c.w; arms(P, [-.8, -.2], c.w); look(P, { eyes: 'terror', mouth: 'sad', tilt: 1.5 }); }, [['shiver', 0, .35], ['shiver', .5, .3]]),
    panic: X(1.8, (P, c) => { const q = c.v * 15; P.L = [mix(P.L[0], -2.6 + .5 * sin(q), c.w), mix(P.L[1], .5, c.w)]; P.R = [mix(P.R[0], -2.6 - .5 * sin(q), c.w), mix(P.R[1], .5, c.w)]; P.l += .4 * sin(q) * c.w; P.r -= .4 * sin(q) * c.w; P.y += .07 * abs(sin(q)) * c.w * P.s; look(P, { eyes: 'terror', mouth: 'scream', tilt: 1.3 }); }, [['gasp', 0, .5]]),
    jump_back: X(.6, (P, c) => { const q = 4 * c.k * (1 - c.k); P.y += .4 * q * P.s; P.z -= .0; P.b[0] -= .35 * c.w; arms(P, [-1.2, .7], c.w); look(P, { eyes: 'terror', mouth: 'o', up: 1.2 }); }, [['gasp', 0, .5], ['land', 1, .3]]),
    look_back: X(1.3, (P, c) => { P.h[1] += 1.1 * c.w; look(P, { eyes: 'wide', look: [.9, 0] }); }),
    loom: X(1.8, (P, c) => { const q = ez(c.k < .35 ? c.k / .35 : 1) * c.out; P.y += .45 * q * P.s; P.s *= 1 + .16 * q; arms(P, [-2.5, .5 + .1 * sin(c.v * 9)], q); P.b[0] += .18 * q; look(P, { eyes: 'cool', mouth: 'open', tilt: -1.5 }); }, [['ghost', 0, .6]]),
    scare: X(1, (P, c) => { const q = back(sg(c.v, 0, .16)) * c.out; P.s *= 1 + .2 * q; P.b[0] += .3 * q; arms(P, [-2.3, .7], q); look(P, { eyes: 'wide', mouth: 'scream', tilt: -1.4 }); }, [['sting', 0, .9]]),
  });
  /* a spirit fades in and out. It doesn't pop like a toy */
  for (const [n, f, s] of [['appear', c => ez(c.k), 'ghost'], ['vanish', c => 1 - ez(c.k), 'ghost']]) { const old = Dir.acts[n].run; Dir.acts[n].run = (P, c) => { if (P.ghost) { P.fade = f(c); P.y += .5 * (1 - f(c)) * P.s; } else old(P, c); }; Dir.acts[n].spirit = s; }
}
