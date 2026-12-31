// Plays a compiled episode (window.EPISODE). The vocabulary here must match pipeline/vocab.py.
import * as K from './kit.js';
import { props } from './extras.js';
const { THREE, TAU, rng, clamp, lerp, seg, ease, outBack, outElastic, W, H, R, scene, cam, sets, boy, dragon, animals, glow, hemi, key, S, cut, at, mat, face, grp, sparks, pool, drops, held } = K;
const { sin, cos, abs, PI, min, max, floor, exp } = Math;
const E = window.EPISODE, FPS = E.fps, Z = .9;

Object.values(sets).forEach(s => scene.add(s)); scene.add(K.cake);
sets.cakeSet.add(at(cut(S.ell(1.15), .1, '#fff0a0'), 0, 3.6, -10.8));
/* conveyor is the factory with the belt running */
for (const s of Object.values(sets)) s.children.forEach(o => { if (o.position.z > .15 && abs(o.position.x) < 2.7 && o.position.y < 2) o.userData.near = true; });
const LIGHT = { space: ['#e6dcff', '#8a78d8', 1.6, 2.3], underwater: ['#e2fbff', '#5fb7c9', 1.8, 2.2], snow: ['#ffffff', '#cfe2f5', 1.85, 2.3] };
Object.assign(props, {
  golden_box: { o: K.box, w: 1.9, h: 1.5, open: k => K.lid.rotation.x = -1.95 * k },
  cake: { o: K.cake, w: 3.9, h: 5.2, back: true, open: k => K.cakeTop.rotation.x = -1.75 * k },
});
const ACT = { boy: { o: boy, w: 1.66, h: 2.65 }, dragon: { o: dragon, w: 1.66, h: 1.85, s: 1.08 } };
['bunny', 'bear', 'cat', 'chick', 'elephant', 'frog'].forEach((n, i) => ACT[n] = { o: animals[i], w: 1.05, h: 1.45, s: 1.5, animal: true });
const everything = [...Object.values(props).map(p => p.o)];

