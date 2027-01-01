// Puppets. One builder makes everybody: people, animals and the dragon. A new character is one line in CAST.
import { THREE, TAU, S, RB } from './0_shapes.js';
import { M, at, grp, joint, cut, dark, stack, roll, ball, slab, pleatRing, tape, pin, bake, shade } from './1_craft.js';
const { sin, cos, PI, min, max } = Math, INK = '#33211d';

/* ---------- paper faces. Like a real puppet, a face is a set of parts that are swapped. ---------- */
function eye(r, pr, iris, skin) {
  const E = joint(), open = joint(dark(S.ell(r + .016, r * 1.12 + .016), .02, INK), at(dark(S.ell(r, r * 1.12), .03, '#fffdf8'), 0, 0, .008));
  const pu = joint(dark(S.ell(pr * 1.18), .016, iris), at(dark(S.ell(pr * .84), .016, '#1b1214'), 0, 0, .01), at(dark(S.ell(pr * .32), .012, 'glow:#ffffff:.5'), -pr * .32, pr * .4, .02), at(dark(S.ell(pr * .15), .012, 'glow:#ffffff:.5'), pr * .34, -pr * .32, .02)); pu.position.z = .03; open.add(pu);
  const lidOf = (from, d) => { const p = [], R = r + .024; for (let i = 0; i <= 16; i++) { const a = from + (PI - 2 * from) * i / 16; p.push([cos(a) * R, sin(a) * R * 1.12]); } return dark(S.poly(p), d, skin); };
  const half = joint(lidOf(.12, .028)), low = joint(lidOf(-.32, .028)); half.position.z = low.position.z = .052;
  const shut = joint(dark(S.arc(r * .95, r * .24, 1.14 * PI, 1.86 * PI), .03, INK)), glad = joint(dark(S.arc(r * .98, r * .27, .13 * PI, .87 * PI), .03, INK)); shut.position.y = r * .3; glad.position.y = -r * .4;
  E.add(open, half, low, shut, glad); E.userData = { joint: true, open, pu, half, low, shut, glad, r, pr }; return E;
}
function mouths(s, c = '#7d2230') {
  const t = (w, h, y) => at(dark(S.ell(w * s, h * s), .014, '#f2808c'), 0, y * s, .012), w = (a, b, y) => at(dark(S.rr(a * s, b * s, .02), .014, '#fffdf6'), 0, y * s, .014), half = (r, sy) => dark(S.half(r * s, sy), .022, c), m = {
    smile: at(dark(S.arc(.2 * s, .048 * s, 1.13 * PI, 1.87 * PI), .022, c), 0, .13 * s, 0), flat: dark(S.rr(.2 * s, .045 * s, .02), .022, c),
    grin: at(grp(half(.22, .62), w(.34, .07, -.04)), 0, .05 * s, 0), open: at(grp(half(.2, 1.1), t(.1, .06, -.15), w(.28, .05, -.03)), 0, .06 * s, 0), laugh: at(grp(half(.27, 1.15), t(.15, .08, -.22), w(.38, .065, -.04)), 0, .09 * s, 0),
    o: grp(dark(S.ell(.1 * s, .14 * s), .022, c), t(.055, .045, -.06)), small: grp(dark(S.ell(.085 * s, .065 * s), .022, c)), frown: at(dark(S.arc(.17 * s, .045 * s, .15 * PI, .85 * PI), .022, c), 0, -.13 * s, 0),
    wobble: dark(S.poly([[-.17, .01], [-.085, .06], [0, .01], [.085, .06], [.17, .01], [.17, -.035], [.085, .012], [0, -.035], [-.085, .012], [-.17, -.035]].map(p => p.map(v => v * s))), .022, c), tongue: grp(dark(S.arc(.2 * s, .048 * s, 1.1 * PI, 1.9 * PI), .022, c), at(dark(S.rr(.13 * s, .17 * s, .06 * s), .02, '#f2808c'), .05 * s, -.2 * s, .01)) };
  const g = joint(); for (const k in m) { m[k] = joint(m[k]); g.add(m[k]); } g.userData = { joint: true, set: m }; return g;
}
/* eyes: open half low shut glad; mouth: a name above; brow up/down; tilt + worried, - cross */
export function face(a, f) {
  const u = a.userData, d = { eyes: 'open', mouth: 'smile', look: [0, 0], brow: 0, tilt: 0, ms: 1, wide: 1, ...f };
  u.eyes.forEach((e, i) => { const q = e.userData, op = d.eyes === 'open' || d.eyes === 'half' || d.eyes === 'low', lim = q.r - q.pr * .72, n = Math.hypot(...d.look) || 1, k = min(1, 1 / n); q.open.visible = op; q.half.visible = d.eyes === 'half'; q.low.visible = d.eyes === 'low'; q.half.rotation.z = (i ? -1 : 1) * d.tilt * .7; q.shut.visible = d.eyes === 'shut'; q.glad.visible = d.eyes === 'glad'; q.pu.position.x = d.look[0] * k * lim; q.pu.position.y = d.look[1] * k * lim; q.open.scale.set(d.wide, d.wide, 1); });
  const m = u.mouth.userData.set; for (const k in m) m[k].visible = k === (m[d.mouth] ? d.mouth : 'smile'); u.mouth.scale.set(d.ms, d.ms, 1);
  u.brows.forEach((b, i) => { b.position.y = b.userData.y + d.brow; b.rotation.z = (i ? -1 : 1) * d.tilt; });
}

