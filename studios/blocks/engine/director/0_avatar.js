/* ================= the avatar look =================  only when story.json says "style": "avatar"
   Our own block people: a wide chest, straight arms and legs, a small square head, flat printed faces and clothes, hard edges.
   Same skeleton as person() in 1_kit.js (body, head H, two arms, two legs), so every action and camera works for both.
   Sizes in metres: legs .96, chest 1.0, head .72. The head is about a quarter of the body. */
const AV = { leg: .96, chest: 1.0, head: .72, wide: .84 };
{
  const INK = '#1c1620', dark = c => '#' + new T.Color(c).offsetHSL(0, 0, -.12).getHexString();
  /* faces: flat shapes that can be read on a phone. The same words as drawFace(): eyes, mouth, up, tilt, look, o */
  AV.face = (g, w, h, f, hair) => {
    g.clearRect(0, 0, w, h); g.lineCap = g.lineJoin = 'round'; const ey = 186, dx = 96, mx = w / 2, my = 318, lx = (f.look?.[0] ?? 0) * 17, ly = -(f.look?.[1] ?? 0) * 17, box = (x, y, a, b, r, c) => { g.fillStyle = c; g.beginPath(); g.roundRect(x - a / 2, y - b / 2, a, b, r); g.fill(); }, line = (c, t, ...p) => { g.strokeStyle = c; g.lineWidth = t; g.beginPath(); p.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.stroke(); };
    for (const s of [-1, 1]) { const x = mx + s * dx, e = f.eyes;
      if (e === 'shut') line(INK, 20, [x - 34, ey + 4], [x, ey + 16], [x + 34, ey + 4]); else if (e === 'happy') line(INK, 24, [x - 36, ey + 22], [x, ey - 22], [x + 36, ey + 22]);
      else if (e === 'wide') { box(x, ey, 104, 128, 28, INK); box(x, ey, 90, 114, 24, '#fff'); box(x + lx * 1.1, ey + ly * 1.3, 42, 58, 14, INK); box(x + lx * 1.1 + 9, ey + ly * 1.3 - 15, 14, 16, 4, '#fff'); }
      else { const k = e === 'cool' ? .56 : 1; box(x + lx, ey + ly + (1 - k) * 22, 60, 106 * k, 18, INK); box(x + lx + 12, ey + ly - 28 * k + (1 - k) * 22, 19, 23 * k, 5, '#fff'); if (e === 'cool') line(INK, 17, [x - 38, ey - 8], [x + 38, ey - 8]); }
      const by = ey - 90 - (f.up ?? 0) * 17, t = -(f.tilt ?? 0) * 25; line(f.brow ?? hair, 25, [x - 34 * s, by + t], [x + 38 * s, by - t * .45]); }
    const m = f.mouth ?? 'smile', arc = (y, r, a, b) => { g.strokeStyle = INK; g.lineWidth = 19; g.beginPath(); g.arc(mx, y, r, PI * a, PI * b); g.stroke(); }, hole = (a, b, r, teeth) => { box(mx, my + 4, a, b, r, '#5d1322'); g.save(); g.clip(); if (teeth) { g.fillStyle = '#fff'; g.fillRect(mx - a / 2, my + 4 - b / 2, a, b * .3); } g.fillStyle = '#f0637a'; g.beginPath(); g.ellipse(mx, my + 8 + b / 2, a * .36, b * .34, 0, 0, 7); g.fill(); g.restore(); };
    if (m === 'smile') arc(my - 46, 66, .2, .8); if (m === 'flat') line(INK, 19, [mx - 42, my + 4], [mx + 42, my + 4]); if (m === 'sad') arc(my + 62, 58, 1.22, 1.78); if (m === 'smirk') { g.strokeStyle = INK; g.lineWidth = 19; g.beginPath(); g.moveTo(mx - 42, my + 10); g.quadraticCurveTo(mx + 16, my + 22, mx + 54, my - 18); g.stroke(); }
    if (m === 'open') { g.fillStyle = '#5d1322'; g.beginPath(); g.moveTo(mx - 78, my - 30); g.lineTo(mx + 78, my - 30); g.quadraticCurveTo(mx + 72, my + 62, mx, my + 62); g.quadraticCurveTo(mx - 72, my + 62, mx - 78, my - 30); g.fill(); g.save(); g.clip(); g.fillStyle = '#fff'; g.fillRect(mx - 80, my - 32, 160, 27); g.fillStyle = '#f0637a'; g.beginPath(); g.ellipse(mx, my + 62, 48, 32, 0, 0, 7); g.fill(); g.restore(); }
    if (m === 'o') hole(62, 78, 24); if (m === 'talk') { const o = f.o ?? 0; o < 1 ? line(INK, 19, [mx - 40, my + 4], [mx + 40, my + 4]) : hole(84 + o * 7, 22 + o * 17, 16, o > 1); } };
  /* the printed front of a shirt */
  const print = p => cv(400, 400, (g, w, h) => { const top = p.top, d = dark(top), r = (c, x, y, a, b, q = 6) => { g.fillStyle = c; g.beginPath(); g.roundRect(x, y, a, b, q); g.fill(); }, tri = (c, ...P) => { g.fillStyle = c; g.beginPath(); P.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.fill(); };
    if (p.jacket) { const j = dark(p.jacket); r(top, 116, 0, 168, 400, 0); r(j, 104, 0, 14, 400, 0); r(j, 282, 0, 14, 400, 0); tri(p.jacket, [60, 0], [150, 0], [104, 120]); tri(p.jacket, [340, 0], [250, 0], [296, 120]); for (const x of [22, 312]) { r(j, x, 260, 66, 12, 4); } }
    else if (p.hood) { tri(p.hood, [96, 0], [304, 0], [200, 78]); r('#ffffff', 158, 52, 11, 96); r('#ffffff', 231, 52, 11, 96); g.fillStyle = p.hood; g.beginPath(); g.moveTo(112, 236); g.lineTo(288, 236); g.lineTo(326, 336); g.lineTo(74, 336); g.fill(); }
    else if (p.suit) { tri('#ffffff', [118, 0], [282, 0], [200, 210]); tri(p.suit, [180, 20], [220, 20], [214, 60], [186, 60]); tri(p.suit, [186, 60], [214, 60], [226, 150], [200, 186], [174, 150]); for (const y of [250, 316]) r(d, 190, y, 20, 20, 10); }
    else { g.fillStyle = d; g.beginPath(); g.ellipse(200, 0, 78, 40, 0, 0, 7); g.fill(); g.fillStyle = p.skin; g.beginPath(); g.ellipse(200, -4, 60, 30, 0, 0, 7); g.fill(); }
    if (p.stripe) { r(p.stripe, 0, 176, 400, 62, 0); } r('rgba(0,0,0,.2)', 0, 380, 400, 20, 0); if (p.badge) { g.fillStyle = p.badgeC ?? '#fff'; g.font = '150px Chango'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(p.badge, 200, 210); } });
  AV.person = p => {
    const g = new T.Group(), sk = p.skin, body = G(), H = G(), legs = [], arms = [], coat = p.jacket ?? p.top, O = { b: .035, r: .5 }, S = { b: .02, r: .5 }, b = (w, h, d, c, x, y, z, o = O, ...q) => at(B(w, h, d, c, o), x, y, z, ...q); g.add(body, H);
    for (const s of [-1, 1]) { const l = G(b(.5, .76, .5, p.pants, 0, -.37, 0), b(.52, .2, .6, p.shoes ?? '#f5f5f5', 0, -.82, .04), b(.53, .06, .62, p.sole ?? '#c9ccd8', 0, -.93, .04, S)); at(l, s * .268, AV.leg, 0); legs.push(l); g.add(l); }
    body.position.y = AV.leg; body.add(b(1.06, 1.0, .54, coat, 0, .5, 0), at(decal(1.0, .97, print(p)), 0, .5, .2725)); if (p.stripe) body.add(b(1.068, .15, .5, p.stripe, 0, .488, -.02, S)); if (p.hood) body.add(b(.7, .2, .22, p.hood, 0, .98, -.24, { b: .05 }));
    if (p.pack) body.add(b(.8, .8, .3, p.pack, 0, .5, -.43), b(.56, .3, .1, '#ffffff', 0, .34, -.62), b(.56, .06, .12, dark(p.pack), 0, .52, -.62, S), ...[-1, 1].map(s => b(.12, .74, .04, p.pack, s * .4, .62, .285, S)), ...[-1, 1].map(s => b(.12, .04, .58, p.pack, s * .4, 1.005, 0, S)));
    const long = p.jacket || p.hood || p.suit, L = long ? .66 : .42; for (const s of [-1, 1]) { const a = G(b(.42, L, .46, coat, 0, .1 - L / 2, 0), b(.405, .96 - L, .445, sk, 0, .1 - L - (.96 - L) / 2 + .01, 0)); if (long) a.add(b(.432, .07, .472, p.hood ?? dark(coat), 0, .12 - L, 0, S)); at(a, s * .752, .89, 0); arms.push(a); body.add(a); }
    /* head */
    body.add(H); H.position.y = 1.0; H.add(b(.36, .1, .34, dark(sk), 0, .02, 0, S), b(AV.wide, AV.head, AV.head, sk, 0, .05 + AV.head / 2, 0, { b: .07, r: .55 })); const c = document.createElement('canvas'); c.width = 512; c.height = 438; const fg = c.getContext('2d'), ft = new T.CanvasTexture(c); ft.colorSpace = T.SRGBColorSpace; ft.anisotropy = 8; H.add(at(decal(.8, .685, ft), 0, .39, .3625)); let fk = ''; const hc = p.hair ?? '#4a2c22', brow = '#' + new T.Color(hc).offsetHSL(0, ...(new T.Color(hc).getHSL({}).l > .5 ? [-.45, -.3] : [0, -.1])).getHexString(), setFace = f => { const k = JSON.stringify(f); if (k !== fk) { fk = k; AV.face(fg, 512, 438, f, brow); ft.needsUpdate = true; } };
    const h = p.hair, st = p.style, hb = (w, q, d, x, y, z, ...r) => H.add(b(w, q, d, h, x, y, z, { b: .035, r: .6 }, ...r));
    if (h) { hb(.93, .22, .82, 0, .81, -.02); hb(.93, .56, .2, 0, .56, -.34); for (const s of [-1, 1]) hb(.07, .3, .34, s * .445, .64, -.12);
      if (st === 'messy') { for (const [x, y, z, w, r] of [[-.33, .74, .35, .27, .12], [-.07, .77, .38, .27, -.1], [.2, .75, .37, .28, .14], [.38, .72, .3, .2, -.1]]) hb(w, .22, .2, x, y, z, 0, 0, r); for (const [x, z, w, r] of [[-.28, .12, .34, .16], [.08, .2, .36, -.12], [.3, -.1, .32, .14], [-.1, -.2, .4, -.1]]) hb(w, .2, w, x, .96, z, r * .6, 0, r); }
      if (st === 'puffs') { hb(.9, .14, .16, 0, .76, .36); for (const s of [-1, 1]) { hb(.38, .42, .42, s * .66, .72, -.12, 0, 0, s * .12); hb(.26, .24, .3, s * .7, .42, -.12, 0, 0, s * .12); H.add(b(.1, .26, .26, p.tie ?? '#ffd93b', s * .475, .74, -.12, S)); } }
      if (st === 'long') { hb(.95, 1.2, .2, 0, .26, -.36); for (const s of [-1, 1]) hb(.13, .98, .42, s * .455, .36, .04); hb(.5, .2, .16, -.2, .78, .37, 0, 0, .1); hb(.36, .18, .16, .25, .79, .37, 0, 0, -.16); }
      if (st === 'swept') { hb(.96, .24, .42, .02, .92, .22, 0, 0, .14); hb(.4, .22, .18, .26, .8, .37, 0, 0, -.14); hb(.42, .16, .18, -.24, .78, .36, 0, 0, .06); }
      if (st === 'bun') { hb(.4, .38, .3, 0, .86, -.52); hb(.92, .15, .16, 0, .77, .36); hb(.5, .12, .5, .1, .95, .06, 0, 0, .06); } }
    if (p.glasses) for (const s of [-1, 1]) { const x = s * .165, y = .435, q = (w, k, a, e) => H.add(b(w, k, .04, p.glasses, x + a, y + e, .39, { b: .012 })); q(.3, .038, 0, .135); q(.3, .038, 0, -.135); q(.038, .3, -.132, 0); q(.038, .3, .132, 0); q(.16, .04, s * .21, .06); H.add(b(.03, .04, .42, p.glasses, s * .435, y + .06, .18, { b: .01 })); }
    if (p.phones) H.add(b(1.0, .08, .16, p.phones, 0, .98, 0), ...[-1, 1].map(s => b(.12, .34, .3, p.phones, s * .49, .5, 0)));
    if (p.crown) H.add(b(.7, .14, .7, '#ffc93b', 0, .98, 0, { b: .02, m: .4, r: .35 }), ...[-1, 0, 1].flatMap(i => [-1, 1].map(s => b(.14, .2, .1, '#ffc93b', i * .28, 1.12, s * .3, { b: .02, m: .4, r: .35 }))));
    if (p.cap) H.add(b(.96, .24, .86, p.cap, 0, .86, 0), b(.7, .06, .36, p.cap, 0, .77, .5, S, .1));
    [body, H, ...legs, ...arms].forEach(bake); const tall =  p.crown ? 1.2 : 1.05;
    g.userData = { av: 1, body, H, legs, arms, setFace, seed: rnd() * 9, def: p.face ?? {}, dim: { av: 1, top: 1.96 + tall, chin: 2.01, w: .95, chest: 1.5, hat: { messy: 1.02, swept: 1.02 }[p.style] ?? .95, hw: .52, hands: true, hand: .78, sit: .71, faceY: .43, faceZ: .4, lo: { face: .69, close: .57, mid: .36 }, side: { face: .52, close: .82 } } }; return g; };
  /* ---------- movement: stiff parts, quick changes, a short hold at the end of every swing. Nothing stretches ---------- */
  const snap = p => { const s = sin(p); return Math.sign(s) * Math.abs(s) ** .62; };
  /** one step cycle. p = phase, fast = running, k = 0..1 how much (soft start and stop) */
  AV.gait = (p, fast, k = 1) => { const s = snap(p) * k, A = fast ? .98 : .6, l = s * A, c = abs(cos(p)); return { l, r: -l, L: [-s * (fast ? 1.35 : .62) - (fast ? .15 * k : 0), .1], R: [s * (fast ? 1.35 : .62) - (fast ? .15 * k : 0), .1], y: AV.leg * (cos(l) - 1) * .9 + (fast ? .2 : .045) * c * k, rz: s * (fast ? .03 : .022), b: [fast ? .24 * k : .03 * k, s * -.1, 0], h: [fast ? -.16 * k : 0, s * .1, 0] }; };
  /** radians for each metre, so that the feet don't slide */
  AV.pace = fast => fast ? 1.7 : 2.75;
  AV.act = (g, o, talk, k, t) => { const u = g.userData, L = o.L ?? [0, .12], R = o.R ?? [0, .12], h = o.h ?? [0, 0, 0], b = o.b ?? [0, 0, 0], s = o.s ?? 1, q = Math.max(0, o.sq ?? 0), out = v => Math.abs(v) < .13 ? v * .25 : v; g.scale.setScalar(s);
    u.arms[0].rotation.set(L[0] + .025 * sin(t * 1.7) - q, 0, -out(L[1])); u.arms[1].rotation.set(R[0] - .025 * sin(t * 1.7) - q, 0, out(R[1])); u.legs[0].rotation.x = o.l ?? 0; u.legs[1].rotation.x = o.r ?? 0;
    u.H.rotation.set(h[0] + (talk ? -.07 * k + .03 * sin(t * 8) : 0), h[1] + .035 * sin(t * .9), h[2] + (talk ? .04 * sin(t * 5) : 0)); u.body.rotation.set(b[0] + q * 1.1, b[1] + .02 * sin(t * .8), b[2]); };
}