/* ---------- moods and actions ---------- */
const MOOD = {
  happy: { mouth: 'smile', brow: .03 }, amazed: { mouth: 'open', ms: 1.2, wide: 1.13, brow: .1 }, laughing: { mouth: 'open', eyes: 'happy', ms: 1.25 }, puzzled: { mouth: 'wob', tilt: .22, brow: .04 },
  sleepy: { mouth: 'smile', eyes: 'squint', ms: .8 }, sad: { mouth: 'wob', brow: .05, tilt: .3, look: [0, -.6] }, surprised: { mouth: 'o', wide: 1.16, brow: .12, ms: 1.1 }, proud: { mouth: 'smile', eyes: 'happy', brow: .06 },
};
const LOOK = { camera: [0, 0], up: [0, .75], down: [0, -.6], left: [-.8, 0], right: [.8, 0], up_left: [-.6, .6], up_right: [.6, .6], down_left: [-.6, -.5], down_right: [.6, -.5] };
const setArms = (c, l, r, fl = 0, fr = 0) => { const a = c.userData.arms; a[0].rotation.set(-fl, 0, -l); a[1].rotation.set(-fr, 0, r); };
const head = c => c.userData.head, bodyOf = c => c.userData.body;
const ACTIONS = {
  idle: (c, t) => setArms(c, .25 + sin(t * 3) * .08, .25 - sin(t * 3) * .08),
  cheer: (c, t, l) => { setArms(c, 2.4 + sin(t * 17) * .3, 2.4 + cos(t * 17) * .3); c.position.y += K.hop(l, .5, .28); },
  wave: (c, t) => { setArms(c, .3, 2.45 + sin(t * 14) * .4); head(c).rotation.z += .08; },
  point: (c, t, l) => { setArms(c, .3, 1.75 + sin(t * 9) * .08, 0, .5); head(c).rotation.z -= .06; },
  walk: (c, t) => legs(c, t, 9, .5), run: (c, t) => { legs(c, t, 15, .8); bodyOf(c).rotation.x += .1; },
  jump: (c, t, l) => { const h = K.hop(l, .62, .75); c.position.y += h; setArms(c, 1.2 + h * 1.6, 1.2 + h * 1.6); squash(c, h < .1 ? .88 : 1.05); },
  dance: (c, t, l) => { const b = floor(l * 2) % 2 ? 1 : -1, k = sin((l * 2 % 1) * PI); setArms(c, b > 0 ? 2.6 : .7, b > 0 ? .7 : 2.6); bodyOf(c).rotation.z += b * k * .2; c.position.x += b * k * .13; c.position.y += k * .12; },
  spin: (c, t, l) => { setArms(c, 1.6, 1.6); c.rotation.y += TAU * ease(clamp((l % 1.5) / 1.1)); c.position.y += K.hop(l, .75, .2); },
  look_around: (c, t, l) => { setArms(c, .4, .4); head(c).rotation.y += sin(l * 2.6) * .5; return { look: [sin(l * 2.6) * .8, .1] }; },
  think: (c, t, l) => { setArms(c, .3, .5); c.userData.arms[1].rotation.set(-2.5, 0, -.45 + sin(l * 20) * .08); head(c).rotation.z += .14 * sin(l * 2.5); },
  shiver: (c, t) => { setArms(c, .15, .15, 1.2, 1.2); c.position.x += sin(t * 60) * .025; bodyOf(c).rotation.z += sin(t * 55) * .02; },
  laugh: (c, t, l) => { setArms(c, .7, .7, .9, .9); bodyOf(c).rotation.x += -.1 + abs(sin(l * 12)) * .12; c.position.y += abs(sin(l * 12)) * .05; return { eyes: 'happy', mouth: 'open', ms: 1.25 }; },
  sleep: (c, t, l) => { setArms(c, .15, .15); head(c).rotation.z += .28; const b = sin(l * 2.6) * .035; bodyOf(c).scale.set(1 + b, 1 + b, 1 + b); return { eyes: 'blink', mouth: 'o', ms: .55 + sin(l * 2.6) * .15 }; },
  cry: (c, t, l) => { setArms(c, .3, .3, 2, 2); head(c).rotation.x += .2; c.position.y += abs(sin(l * 8)) * .03; return MOOD.sad; },
  fly: (c, t, l) => { setArms(c, 1.6 + sin(t * 10) * .4, 1.6 + sin(t * 10) * .4); c.position.y += .7 + sin(l * 3.2) * .25; bodyOf(c).rotation.z += sin(l * 1.6) * .12; },
  eat_lollipop: (c, t, l) => { setArms(c, .5, .5 + .3 * sin(t * 8), 1.35 + (sin(l * 7) * .5 + .5) * .4, .3); c.userData.arms[0].add(held); held.visible = true; const s = c === boy ? .95 : .7; held.scale.setScalar(s); held.position.set(0, c === boy ? -.56 : c === dragon ? -.28 : -.12, .08); held.rotation.set(1.45 + (sin(l * 7) * .5 + .5) * .4, 0, 0); return { mouth: 'open' }; },
  // timed gags: the payoff lands at 55% of the shot; the sound track uses the same moment
  sneeze: (c, t, l, d) => gag(c, t, l, d, 1), hiccup: (c, t, l) => { const k = (l % .9), j = k < .22 ? sin(k / .22 * PI) : 0; setArms(c, .3 + j * 1.4, .3 + j * 1.4); c.position.y += j * .32; squash(c, 1 + j * .12); return j > .2 ? { mouth: 'o', ms: 1.3, wide: 1.18, brow: .12 } : { mouth: 'wob' }; },
};
function gag(c, t, l, d) { const z = l - d * .55, w = ease(seg(l, .1, d * .5)), b = z > 0 ? exp(-z * 5) : 0; head(c).rotation.x += z < 0 ? -.4 * w : .42 * b; bodyOf(c).rotation.x += z < 0 ? -.14 * w : .2 * b; squash(c, z < 0 ? 1 + .1 * w : 1 - .1 * b); setArms(c, z < 0 ? .3 + w * .9 : 2.2 * b + .3, z < 0 ? .3 + w * .9 : 2.2 * b + .3); return z < 0 ? { mouth: 'o', ms: 1 + w * .5, eyes: l < .3 ? 'open' : 'squint' } : z < .3 ? { mouth: 'open', eyes: 'happy', ms: 1.5 } : { mouth: 'o', look: [0, .5], wide: 1.12 }; }
function legs(c, t, rate, amp) { if (c.userData.legs) K.walk(c, t, amp, rate); else { c.position.y += abs(sin(t * rate)) * .1; bodyOf(c).rotation.z = sin(t * rate) * .1; setArms(c, .5, .5); } }
function squash(c, y) { bodyOf(c).scale.set(1 / Math.sqrt(y), y, 1 / Math.sqrt(y)); }
const PROP = {
  still: () => 0, shake: (o, t) => { o.rotation.z = sin(t * 28) * .05; o.position.y += abs(sin(t * 14)) * .05; }, bounce: (o, t, l) => { o.position.y += K.hop(l, .5, .4); }, spin: (o, t, l) => { o.rotation.y += l * 3; },
  open: (o, t, l, d, p) => { if (p.open) p.open(outBack(seg(l, .35, .75))); const q = l - .35; o.scale.y *= q > 0 ? 1 + .15 * sin(q * 22) * exp(-q * 4) : 1; if (q < 0) o.rotation.z = sin(t * 30) * .04; },
  fly_up: (o, t, l, d) => { const k = max(0, l - .5); if (k === 0) o.position.x += sin(t * 50) * .03; o.position.y += k * k * 1.9; o.rotation.z = sin(t * 9) * .05; }, grow: (o, t, l, d) => o.scale.multiplyScalar(lerp(.25, 1, outElastic(seg(l, .1, 1.2)))), float: (o, t, l) => { o.position.y += .35 + sin(l * 2.6) * .16; o.rotation.z = sin(l * 2) * .09; },
};