/* ---------- hair, hats and clothes ---------- */
const cap = (w, h, c, top = .74) => at(stack(k => S.blob([[-w * 1.13 * k, -.04], [-w * 1.05 * k, .42 * k], [-.2, top * k], [.22 * k, top * k], [w * 1.07 * k, .42 * k], [w * 1.13 * k, -.04], [w * .9 * k, .14], [0, .28], [-w * .9 * k, .14]]), 5, .82, c), 0, .02, -.1);
const fringe = (pts, c, z = .385) => at(cut(S.blob(pts), .085, c), 0, .03, z);
const HAIR = {
  tuft: (c, w) => grp(cap(w, 0, c), fringe([[-.58, .18], [-.45, .5], [0, .63], [.45, .5], [.58, .18], [.42, .29], [.26, .22], [.08, .35], [-.12, .24], [-.3, .35], [-.46, .2]], c), at(cut(S.blob([[-.1, 0], [-.17, .2], [-.02, .34], [.18, .36], [.08, .22], [.12, 0]]), .1, c), 0, .66, -.02)),
  bob: (c, w) => grp(cap(w, 0, c), at(stack(k => S.blob([[-.68 * k, .2], [-.7 * k, -.34], [-.52 * k, -.44], [0, -.4], [.52 * k, -.44], [.7 * k, -.34], [.68 * k, .2], [0, .5]]), 3, .36, c), 0, 0, -.28), fringe([[-.59, .1], [-.47, .5], [0, .63], [.47, .5], [.59, .1], [.5, .2], [.25, .27], [0, .24], [-.25, .27], [-.5, .2]], c)),
  long: (c, w) => grp(cap(w, 0, c), at(stack(k => S.blob([[-.66 * k, .2], [-.74 * k, -.5], [-.6 * k, -.95], [0, -.86], [.6 * k, -.95], [.74 * k, -.5], [.66 * k, .2], [0, .5]]), 3, .3, c), 0, 0, -.33), fringe([[-.6, -.05], [-.5, .48], [0, .63], [.5, .48], [.6, -.05], [.5, .12], [.2, .4], [-.16, .2], [-.48, .1]], c)),
  bun: (c, w) => grp(HAIR.bob(c, w), at(stack(k => S.ell(.27 * k, .25 * k), 4, .4, c), 0, .8, -.12)),
  pigtails: (c, w) => grp(cap(w, 0, c), fringe([[-.58, .14], [-.46, .5], [0, .63], [.46, .5], [.58, .14], [.3, .3], [.02, .36], [-.3, .3]], c), [-1, 1].map(s => grp(at(stack(k => S.blob([[-.13 * k, .16], [.13 * k, .16], [.2 * k, -.2], [.06, -.5 * k], [-.1 * k, -.44], [-.17 * k, -.16]]), 3, .26, c), s * .8, -.02, -.1, 0, 0, s * .22), at(cut(S.ell(.1), .2, '#e8505b'), s * .73, .16, -.08)))),
  curly: (c, w) => grp(cap(w, 0, c), [[-.5, .35], [-.28, .58], [0, .66], [.28, .58], [.5, .35], [-.62, .05], [.62, .05]].map(([x, y], i) => at(stack(k => S.ell(.2 * k), 3, .5, c), x, y + .03, i % 2 ? .05 : .12)), [-.34, -.1, .16, .38].map((x, i) => at(cut(S.ell(.13), .09, c), x, .4 - i % 2 * .03, .4))),
  sides: (c, w) => grp([-1, 1].map(s => at(stack(k => S.ell(.17 * k, .24 * k), 3, .46, c), s * .58, .06, -.1)), at(stack(k => S.ell(.5 * k, .28 * k), 2, .16, c), 0, 0, -.42)),
  spiky: (c, w) => grp(cap(w, 0, c, .66), fringe([[-.58, .2], [-.44, .5], [0, .62], [.44, .5], [.58, .2], [.36, .3], [.2, .2], [.04, .32], [-.14, .2], [-.3, .32]], c), [-.42, -.2, .04, .28, .46].map((x, i) => at(cut(S.poly([[-.14, 0], [.14, 0], [.04 + x * .2, .34]]), .1, c), x, .5 - Math.abs(x) * .28, -.05 + i % 2 * .12, 0, 0, -x * .8))),
};
const WEAR = {
  glasses: u => at(grp([-1, 1].map(s => at(dark(S.ring(u.er + .055, u.er + .015), .03, '#3d3a5c'), s * u.ex, 0, 0)), dark(S.rr(u.ex * 2 - u.er * 2, .035, .01), .03, '#3d3a5c')), 0, u.ey, u.fz + .09),
  party_hat: u => at(grp(roll(.005, .3, .62, 'dots:#f4c542:#e8505b'), at(ball(.09, 'felt:#3f9fd0'), 0, .33, 0)), .06, u.top + .22, 0, 0, 0, -.12),
  crown: u => at(grp(pleatRing(.36, .32, .06, 9, '#e5ab35', .02), [...Array(7)].map((_, i) => at(grp(cut(S.poly([[-.15, -.02], [.15, -.02], [0, .32]]), .03, '#f0bb3f'), at(ball(.035, '#e8505b'), 0, .31, 0)), sin(i / 7 * TAU) * .33, .02, cos(i / 7 * TAU) * .33, 0, i / 7 * TAU, 0))), 0, u.top - .04, 0),
  chef_hat: u => at(grp(roll(.36, .36, .26, '#fbf6ec'), at(stack(k => S.cloud(.95 * k), 4, .7, '#fffaf0'), 0, .3, 0)), 0, u.top + .05, 0),
  cap: u => at(grp(at(stack(k => S.half(.55 * k, -.72), 5, .86, '#e8505b'), 0, 0, 0), at(cut(S.half(.5, 1), .06, '#c9404b'), 0, .02, .36, PI / 2.3, 0, 0)), 0, u.top - .26, 0),
  straw_hat: u => at(grp(at(cut(S.ell(.85), .06, 'corr:#e6c27a'), 0, 0, 0, -PI / 2), at(roll(.38, .44, .3, 'corr:#e6c27a'), 0, .16, 0), at(roll(.445, .45, .08, '#e8505b'), 0, .07, 0)), 0, u.top - .1, 0, -.08),
  wool_hat: u => at(grp(at(stack(k => S.half(.62 * k, -.85), 5, .95, 'felt:#3f9fd0'), 0, 0, 0), at(stack(k => S.rr(1.26 * k, .18, .08), 5, .98, 'felt:#f4f0e4'), 0, .02, 0), at(ball(.14, 'felt:#f4f0e4'), 0, .6, 0)), 0, u.top - .32, 0),
  explorer_hat: u => at(grp(at(cut(S.ell(.78, .7), .06, '#b98d52'), 0, 0, 0, -PI / 2), at(stack(k => S.half(.5 * k, -.75), 4, .8, '#c79b5d'), 0, .02, 0), at(stack(k => S.rr(1.02 * k, .09, .02), 4, .84, '#7a4f2c'), 0, .07, 0)), 0, u.top - .2, 0, -.05),
  space_helmet: u => at(grp(at(cut(S.ring(.8, .68), .12, '#f4f1ea'), 0, 0, .3), at(cut(S.ring(.84, .74), .12, '#dfe4ea'), 0, 0, .1), at(roll(.03, .03, .3, '#e8505b'), .5, .85, .1, 0, 0, -.3), at(ball(.07, '#e8505b'), .56, 1, .1)), 0, .03, 0),
  flower: u => at(grp([...Array(5)].map((_, i) => at(cut(S.ell(.085), .03, '#ee7fae'), cos(i * TAU / 5) * .1, sin(i * TAU / 5) * .1, 0)), at(cut(S.ell(.06), .05, '#f4c542'), 0, 0, .02)), u.hw * .78, u.top * .62, .32, 0, .3, 0),
  bow: u => at(grp([-1, 1].map(s => at(cut(S.blob([[0, 0], [s * .24, .15], [s * .27, -.13]]), .07, '#e8505b'), 0, 0, 0)), cut(S.ell(.06), .1, '#c9404b')), u.hw * .45, u.top - .02, .16, 0, .2, -.2),
};
const BODYWEAR = {
  scarf: (u, c = '#e8505b') => grp(at(stack(k => S.rr((u.bw + .18) * k, .17, .08), 4, u.bd + .16, 'felt:' + c), 0, u.bh - .02, 0), at(slab(.17, .46, .05, 'felt:' + c), .17, u.bh - .26, u.bd / 2 + .08, 0, 0, .08)),
  cape: (u, c = '#8a6bd1') => grp(at(cut(S.poly([[-.24, 0], [.24, 0], [.52, -u.bh - .25], [.2, -u.bh - .15], [0, -u.bh - .26], [-.24, -u.bh - .15], [-.52, -u.bh - .24]]), .03, 'felt:' + c), 0, u.bh - .02, -u.bd / 2 - .07, .14), at(ball(.05, 'pin'), 0, u.bh - .06, u.bd / 2 + .02)),
  backpack: (u, c = '#3f9fd0') => grp(at(stack(k => S.rr(.56 * k, .62 * k, .12), 4, .34, c), 0, u.bh * .55, -u.bd / 2 - .2), [-1, 1].map(s => at(slab(.08, u.bh * .7, .03, shade(c, -.1)), s * .22, u.bh * .6, u.bd / 2 + .01))),
  apron: (u, c = '#fbf3e4') => grp(at(cut(S.rr(u.bw * .74, u.bh * .95, .08), .03, `checks:${c}:#e8505b`), 0, u.bh * .33, u.bd / 2 + .06)),
  bow_tie: u => at(grp([-1, 1].map(s => cut(S.poly([[0, 0], [s * .17, .1], [s * .17, -.1]]), .05, '#e8505b')), cut(S.ell(.045), .07, '#c9404b')), 0, u.bh - .1, u.bd / 2 + .05),
};

