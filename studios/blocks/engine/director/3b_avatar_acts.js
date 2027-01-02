/* ================= actions that need another shape in the avatar look =================  legs are longer, and nothing squashes */
{
  const m = mix, arms = (P, v, w, v2) => { P.L = P.L.map((q, i) => m(q, v[i], w)); P.R = P.R.map((q, i) => m(q, (v2 ?? v)[i], w)); }, lean = (P, v, w) => { P.b = P.b.map((q, i) => m(q, v[i], w)); }, look = (P, v) => { P.f = { ...P.f, ...v }; };
  const down = (P, q) => { P.y -= (AV.leg - .26) * q * P.s; P.l = m(P.l, 1.46, q); P.r = m(P.r, 1.46, q); }, flat = (P, q, seat, s = -1) => { P.lie = s; P.ry = m(P.ry, 0, q); P.rz -= s * PI / 2 * q; P.rx -= 1.3 * q; P.y += (seat + .34) * q * P.s; };
  const over = { 
    /* get ready, up with a snap, hold, land, stand up again */
    jump: (P, c) => { const a = sg(c.k, 0, .2), q = sg(c.k, .2, .8), z = sg(c.k, .8, 1), air = q > 0 && q < 1; if (!q) { lean(P, [.42, 0, 0], ez(a)); arms(P, [.9, .15], ez(a)); } else if (air) { const e = ez(sg(q, 0, .22)); P.y += 1.25 * 4 * q * (1 - q) * P.s; arms(P, [-2.85, .28], e); lean(P, [-.08, 0, 0], e); P.l = -.62 * e * (1 - sg(q, .75, 1)); P.r = .5 * e * (1 - sg(q, .75, 1)); look(P, { mouth: 'open' }); } else { const e = 1 - ez(z); lean(P, [.4, 0, 0], e); arms(P, [-.9, .5], e); } },
    jump_to: (P, c) => { arms(P, [-2.7, .3], c.w); lean(P, [.12, 0, 0], c.w); P.l = -.8 * c.w; P.r = .6 * c.w; },
    sit: (P, c) => { const q = ez(sg(c.v, 0, .3)) * (c.end ?? 1), h = c.seat ?? 0; P.y += (h - AV.leg + .25) * q * (h ? 1 : P.s); P.l = m(P.l, -1.55, q); P.r = m(P.r, -1.55, q); arms(P, [-.95, 0], q * .9); },
    kneel: (P, c) => down(P, c.hold), beg: (P, c) => { down(P, c.w); arms(P, [-1.75, -.3], c.w); look(P, { tilt: 1.4, up: .8, eyes: 'wide' }); }, hide: (P, c) => { down(P, c.hold); lean(P, [.45, 0, 0], c.hold); arms(P, [-2.7, -.2], c.hold); look(P, { eyes: 'wide', mouth: 'o' }); },
    lie: (P, c) => { flat(P, c.hold, c.seat ?? 0); arms(P, [-.1, .05], c.hold); }, sleep: (P, c) => { flat(P, c.hold, c.seat ?? 0); look(P, { eyes: 'shut', mouth: 'o' }); P.zzz = c.hold > .9; },
    /* stiff like a plank, a small bounce on the floor */
    faint: (P, c) => { const q = sg(c.v, .1, .6) ** 2, z = sg(c.v, .6, .85); flat(P, q, 0, P.away || -1); P.y += .22 * sin(PI * z) * P.s; look(P, { eyes: 'shut', mouth: 'o' }); },
    trip: (P, c) => { const q = sg(c.k, .1, .5) ** 2, z = sg(c.k, .5, .72); const s = P.lie = sin(P.ry) < -.2 ? -1 : 1; P.ry = m(P.ry, 0, q); P.rz -= s * PI / 2 * q; P.rx += .75 * q; P.y += (.42 * q + .2 * sin(PI * z)) * P.s; arms(P, [-2.8, .25], q); P.l = .25 * sin(c.v * 16) * (1 - c.k); P.r = -P.l; look(P, { eyes: 'wide', mouth: 'open' }); },
  };
  /* a long arm in front of a small head hides the face */
  if (AVATAR) { Object.assign(Dir.moods.confused, { R: [-.35, .5], L: [-.1, .3] }); Object.assign(Dir.moods.crying, { L: [-.25, .02], R: [-.25, .02] }); Object.assign(Dir.moods.scared, { L: [-1.0, -.2], R: [-1.0, -.2] }); }
  for (const [n, f] of Object.entries(over)) { const old = Dir.acts[n].run; Dir.acts[n].run = (P, c) => P.av ? f(P, c) : old(P, c); }
}