/* ---------- layout: everyone stands in a row and the camera steps back until they fit ---------- */
const LIFT = { jump: .75, fly: .95, cheer: .28, hiccup: .32, spin: .2 };      // headroom, so captions stay clear
function layout(s) {
  const row = [], back = [];
  for (const c of s.cast) row.push({ ...ACT[c.who], c, w: ACT[c.who].w * (row.length > 2 ? .92 : 1) });
  for (const p of s.props) { const d = props[p.what]; (d.back ? back : row).push({ ...d, p }); }
  // props sit between the people, so nobody is cut off from the action
  const ppl = row.filter(r => r.c), th = row.filter(r => r.p), half = Math.ceil(ppl.length / 2), line = [...ppl.slice(0, half), ...th, ...ppl.slice(half)];
  const gap = .06, tot = line.reduce((a, r) => a + r.w, 0) + gap * max(0, line.length - 1); let x = -tot / 2;
  line.forEach(r => { r.x = x + r.w / 2; r.side = r.x < -.3 ? -1 : r.x > .3 ? 1 : 0; x += r.w + gap; });
  back.forEach(r => { r.x = 0; });
  if (back.length && line.length > 1) { const k = max(1, 3.3 / tot); line.forEach(r => r.x *= k); }
  return { line, back, w: line.reduce((m, r) => max(m, abs(r.x) + r.w / 2), .8) * 2, h: max(1.7, ...line.map(r => r.h + (LIFT[r.c?.do] || 0))), tall: back.length ? 5.2 : 0 };
}
E.shots.forEach(s => s.L = layout(s));
const ENTER = {
  none: () => 0, pop_up: (o, k) => { o.position.y += lerp(-3, 0, outElastic(k)); }, drop_in: (o, k) => { o.position.y += 6 * (1 - ease(min(1, k * 1.6))) ** 1.5; }, zoom_in: (o, k) => o.scale.multiplyScalar(max(.01, outBack(k))),
  walk_in: (o, k, sd, t) => { o.position.x += sd * 3.4 * (1 - k); if (k < 1) { o.rotation.y = -sd * .8; return 'walk'; } }, run_in: (o, k, sd, t) => { const q = min(1, k * 1.7); o.position.x += sd * 3.6 * (1 - q); if (q < 1) { o.rotation.y = -sd * .8; return 'run'; } }, fly_in: (o, k, sd) => { const q = ease(k); o.position.x += sd * 3 * (1 - q); o.position.y += 2.6 * (1 - q); if (k < 1) return 'fly'; },
};