/* ---------- the builder ---------- */
const ellip = (w, h) => k => S.ell(w * k, h * k);
export function makeActor(o) {
  const human = !!o.skin, big = o.grown ? 1 : 0, skin = o.skin ?? o.fur, sk2 = o.belly ?? shade(skin, .12), tl = o.leg?.[0] ?? (human ? .25 + big * .14 : .13), sl = o.leg?.[1] ?? (human ? .25 + big * .14 : .1), ft = human ? .13 : .1, legH = tl + sl + ft, bw = o.bw ?? (human ? .72 + big * .06 : .74), bh = o.bh ?? (human ? .66 + big * .16 : .62), bd = o.bd ?? (human ? .46 : .54), hs = human ? 1 - big * .14 : 1, hw = .58, lw = human ? .19 : .24, root = grp(), hip = joint(), body = joint(), head = joint(); hip.position.y = legH; root.add(hip); hip.add(body);
  // body, in layers
  const pear = k => S.blob([[-.5 * bw * k, bh * .12], [-.47 * bw * k, bh * .5], [-.28 * bw * k, bh * 1.02], [.28 * bw * k, bh * 1.02], [.47 * bw * k, bh * .5], [.5 * bw * k, bh * .12], [0, -.05]]);
  if (human) {
    const tee = k => S.blob([[-.47 * bw * k, 0], [-.47 * bw * k, bh * .5], [-.34 * bw * k, bh * 1.04], [.34 * bw * k, bh * 1.04], [.47 * bw * k, bh * .5], [.47 * bw * k, 0], [0, -.05]]); body.add(stack(tee, 5, bd, o.top, { round: .6 }));
    const bc = o.bottom ?? '#3f7fb0', short = o.cut === 'shorts' || o.cut === 'dungarees';
    if (o.cut === 'skirt' || o.cut === 'dress') body.add(at(pleatRing(bw * .44, bw * .68, .4 + big * .3, 16, bc), 0, -.28 - big * .28, 0)); else body.add(stack(k => S.blob([[-.52 * bw * k, -.1], [-.52 * bw * k, bh * .28], [0, bh * .33], [.52 * bw * k, bh * .28], [.52 * bw * k, -.1], [.06, -.13], [0, -.04], [-.06, -.13]]), 5, bd + .06, bc, { round: .6 }));
    if (o.cut === 'dungarees') body.add(at(slab(.38, .3, .05, bc), 0, bh * .55, bd / 2 + .02), at(cut(S.star(.11, .055), .035, '#e8505b'), 0, bh * .55, bd / 2 + .06), [-1, 1].map(s => grp(at(slab(.075, .28, .035, bc), s * .17, bh * .86, bd / 2 - .005, -.14), at(pin(.04), s * .16, bh * .72, bd / 2 + .05))));
    if (o.badge) body.add(at(cut(o.badge === 'heart' ? S.heart(.1) : S.star(.12, .06), .03, o.badgeCol ?? '#f4c542'), 0, bh * .62, bd / 2 + .02)); if (o.buttons) for (let i = 0; i < 3; i++) body.add(at(pin(.035), 0, bh * (.45 + i * .18), bd / 2 + .01));
    o.sleeve = o.sleeve ?? o.top; o.leg2 = short ? skin : o.cut === 'trousers' ? bc : o.tights ?? skin;
  } else { body.add(stack(pear, 6, bd, skin), at(cut(S.blob([[-.3 * bw, .08], [-.29 * bw, bh * .5], [-.15 * bw, bh * .8], [.15 * bw, bh * .8], [.29 * bw, bh * .5], [.3 * bw, .08], [0, 0]]), .045, sk2), 0, 0, bd / 2 + .02)); if (o.stripes) for (let i = 0; i < 3; i++) body.add(at(cut(S.rr(.34 * bw + .08 - i * .05, .03, .01), .02, o.stripes), 0, .14 + i * .13, bd / 2 + .05)); }
  // arms with a pin at the shoulder and the elbow
  const au = o.arm?.[0] ?? (human ? .26 + big * .06 : .17), af = o.arm?.[1] ?? (human ? .24 + big * .06 : .15), aw = human ? .165 : .15, arm = [-1, 1].map(s => {
    const sh = joint(), el = joint(), hand = joint(), open = joint(), fist = joint(), w = aw; sh.position.set(s * (bw * (human ? .47 : .43) + .01), bh * (human ? .88 : .74), human ? .02 : .08); el.position.y = -au; hand.position.y = -af;
    sh.add(at(slab(w, au + w * .8, .13, human ? o.sleeve : skin, w * .46), 0, -au / 2, 0)); if (human) sh.add(at(cut(S.rr(w + .055, .2, .07), .18, o.sleeve), 0, -.05, 0)); sh.add(at(pin(.036), 0, 0, .1)); el.add(at(slab(w * .92, af + w * .7, .12, human && o.long ? o.sleeve : skin, w * .44), 0, -af / 2 + .02, .005), at(pin(.026), 0, 0, .075));
    const hc = o.paw ?? skin; if (o.wing) { open.add(at(cut(S.blob([[-.1, .1], [.1, .1], [.13, -.08], [.03, -.2], [-.1, -.1]]), .09, hc), 0, 0, 0)); fist.add(at(cut(S.ell(.09), .1, hc), 0, -.03, 0)); }
    else { const k = human ? 1 : 1.02; open.add(at(cut(S.ell(.1 * k, .09 * k), .11, hc), 0, -.05, 0), [-1, 0, 1].map(q => at(slab(.062 * k, .15 * k, .085, hc, .03), q * .062 * k, -.15 * k, 0, 0, 0, q * .2)), at(slab(.06 * k, .13 * k, .085, hc, .03), -s * .11 * k, -.05, .01, 0, 0, -s * .9)); fist.add(at(cut(S.ell(.108 * k, .1 * k), .13, hc), 0, -.07, 0), [-1, 0, 1].map(q => at(slab(.055 * k, .09 * k, .03, hc, .025), q * .06 * k, -.1 * k, .075)), at(slab(.06 * k, .12 * k, .04, hc, .03), -s * .05 * k, -.05, .1, 0, 0, s * 1.1)); }
    hand.add(open, fist); fist.visible = false; el.add(hand); sh.add(el); body.add(sh); return { sh, el, hand, open, fist, s };
  });
  // legs with knees
  const leg = [-1, 1].map(s => {
    const h = joint(), kn = joint(), foot = joint(); h.position.set(s * bw * (human ? .24 : .27), 0, 0); kn.position.y = -tl; foot.position.y = -sl; const lc = human ? o.leg2 : skin; h.add(at(slab(lw, tl + lw * .6, .15, lc, lw * .45), 0, -tl / 2, 0)); kn.add(at(slab(lw * .92, sl + lw * .55, .14, lc, lw * .42), 0, -sl / 2, .004)); if (human && o.cut !== 'trousers') kn.add(at(slab(lw * 1.02, .12, .165, o.sock ?? '#fbf6ec', .03), 0, -sl + .06, .004), at(slab(lw * 1.03, .035, .17, o.sock2 ?? '#ee7fae', .01), 0, -sl + .07, .004));
    const shoe = o.shoe ?? skin, fw = human ? .17 : .17; foot.add(at(stack(k => S.blob([[-fw * k, -ft + .01], [fw * k, -ft + .01], [fw * k, -.02], [.05, .05 * k], [-fw * .7 * k, .03]]), 3, human ? .4 : .36, shoe), 0, 0, .08)); if (human) foot.add(at(slab(fw * 2 + .02, .035, .42, '#fbf6ec', .01), 0, -ft + .02, .08)); if (o.toes) for (const q of [-1, 0, 1]) foot.add(at(cut(S.ell(.036, .042), .03, o.toes), q * .09, -.055, .27));
    kn.add(foot); h.add(kn); hip.add(h); return { hip: h, kn, foot, s };
  });
  // head
  head.position.y = bh + .02; const Hd = joint(), HH = o.hh ?? (human ? .54 : .46), HW = o.hw ?? (human ? hw : .55), hd = o.hd ?? .82, fz = hd / 2 + .01; Hd.position.y = HH * .96; Hd.scale.setScalar(hs * (o.headSize ?? 1)); head.add(Hd); body.add(head);
  Hd.add(stack(k => o.round ? S.ell(HW * k, HH * k) : S.blob([[-HW * k, .02], [-HW * .84 * k, -HH * .7 * k], [0, -HH * k], [HW * .84 * k, -HH * .7 * k], [HW * k, .02], [HW * .82 * k, HH * .78 * k], [0, HH * 1.04 * k], [-HW * .82 * k, HH * .78 * k]]), 7, hd, skin)); const er = o.er ?? (human ? .148 : .135), ex = o.ex ?? (human ? .225 : .2), ey = o.ey ?? .02, u = { er, ex, ey, fz, top: HH, hw: HW, bw, bh, bd };
  const eyes = [-1, 1].map(s => { const e = eye(er, er * (o.pr ?? .68), o.iris ?? '#7a4a21', shade(skin, -.05)); at(e, s * ex, ey, o.ez ?? fz); Hd.add(e); return e; }), brc = o.brow ?? o.hairCol ?? shade(skin, -.13), brows = [-1, 1].map(s => { const b = joint(dark(S.rr(.2, .048, .024), .03, brc)); at(b, s * ex, ey + er * 1.12 + (o.by ?? (o.fur ? .05 : .085)), (o.ez ?? fz) + .035); b.userData.y = b.position.y; b.visible = !o.noBrow; Hd.add(b); return b; });
  for (const s of [-1, 1]) Hd.add(at(dark(S.ell(.088, .064), .02, `felt:${o.cheek ?? '#f0918c'}`), s * (ex + .17), ey - .2, fz - .005));
  const mouth = mouths(o.ms ?? (human ? .9 : .62)); at(mouth, 0, o.my ?? (human ? -.3 : -.22), fz + .005); const ex2 = {};
  if (human) { Hd.add(at(cut(S.ell(.055, .045), .06, shade(skin, -.07)), 0, -.115, fz + .02)); for (const s of [-1, 1]) Hd.add(at(cut(S.ell(.13, .16), .12, skin), s * HW * 1.03, -.04, 0), at(cut(S.ell(.07, .09), .03, shade(skin, -.08)), s * HW * 1.05, -.04, .07)); if (o.hair) Hd.add(HAIR[o.hair](o.hairCol, HW)); if (o.beard) Hd.add(at(cut(S.blob([[-.46, -.1], [-.4, -.42], [0, -.68], [.4, -.42], [.46, -.1], [.25, -.17], [0, -.15], [-.25, -.17]]), .06, `felt:${o.hairCol}`), 0, 0, fz - .03)); if (o.moustache) Hd.add(at(cut(S.blob([[0, .04], [-.2, .05], [-.27, -.05], [0, -.02], [.27, -.05], [.2, .05]]), .05, `felt:${o.hairCol}`), 0, -.2, fz + .03)); Hd.add(mouth); }
  else {
    const two = (f, x, y, z, r, inner) => [-1, 1].forEach(s => { const e = joint(f(s)); if (inner) e.add(at(inner(s), 0, 0, .05)); at(e, s * x, y, z, 0, 0, -s * r); Hd.add(e); (ex2.ears ??= []).push(e); }), b = [[-.09, 0], [-.11, .26], [0, .58], [.11, .26], [.09, 0]], sc = (p, k) => S.blob(p.map(([x, y]) => [x * k, y * k + .05]));
    const E = { bunny: () => two(() => cut(S.blob(b), .09, skin), .2, HH * .78, 0, .16, () => cut(sc(b, .68), .03, sk2)), bear: () => two(() => cut(S.ell(.17), .12, skin), HW * .72, HH * .76, 0, 0, () => cut(S.ell(.1), .03, sk2)), cat: () => two(() => cut(S.poly([[-.17, -.06], [.17, -.06], [.02, .3]]), .1, skin), HW * .62, HH * .78, 0, .22, () => cut(S.poly([[-.09, -.01], [.09, -.01], [.01, .18]]), .03, sk2)), ele: () => two(s => at(cut(S.blob([[0, .26], [s * .34, .3], [s * .46, -.02], [s * .26, -.34], [0, -.2]]), .09, skin), 0, 0, 0), HW * .8, .02, -.1, 0, s => cut(S.blob([[s * .06, .17], [s * .28, .2], [s * .36, -.02], [s * .2, -.22], [s * .05, -.12]]), .03, sk2)), mouse: () => two(() => cut(S.ell(.25), .09, skin), HW * .84, HH * .74, -.05, 0, () => cut(S.ell(.17), .03, sk2)), dog: () => two(s => at(cut(S.blob([[-.1, .08], [.12, .08], [.15, -.3], [0, -.46], [-.13, -.28]]), .09, o.ear ?? shade(skin, -.15)), 0, 0, 0), HW * .92, HH * .5, .02, -.12), dragon: () => two(s => cut(S.blob([[0, -.1], [s * .2, -.06], [s * .36, .12], [s * .16, .16], [0, .08]]), .08, skin), .5, .06, -.02, -.15), none: () => 0 }; E[o.ears ?? 'none']();
    if (o.frog) [-1, 1].forEach(s => Hd.add(at(stack(k => S.ell(.19 * k), 4, .34, skin), s * ex, ey - .03, (o.ez ?? fz) - .19)));
    let host = Hd; if (o.snout) { const [w, h, d, y, c] = o.snout, sn = joint(stack(ellip(w, h), 4, d, c ?? skin)); at(sn, 0, y, fz + d / 2 - .07); Hd.add(sn); host = sn; mouth.position.set(0, -h * .28, d / 2 + .015); ex2.snout = sn; } host.add(mouth);
    if (o.nose) host.add(at(cut(o.nose === 'heart' ? S.heart(.05) : S.ell(.07, .05), .05, o.noseCol ?? '#5a2b2b'), 0, o.snout ? o.snout[1] * .55 : -.08, o.snout ? o.snout[2] / 2 + .02 : fz + .02)); if (o.nostrils) for (const s of [-1, 1]) host.add(at(dark(S.ell(.038, .048), .025, o.nostrils), s * .1, o.snout[1] * .42, o.snout[2] / 2 + .012));
    if (o.beak) { Hd.add(at(grp(at(cut(S.poly([[-.14, .05], [.14, .05], [0, -.13]]), .05, '#ee8f36'), 0, 0, .1, .5), at(cut(S.poly([[-.1, .03], [.1, .03], [0, -.09]]), .05, '#d9782a'), 0, -.07, .04, .9)), 0, -.12, fz)); mouth.position.y = -.28; }
    if (o.whisk) for (const s of [-1, 1]) for (const q of [-1, 0, 1]) Hd.add(at(dark(S.rr(.24, .014, .005), .01, INK), s * .42, -.13 + q * .055, fz + .01, 0, 0, s * q * .16)); if (o.mane) Hd.add(at(cut(S.star(.84, .68, 14), .12, o.mane), 0, 0, -.12));
    if (o.trunk) { const T = []; let p = Hd; for (let i = 0; i < 5; i++) { const g = joint(at(stack(ellip(.115 - i * .01, .1), 2, .2 - i * .015, skin), 0, -.05, 0)); g.position.set(0, i ? -.12 : -.06, i ? 0 : fz + .05); p.add(g); p = g; T.push(g); } ex2.trunk = T; mouth.position.set(.17, -.27, fz + .005); mouth.scale.setScalar(.8); }
    if (o.crest) o.crest.forEach((c, i) => Hd.add(at(cut(S.poly([[-.12, 0], [0, .26 - i * .02], [.12, 0]]), .07, c), 0, HH * .92 - i * .09, .12 - i * .17))); if (o.horns) for (const s of [-1, 1]) Hd.add(at(grp(cut(S.blob([[-.09, 0], [-.07, .2], [.02, .36], [.08, .2], [.09, 0]]), .13, '#f0d488'), at(slab(.155, .045, .145, '#ee7fae', .01), 0, .08, 0), at(slab(.12, .04, .145, '#ee7fae', .01), .005, .18, 0)), s * .3, HH * .8, 0, 0, 0, -s * .35)); if (o.tuft) Hd.add(at(cut(S.heart(.1), .07, o.tuft), 0, HH + .07, 0));
    if (o.tail) { const c = o.tailCol ?? skin; if (o.tail === 'puff') body.add(at(ball(.14, 'felt:' + sk2), 0, .18, -bd / 2 - .08)); else { const tail = joint(); let p = tail; const n = o.tail === 'dragon' ? 5 : 4, w = o.tail === 'dragon' ? .19 : o.tail === 'bush' ? .13 : .065; for (let i = 0; i < n; i++) { const k = o.tail === 'bush' ? w * (1 + sin(i / n * PI) * .8) : o.tail === 'dragon' ? w - i * .027 : w, g = joint(at(cut(S.ell(k + .05, k), max(.07, k), c), .1, 0, 0)); if (o.tail === 'dragon') g.add(at(cut(S.poly([[-.07, 0], [0, .15], [.07, 0]]), .06, RB[i]), .1, .14 - i * .02, 0)); if (i) g.position.set(.17, .015, 0); g.rotation.z = i ? .3 : -.05; p.add(g); p = g; } if (o.tail === 'dragon') p.add(at(cut(S.heart(.13), .07, '#ee7fae'), .27, .02, 0, 0, 0, -1.2)); tail.position.set(.14, .14, -bd / 2 + .02); tail.rotation.y = .5; body.add(tail); ex2.tail = tail; } }
    if (o.wings) ex2.wings = [-1, 1].map(s => { const w = joint(cut(S.poly([[0, 0], [.1, .5], [.36, .62], [.72, .5], [.6, .32], [.62, .12], [.42, .14], [.34, -.04], [.18, .04]].map(([x, y]) => [x * s, y])), .055, o.wings), [.5, .85, 1.2].map(a => at(slab(.42, .035, .02, '#e2713a', .01), s * cos(a) * .3, sin(a) * .3, .04, 0, 0, s > 0 ? a : PI - a))); at(w, s * .22, bh * .62, -bd / 2 - .02); body.add(w); return w; });
  }
  for (const w of o.wear ?? []) { const [n, c] = w.split('='); if (WEAR[n]) Hd.add(WEAR[n](u, c)); else if (BODYWEAR[n]) body.add(BODYWEAR[n](u, c)); }
  bake(root); root.scale.setScalar(o.size ?? 1); const h = (legH + bh + HH * 2 * hs * (o.headSize ?? 1) + .1) * (o.size ?? 1);
  root.userData = { ...ex2, hip, body, head, Hd, arm, leg, eyes, brows, mouth, tl, sl, legH, bh, bd, size: o.size ?? 1, h, headY: (legH + bh + HH * .96) * (o.size ?? 1), headR: HW * (o.size ?? 1) * hs, w: (bw + (human ? .42 : .5)) * (o.size ?? 1), human, blink: !o.noBlink }; face(root, {}); return root;
}