function frameCamera(s, t, l, d) {
  const L = s.L, k = ease(clamp(l / d)); let w = L.w, h = L.h, z = Z, dist, look, cx = 0;
  if (s.camera === 'close_up') { const f = L.line.find(r => r.c?.who === s.focus) ?? L.line.find(r => r.c) ?? L.line[0]; dist = max(f.h * 1.75, f.w / .33) * lerp(1.06, .97, k); look = f.h - .19 * .65 * dist; cx = f.x; }
  else { dist = max(w / .338, h / .40, L.tall ? 10.6 : 0); const H1 = .65 * dist; look = .32 * H1; }
  const p = [cx, look + .15, z + dist], q = [cx, look, 0];
  if (s.camera === 'push_in') p[2] += lerp(.9, 0, k); if (s.camera === 'pull_out') p[2] -= lerp(.8, 0, k) * (L.w < 2.2 ? 1 : .3), p[2] += .35 * k; if (s.camera === 'sway') p[0] += lerp(-.55, .55, k);
  if (s.camera === 'crane_down') { const c = ease(seg(l, 0, min(1.5, d * .55))); p[1] += lerp(3.6, 0, c); q[1] += lerp(3.6, 0, c); }
  K.camera(p, q, 36, p[2] - z);
}

/* ---------- effects ---------- */
const FX = {
  rays: (s, t, l) => { K.boxRays.visible = true; K.boxRays.position.set(0, s.L.h * .55, -1.7); K.boxRays.rotation.z = t * .5; K.boxRays.scale.setScalar(1.25 * outBack(seg(l, 0, .4)) + .01); },
  sparkles: (s, t) => K.sparkle(t, [0, s.L.h * .6, -.35], max(1.2, s.L.w * .5), 24, 1.3),
  candy_fountain: (s, t, l) => K.fountain(l - .35, [0, .9, -.8], 170, { up: 8.4, spread: 2.6, rate: 1.4, front: .1, size: 1 }),
  candy_rain: (s, t) => K.rain(t, 44, -4, -.3, 0, 6, 2.4, 8), confetti: (s, t, l) => drops.forEach((c, i) => { const u = pool[i].userData; c.visible = true; const y = 8 - ((l * (2 + u.v) + u.u * 8) % 8.2); c.position.set((u.s - .5) * 5.5 + sin(l * 3 + u.a) * .2, y, -2.5 + u.w * 2.6); c.rotation.set(l * 4 * u.q, l * 5 * u.s, u.a + l * 2); c.scale.setScalar(1.3); }),
  snowfall: (s, t) => flakes(t, 0), hearts: (s, t) => flakes(t, 1), bubbles: (s, t) => flakes(t, 2), splash: (s, t, l) => { const z = l - .5; if (z > 0 && z < 1) drops.forEach((c, i) => { const u = pool[i].userData; c.visible = true; c.position.set(cos(u.a) * z * 4.5 * (.3 + u.s), 1.4 + sin(u.a) * z * 4 * (.3 + u.v) - 3 * z * z, -.6 + u.w * z); c.rotation.z = u.a + z * 6; c.scale.setScalar(1.6 * (1 - z) + .01); }); },
};
const fl = [[S.star(.13, .05, 6), '#ffffff'], [S.heart(.13), '#ff5f8a'], [S.ring(.15, .11), '#e4f9ff']].map(([sh, c]) => [...Array(34)].map(() => { const m = cut(sh, .04, c, { glow: .25 }); m.visible = false; scene.add(m); return m; }));
function flakes(t, k) { fl[k].forEach((m, i) => { const u = pool[i].userData; m.visible = true; const y = ((t * (k ? .9 : 1.1) * (.7 + u.v * .6) + u.u * 9) % 9); m.position.set((u.s - .5) * 5.5 + sin(t * 2 + u.a) * .2, k ? y : 9 - y, -3.4 + u.w * 3); m.rotation.z = k === 1 ? sin(t * 3 + u.a) * .3 : t * u.q; m.scale.setScalar(.8 + u.q * .7); }); }

/* ---------- captions ---------- */
const out = document.getElementById('o'), ox = out.getContext('2d'), tc = document.createElement('canvas'); tc.width = W; tc.height = 620; const tx = tc.getContext('2d');
const INK = ['#f0304a', '#f27a00', '#1f9e46', '#0f8fd6', '#7a45dd', '#ea3f96'];
function captions(t) {
  for (const c of E.captions) {
    if (t < c.t0 - .01 || t >= c.t1) continue; tx.clearRect(0, 0, W, 620); let y = 0, ci = 0;
    for (const ln of c.lines) { const sz = c.size; tx.font = `${sz}px Chango`; tx.textBaseline = 'alphabetic'; const gap = sz * .32, tot = ln.reduce((s, w) => s + tx.measureText(w[0]).width + w[0].length * 5, 0) + gap * (ln.length - 1), sc = min(1, 930 / tot); y += sz * 1.12 * sc; let x = W / 2 - tot * sc / 2;
      for (const [w, s] of ln) { const k = seg(t, s - .01, s + .2); for (const ch of w) { const cw = tx.measureText(ch).width + 5; if (k > 0) { tx.save(); const r = rng(ci * 31 + floor(t * 5) * 7 + 3); r(); tx.translate(x + cw * sc / 2, y - sz * .36 * sc + (r() - .5) * 7); tx.rotate((r() - .5) * .13); const q = outBack(k) * sc; tx.scale(q, q); tx.textAlign = 'center'; const yy = sz * .36; tx.lineJoin = 'round'; tx.shadowColor = 'rgba(50,20,10,.55)'; tx.shadowBlur = 10; tx.shadowOffsetY = 9; tx.strokeStyle = '#d3a66e'; tx.lineWidth = sz * .27; tx.strokeText(ch, 0, yy + 5); tx.shadowColor = 'transparent'; tx.strokeStyle = '#fffaf0'; tx.lineWidth = sz * .235; tx.strokeText(ch, 0, yy); tx.fillStyle = INK[ci % 6]; tx.fillText(ch, 0, yy); tx.restore(); } ci++; x += cw * sc; } x += gap * sc; } y += 6; }
    ox.drawImage(tc, 0, 135);
  }
}