/* ---------- the company. kid = true: young voice and size ---------- */
const SK = ['#eeb183', '#c98a5b', '#8f5a38', '#f3c6a0'];
export const CAST = {
  boy: { about: 'curious little boy, the hero', skin: SK[0], hair: 'tuft', hairCol: '#5a3220', top: '#f0c23e', cut: 'dungarees', bottom: '#3c94bd', shoe: '#dc4a52', sock2: '#ee7fae' },
  dragon: { about: 'tiny chocolate dragon, his best friend', fur: '#8a5233', belly: '#f5d9a8', stripes: '#dba265', ears: 'dragon', snout: [.36, .24, .32, -.17, '#96603f'], nostrils: '#4a2818', horns: 1, crest: RB.slice(0, 4), tail: 'dragon', wings: '#eeaa3c', toes: '#f5d9a8', iris: '#c95a24', er: .16, ex: .22, ey: .1, by: -.005, hh: .47, hw: .56, bh: .6, bw: .78, ms: .7, cheek: '#ee8fa8', headSize: 1 },
  girl: { about: 'brave girl with pigtails', skin: SK[1], hair: 'pigtails', hairCol: '#3b2320', top: 'stripes:#fbf3e4:#e8505b', sleeve: '#e8505b', cut: 'skirt', bottom: '#4f9e88', shoe: '#8a6bd1', sock2: '#f4c542' },
  friend: { about: 'boy with curly hair and glasses', skin: SK[2], hair: 'curly', hairCol: '#2a1b18', top: '#5bb96b', badge: 'star', cut: 'shorts', bottom: '#d98a3d', shoe: '#3f9fd0', wear: ['glasses'] },
  mum: { about: 'kind mother', grown: 1, skin: SK[0], hair: 'bun', hairCol: '#6d3b24', top: '#e27a6a', long: 1, cut: 'dress', bottom: 'dots:#e27a6a:#fbe6cf', shoe: '#7a4a5e', size: 1.14 },
  dad: { about: 'funny father with a moustache', grown: 1, skin: SK[0], hair: 'tuft', hairCol: '#4b2b1c', moustache: 1, top: 'checks:#fbf3e4:#3f9fd0', sleeve: '#7db6d3', long: 1, cut: 'trousers', bottom: '#8b6a4a', shoe: '#5a3a2a', size: 1.2 },
  grandma: { about: 'grandmother with a grey bun and glasses', grown: 1, skin: SK[3], hair: 'bun', hairCol: '#cfc9c4', top: '#9a82c4', long: 1, cut: 'dress', bottom: 'flowers:#9a82c4:#f6e6ef', shoe: '#6a5570', wear: ['glasses'], size: 1.05 },
  grandpa: { about: 'grandfather with a white beard', grown: 1, skin: SK[3], hair: 'sides', hairCol: '#e6e1da', beard: 1, top: '#6f9b6a', long: 1, buttons: 1, cut: 'trousers', bottom: '#7a6a5a', shoe: '#5a3a2a', size: 1.1 },
  teacher: { about: 'cheerful teacher', grown: 1, skin: SK[2], hair: 'bob', hairCol: '#2b1a17', top: '#f0c23e', long: 1, buttons: 1, cut: 'skirt', bottom: '#4d6fa8', shoe: '#8f3e48', size: 1.12 },
  baker: { about: 'shopkeeper with a chef hat and apron', grown: 1, skin: SK[1], hair: 'sides', hairCol: '#4b2b1c', moustache: 1, top: '#fbf6ec', long: 1, cut: 'trousers', bottom: '#5d6f86', shoe: '#5a3a2a', wear: ['chef_hat', 'apron'], size: 1.15 },
  bunny: { about: 'pink rabbit', fur: '#ea9bbb', belly: '#fdeef2', ears: 'bunny', nose: 'heart', noseCol: '#c2506f', tail: 'puff', iris: '#7b3b52', size: .86 },
  bear: { about: 'orange bear', fur: '#dd9142', belly: '#f8e0b3', ears: 'bear', snout: [.22, .16, .16, -.17, '#f8e0b3'], nose: 1, tail: 'puff', bw: .84, size: .98, ms: .55 },
  cat: { about: 'purple cat', fur: '#9179c6', belly: '#e9def7', ears: 'cat', nose: 'heart', noseCol: '#d2688c', whisk: 1, tail: 'long', iris: '#4e8f5b', size: .88 },
  chick: { about: 'little yellow chick', fur: '#f2cb4a', belly: '#fdf3cf', beak: 1, wing: 1, tuft: '#e8505b', toes: '#ee8f36', round: 1, bh: .46, size: .76, leg: [.09, .09] },
  elephant: { about: 'small blue elephant', fur: '#6fb4d6', belly: '#dff1f8', ears: 'ele', trunk: 1, toes: '#f3f0e6', bw: .84, iris: '#3a2a48', size: .98, tail: 'long' },
  frog: { about: 'green frog', fur: '#63b65f', belly: '#dff2cf', frog: 1, ey: .36, ex: .25, ez: .33, my: -.1, ms: .85, hh: .4, round: 1, noBrow: 1, iris: '#a8702a', size: .84 },
  puppy: { about: 'brown and white puppy', fur: '#e9d3b2', belly: '#fff8ea', ears: 'dog', ear: '#a86a3f', snout: [.2, .15, .18, -.17, '#fff8ea'], nose: 1, noseCol: '#3a2320', tail: 'long', size: .84, ms: .55 },
  mouse: { about: 'tiny grey mouse', fur: '#a9a6b4', belly: '#efe9ee', ears: 'mouse', nose: 1, noseCol: '#d2688c', whisk: 1, tail: 'long', tailCol: '#d99aa8', size: .62 },
  fox: { about: 'clever orange fox', fur: '#d9703a', belly: '#fbeedd', ears: 'cat', snout: [.19, .14, .2, -.17, '#fbeedd'], nose: 1, noseCol: '#3a2320', tail: 'bush', iris: '#5b6b2e', size: .9, ms: .52 },
  penguin: { about: 'small penguin', fur: '#4b5a78', belly: '#fdf8ee', beak: 1, wing: 1, toes: '#ee8f36', round: 1, size: .84, leg: [.08, .08] },
  lion: { about: 'gentle young lion', fur: '#e3b04f', belly: '#fbecc6', ears: 'bear', mane: '#b8672f', snout: [.21, .15, .16, -.17, '#fbecc6'], nose: 1, tail: 'long', size: .98, ms: .55 },
};
export const WEARS = [...Object.keys(WEAR), ...Object.keys(BODYWEAR)], HAIRS = Object.keys(HAIR);