/* ---------- the closing card: the dragon flies the sign in, the boy taps it, candy bursts out ---------- */
const TAP = 3.0;
function outro(t, l, d) {
  const z = l - TAP, hit = z > 0 ? exp(-z * 6) * sin(z * 26) : 0, k = outBack(seg(l, .05, .95)), y = lerp(8.2, 3.0, k) + sin(l * 3) * .05 * k, sway = sin(l * 2.4) * .05 + hit * .1;
  const g = K.sign; g.visible = true; g.position.set(0, y + (z > 0 ? .16 * exp(-z * 5) : 0), Z - .2); g.rotation.set(0, 0, sway); g.scale.set(1.04 * (1 + hit * .07), 1.04 * (1 - hit * .12), 1.04);
  dragon.visible = true; dragon.scale.setScalar(.82); dragon.position.set(sin(l * 2.4) * .06, y + .5 + abs(sin(t * 9)) * .05, Z - .35); K.idle(dragon, t * 1.6, 1.4); setArms(dragon, .5, z > .2 ? 2.4 + sin(t * 15) * .4 : .5); face(dragon, { mouth: E.talk.some(q => q.who === 'dragon' && t >= q.t0 && t < q.t1) ? ['open', 'o', 'smile'][floor(t * 7.5) % 3] : 'open', eyes: z > .7 && z < 1.4 ? 'happy' : 'open', look: [0, -.3], ms: 1.1 });
  const j = seg(l, TAP - .3, TAP + .3), up = 4 * j * (1 - j) * .62, p = outElastic(seg(l, .1, .9)); boy.visible = true; boy.scale.setScalar(.84); boy.position.set(0, lerp(-2.6, 0, p) + up, Z + .25); K.idle(boy, t);
  if (j > 0 && j < 1) { setArms(boy, .8, 2.55); bodyOf(boy).rotation.z = -.05; } else if (z > 0) setArms(boy, 2.4 + sin(t * 16) * .3, 2.4 + cos(t * 16) * .3); else { setArms(boy, .3, l > 1 ? 2.2 + sin(t * 9) * .12 : .3); }
  const tb = E.talk.some(q => q.who === 'boy' && t >= q.t0 && t < q.t1); face(boy, { mouth: tb ? ['open', 'o', 'smile'][floor(t * 7.5) % 3] : 'open', ms: 1.12, look: z < 0 && !tb ? [0, .7] : [0, 0], wide: 1.08, brow: .07, eyes: z > .9 && z < 1.7 ? 'happy' : 'open' });
  [[0, -1.17, .28], [5, 1.17, .42], [3, -.62, 3.25], [2, .62, 3.35]].forEach(([n, x, at0], i) => { const a = animals[n], q = outElastic(seg(l, at0, at0 + .7)); if (l < at0) return; a.visible = true; a.scale.setScalar(i > 1 ? .95 : 1.25); a.position.set(x, lerp(-1.6, 0, q) + (z > 0 ? K.hop(z + i * .13, .5, .22) : 0), i > 1 ? Z + 1.1 : Z + .1); a.rotation.y = -x * .15; setArms(a, 2.2 + sin(t * 15 + i) * .4, 2.2 + cos(t * 15 + i) * .4); face(a, { mouth: 'open', look: z < 0 ? [0, .6] : [0, 0], eyes: (i + floor(l * 2)) % 5 ? 'open' : 'happy' }); });
  if (z > 0) { K.fountain(z, [0, 3.2, -1.5], 110, { up: 4.4, spread: 1.7, rate: .5, front: -.3, g: 7, size: .95 }); FX.confetti({}, t, z + 1.2); }
}

/* ---------- one frame ---------- */
window.renderFrame = async i => {
  K.setFrame(i); const t = i / FPS; scene.add(held); K.reset(); everything.forEach(o => { o.visible = false; o.scale.set(1, 1, 1); o.rotation.set(0, 0, 0); }); fl.flat().forEach(m => m.visible = false); Object.values(props).forEach(p => p.open?.(0));
  animals.forEach(a => { a.rotation.set(0, 0, 0); a.userData.body.rotation.set(0, 0, 0); a.userData.body.scale.set(1, 1, 1); a.userData.head.rotation.set(0, 0, 0); });
  const s = E.shots.find(q => t >= q.t0 - 1e-6 && t < q.t1 - 1e-6) ?? E.shots.at(-1), l = t - s.t0, d = s.t1 - s.t0; K.tick(t);
  const ride = s.set === 'conveyor', set = sets[ride ? 'factory' : s.set]; set.visible = true; set.children.forEach(o => { if (o.userData.near) o.visible = false; }); set.userData.tick?.(t); const floorY = ride ? .75 : 0; set.position.x = ride ? -((l - d / 2) * .55) : 0;
  if (ride) { K.belt.visible = true; K.belt.position.set(0, 0, Z); K.slats.forEach((b, j) => b.position.set(((j * .4 + t * 1.2) % 16) - 8, .73, 0)); K.wheels.forEach(w => w.rotation.z = -t * 5); }
  const [sky, gnd, hi, ki] = LIGHT[s.set] ?? ['#ffffff', '#e8c4b0', 1.95, 2.5]; hemi.color.set(sky); hemi.groundColor.set(gnd); hemi.intensity = hi; key.intensity = ki; K.light(-5, 10, 8, 0, 0);
  if (s.outro) outro(t, l, d);
  for (const r of s.outro ? [] : [...s.L.line, ...s.L.back]) {
    const o = r.o, sd = r.side || (r.x <= 0 ? -1 : 1), spec = r.c ?? r.p; o.visible = true; o.position.set(r.x, floorY, r.p ? (r.back ? -3 : Z - .35) : Z); const base = r.s ?? 1; o.scale.setScalar(base); r.tick?.(t);
    const dl = spec.delay ?? 0, ll = max(0, l - dl), en = ENTER[spec.enter ?? 'none']; const k = spec.enter && spec.enter !== 'none' ? clamp(ll / min(1, d * .4)) : 1; if (dl && l < dl && spec.enter !== 'none') { o.visible = false; continue; }
    if (r.p) { (PROP[spec.do] ?? PROP.still)(o, t, ll, d, r); en(o, k, sd, t); continue; }
    if (r.side) o.rotation.y = -r.side * .22; if (o.userData.H || r.animal) K.idle(o, t + r.x); const over = en(o, k, sd, t); const act = ACTIONS[over || spec.do] ?? ACTIONS.idle; const f = { look: LOOK[spec.look] ?? LOOK.camera, ...MOOD[spec.mood], ...(act(o, t, ll, d) ?? {}) };
    if (r.animal && !act) setArms(o, .4, .4);
    if (E.talk.some(q => q.who === spec.who && t >= q.t0 && t < q.t1)) { const m = floor(t * 7.5) % 3; f.mouth = ['open', 'o', 'smile'][m]; f.ms = 1.1; }
    const bl = (t + (r.x + 5) * 1.3) % 3.1; if (bl < .13 && (f.eyes ?? 'open') === 'open') f.eyes = 'blink'; face(o, f);
    if (spec.exit === 'run_out') { const q = seg(l, d - .8, d); if (q > 0) { o.position.x += sd * 3.6 * q; o.rotation.y = sd * .8; legs(o, t, 15, .8); } } if (spec.exit === 'fly_out') { const q = seg(l, d - .8, d); o.position.y += 6 * q * q; }
  }
  for (const f of s.fx) FX[f]?.(s, t, l, d); if (s.subscribe) { const g = K.sign; g.visible = K.bell.visible = true; const D = max(s.L.w / .338, s.L.h / .40, s.L.tall ? 10.6 : 0), H1 = .65 * D, y = .32 * H1 + .34 * H1, sc = D / 8.6; g.position.set(0, lerp(y + 4, y, outBack(seg(l, 0, .45))), Z - .3); g.scale.setScalar(.98 * sc); g.rotation.z = sin(l * 6) * .06 * exp(-l * .8); K.bell.visible = false; }
  if (s.outro) K.camera([.12 * sin(l * 1.3), 2.35, Z + 9.7], [0, 2.12, 0], 36, 9.6); else frameCamera(s, t, l, d); if (s.wipe) K.wipe(seg(t, s.t1 - .38, s.t1 + .38)); const pv = E.shots[E.shots.indexOf(s) - 1]; if (pv?.wipe) K.wipe(seg(t, s.t0 - .38, s.t0 + .38));
  [boy, dragon].forEach((c, n) => { const u = c.userData; [u.head, ...u.arms, u.body].forEach((o, k) => { o.rotation.z += K.J(k + n * 9, .016); o.rotation.y += K.J(k + 20 + n * 9, .014); }); });
  R.setRenderTarget(K.rtA); R.render(scene, cam); K.aoM.uniforms.th.value = Math.tan(cam.fov * PI / 360); K.fiM.uniforms.fo.value = cam.userData.focus; K.fiM.uniforms.fl.value = 1 + K.J(77, .012); K.fiM.uniforms.sd.value = i * 13.7 % 900;
  K.pass(K.aoM, K.rtB); K.pass(K.blM, K.rtC); K.pass(K.fiM, null); ox.drawImage(R.domElement, 0, 0); captions(t); return out.toDataURL('image/jpeg', .94).slice(23);
};
const gl = R.getContext(), dbg = gl.getExtension('WEBGL_debug_renderer_info');
window.ready = document.fonts.load('100px Chango').then(() => { K.sign.userData.draw(); return dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : 'unknown'; });
