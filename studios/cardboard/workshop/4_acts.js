// Acting. A movement is a short list of key poses, as on a real animator's table: get ready, do it, settle, hold.
// Arms: [out to the side, forward, bend in the same plane, bend forward]. Everything is in radians; 0 hangs straight down.
import { clamp, lerp, TAU } from './0_shapes.js';
import { face } from './3_people.js';
const { sin, cos, PI, abs, min, max, floor, sqrt, pow } = Math;
const N = { L: [.2, .06, 0, .16], R: [.2, .06, 0, .16], lean: 0, turn: 0, tilt: 0, nod: 0, look: 0, ht: 0, y: 0, x: 0, yaw: 0, sq: 1, lL: [0, 0], lR: [0, 0], crouch: 0, fists: 0, roll: 0 };
const p = (L, R, o = {}) => ({ ...(L ? { L } : {}), ...(R ? { R } : {}), ...o }), both = (a, o) => p(a, a, o);
const UP = [2.5, .1, .25, .1], HIP = [.75, -.1, -1.5, .1], CHIN = [-.12, .95, 0, 2.05], FACE = [.16, 1.35, -.35, 1.55], REACH = [.02, 1.2, 0, .25], HUG = [.55, 1.35, -.75, .35], TWO = [.12, .9, -.2, .75];
/* keys: [time, pose, face]. loop: start again after this many seconds. Faces here win over the mood. */
const G = o => ({ eyes: 'glad', ...o });
export const ACTS = {
  idle: { keys: [[0, p(0, 0, { tilt: .02, ht: .03 })], [1.1, p([.24, .06, 0, .2], 0, { tilt: -.025, ht: -.04 })]], loop: 2.3 },
  cheer: { keys: [[0, both([.5, .5, 0, .8], { crouch: .55, lean: .1 })], [.25, both(UP, { y: .42, sq: 1.05 })], [.5, both([2.1, .1, .5, .1], { crouch: .35 })], [.75, both(UP, { y: .1, ht: .12 })], [1, both([2.1, .1, .5, .1], { ht: -.12 })]], loop: 1.25 },
  wave: { keys: [[0, p(0, [1.3, .3, .9, .2])], [.17, p(0, [1.9, .2, .95, .1], { ht: .1, tilt: -.04 })], [.42, p(0, [1.9, .2, .25, .1], { ht: .1, tilt: -.04 })], [.67, p(0, [1.9, .2, .95, .1], { ht: .1, tilt: -.04 })], [.92, p(0, [1.9, .2, .25, .1], { ht: .05 })]], loop: 1.1 },
  point: { keys: [[0, p(0, [.3, -.3, 0, .9], { lean: -.06 })], [.25, p([.35, -.1, 0, .3], [1.35, .55, 0, .05], { lean: .08, tilt: -.06, ht: -.05 })], [1.4, p([.35, -.1, 0, .3], [1.2, .55, .1, .2], { lean: .05 })], [1.6, p([.35, -.1, 0, .3], [1.38, .55, 0, .02], { lean: .09 })]], loop: 2.6 },
  think: { keys: [[0, p([.1, .75, -.7, 1.0], CHIN, { ht: .13, nod: .03 })], [1.1, p([.1, .75, -.7, 1.0], CHIN, { ht: -.1, nod: -.1 })]], loop: 2.2, face: { look: [.5, .7] } },
  look_around: { keys: [[0, p(0, 0, { look: -.6, lean: .05 })], [.9, p(0, 0, { look: 0, nod: .08 })], [1.15, p(0, 0, { look: .6, lean: .05 })]], loop: 2.1 },
  shiver: { keys: [[0, both([-.05, .95, -.55, 1.5], { tilt: .03, x: .015, crouch: .2 })], [.17, both([-.05, .95, -.5, 1.55], { tilt: -.03, x: -.015, crouch: .2 })]], loop: .33, fast: 1 },
  laugh: { keys: [[0, both([.1, .75, -.9, .9], { lean: -.16, nod: -.22 }), G({ mouth: 'laugh' })], [.25, both([.1, .8, -.9, 1], { lean: .1, nod: .1 }), G({ mouth: 'open' })], [.5, both([.1, .75, -.9, .9], { lean: -.12, nod: -.18 }), G({ mouth: 'laugh' })]], loop: .67 },
  sleep: { keys: [[0, both([.12, .2, 0, .2], { ht: .26, nod: .12 })], [1.2, both([.16, .2, 0, .2], { ht: .3, nod: .2, sq: 1.025 })]], loop: 2.4, face: { eyes: 'shut', mouth: 'small' } },
  cry: { keys: [[0, both(FACE, { nod: .25, lean: .12 })], [.33, both(FACE, { nod: .32, lean: .2, y: .01 })]], loop: .67, face: { eyes: 'shut', mouth: 'wobble', tilt: .35 } },
  jump: { keys: [[0, both([.3, -.5, 0, .2], { crouch: 1, lean: .22, sq: .94 })], [.25, both([2.3, .3, .2, .1], { y: .34, sq: 1.07, lL: [.1, .2], lR: [-.1, .3] })], [.42, both([2.5, .3, .2, .1], { y: .62, sq: 1.03, lL: [-.5, .9], lR: [-.5, .9] })], [.58, both([2.1, .3, .2, .1], { y: .3, sq: 1.04 })], [.75, both([.9, .2, 0, .3], { crouch: .9, lean: .16, sq: .93 })], [.95, both([.35, .1, 0, .2], { crouch: .1 })]], loop: 1.25, fast: 1 },
  dance: { keys: [[0, p([2.3, .1, .3, 0], HIP, { tilt: .14, x: .1, ht: .12, lR: [-.35, .8] })], [.5, p(HIP, [2.3, .1, .3, 0], { tilt: -.14, x: -.1, ht: -.12, lL: [-.35, .8] })], [1, both([1.3, .1, 1.2, 0], { crouch: .5, y: 0 })], [1.25, both([1.5, .1, 1.3, 0], { y: .2, sq: 1.04 })], [1.5, both([1.3, .1, 1.2, 0], { crouch: .4 })], [1.75, both([1.5, .1, 1.3, 0], { y: .2, sq: 1.04 })]], loop: 2 },
  spin: { keys: [[0, both([.4, -.4, 0, .3], { yaw: -.5, crouch: .5 })], [.25, both([1.5, .1, 0, .1], { yaw: 1.5, y: .1 })], [.42, both([1.5, .1, 0, .1], { yaw: 3.3, y: .16 })], [.58, both([1.5, .1, 0, .1], { yaw: 5.1, y: .1 })], [.75, both([1.2, .1, .4, .1], { yaw: TAU + .25, crouch: .35 })], [1, both([2, .1, .4, .1], { yaw: TAU })]], loop: 1.75, fast: 1 },
  fly: { keys: [[0, both([1.9, .1, .1, 0], { y: .75, lean: .28, lL: [.5, .4], lR: [.3, .5] })], [.33, both([1.1, .1, -.1, 0], { y: .95, lean: .28, lL: [.3, .5], lR: [.5, .4] })]], loop: .67, air: 1 },
  float: { keys: [[0, both([1.1, .2, .1, .2], { y: .45, tilt: .1, lL: [-.3, .6], lR: [.2, .5] })], [1.1, both([1.4, .2, .1, .2], { y: .75, tilt: -.1, lL: [.2, .5], lR: [-.3, .6] })]], loop: 2.2, air: 1, slow: 1 },
  sneeze: { payoff: .55, keys: [[0, both([.3, .3, 0, .6])], [.17, both([.9, .2, .4, .9], { lean: -.1, nod: -.2 }), { mouth: 'o', eyes: 'half' }], ['-.45', both([1.2, .1, .6, .9], { lean: -.24, nod: -.42, sq: 1.05 }), { mouth: 'o', ms: 1.3, eyes: 'shut' }], ['0', both([.9, -.7, 0, .2], { lean: .5, nod: .35, sq: .92, crouch: .5 }), { mouth: 'laugh', eyes: 'shut', ms: 1.15 }], ['.33', both([.4, .1, 0, .3], { lean: .05 }), { mouth: 'small', wide: 1.12 }]], fast: 1 },
  hiccup: { keys: [[0, both([.6, .2, .3, .4], { y: .24, sq: 1.08, nod: -.15 }), { mouth: 'o', wide: 1.15, brow: .08 }], [.25, both([.3, .1, 0, .3], { crouch: .4, sq: .95 }), { mouth: 'small' }], [.42, p(0, 0), { mouth: 'wobble' }]], loop: .9 },
  eat_lollipop: { keys: [[0, p([.02, 1.1, -.2, 1.35], 0, { nod: .06 }), { mouth: 'open' }], [.5, p([.02, 1.25, -.25, 1.6], 0, { nod: .12 }), { mouth: 'tongue', eyes: 'glad' }]], loop: 1, hold: 'lolly' },
  sit: { keys: [[0, both([.25, .5, 0, .45], { sit: 1 })], [1.3, both([.28, .5, 0, .5], { sit: 1, ht: .06 })]], loop: 2.6 },
  lie: { keys: [[0, both([.1, .5, 0, .6], { lie: 1 })]], face: { eyes: 'shut', mouth: 'small' } },
  kneel: { keys: [[0, both(TWO, { crouch: 1.35, lean: .25, nod: .15 })]] },
  sneak: { keys: [[0, both([.25, .9, 0, 1.4], { crouch: .8, lean: .3, lL: [-.5, .5] })], [.5, both([.25, 1, 0, 1.3], { crouch: .7, lean: .25, lR: [-.5, .5] })]], loop: 1 },
  clap: { keys: [[0, both([.35, 1.2, 0, .7])], [.17, both([-.12, 1.2, -.1, .7], { nod: .05 })]], loop: .42 },
  hug: { keys: [[0, both([1.1, .9, 0, .1], { lean: .05 })], [.33, both(HUG, { lean: .16, ht: .16 })], [1.2, both(HUG, { lean: .2, ht: .2, tilt: .05 })]], loop: 2, face: { eyes: 'glad', mouth: 'smile' } },
  nod: { keys: [[0, p(0, 0, { nod: .24 })], [.25, p(0, 0, { nod: -.08 })], [.5, p(0, 0, { nod: .2 })], [.75, p(0, 0)]], loop: 1.5 },
  shake_head: { keys: [[0, p(0, 0, { look: -.42 })], [.25, p(0, 0, { look: .42 })]], loop: .5 },
  shrug: { keys: [[0, both([.5, .5, .9, .6], { crouch: .1 })], [.25, both([.75, .45, 1.1, .5], { ht: .16, y: .03 })]], loop: 2 },
  hands_on_hips: { keys: [[0, both(HIP, { lean: -.05 })], [1.2, both(HIP, { lean: -.05, ht: .1 })]], loop: 2.4 },
  cover_mouth: { keys: [[0, p(0, [-.1, 1.2, -.25, 1.75], { lean: .05 })]], face: { mouth: 'small', wide: 1.12 } },
  cover_ears: { keys: [[0, both([1.5, .2, 1.9, .3], { crouch: .3, nod: .1 })]], face: { eyes: 'shut' } },
  peek: { keys: [[0, p(0, 0, { tilt: .3, ht: .1, lean: .12 })], [1, p(0, 0, { tilt: .05, ht: 0 })], [1.3, p(0, 0, { tilt: .32, ht: .12, lean: .12 })]], loop: 2.4 },
  reach: { keys: [[0, both([.15, .8, 0, .9], { lean: .05 })], [.25, both(REACH, { lean: .18 })]] },
  reach_up: { keys: [[0, both([.3, 1.4, 0, .6], { crouch: .3 })], [.25, both([.1, 2.9, 0, .05], { nod: -.35, y: .04 })], [.8, both([.1, 2.7, 0, .2], { nod: -.3 })], [1, both([.1, 2.95, 0, 0], { nod: -.35, y: .08 })]], loop: 1.4 },
  push: { keys: [[0, both([.02, 1.35, 0, .5], { lean: .42, lL: [-.5, .5], lR: [.5, .1] })], [.33, both([.02, 1.35, 0, .2], { lean: .5, lL: [.5, .1], lR: [-.5, .5] })]], loop: .67 },
  pull: { keys: [[0, both([.02, 1.3, 0, .15], { lean: -.3, lL: [-.4, .2], lR: [.2, .2] })], [.4, both([.02, 1.1, 0, .6], { lean: -.42, lL: [-.5, .2], lR: [.1, .3] })]], loop: .8 },
  knock: { keys: [[0, p(0, [.15, 1.25, 0, 1.1], { lean: .05 })], [.17, p(0, [.05, 1.4, 0, .6], { lean: .12 })]], loop: .42, fists: 1 },
  craft: { keys: [[0, p([.1, .85, -.3, .9], [.1, .95, -.3, .6], { nod: .22, lean: .1 })], [.25, p([.1, .85, -.3, .9], [-.1, 1.05, -.3, .75], { nod: .26, lean: .13 })], [.5, p([.05, .95, -.3, .8], [.25, .9, -.2, .7], { nod: .22, lean: .1, ht: .06 })]], loop: .75, face: { mouth: 'tongue' } },
  paint: { keys: [[0, p([.3, .5, 0, .8], [.1, 1.5, .1, .5], { lean: .06 })], [.33, p([.3, .5, 0, .8], [.5, 1.3, .2, .4], { lean: .06 })], [.66, p([.3, .5, 0, .8], [.2, 1.15, 0, .6], { lean: .08 })]], loop: 1, hold: 'paintbrush' },
  stir: { keys: [[0, p([.3, .6, -.2, .7], [-.1, .95, -.3, .7], { nod: .15 })], [.25, p([.3, .6, -.2, .7], [.2, 1.05, -.2, .5], { nod: .15 })], [.5, p([.3, .6, -.2, .7], [.3, .85, -.2, .8], { nod: .18 })]], loop: .75, hold: 'spoon' },
  read: { keys: [[0, both([.05, .8, -.3, 1.05], { nod: .2 })], [1.4, both([.05, .8, -.3, 1.05], { nod: .16, ht: .07 })]], loop: 2.8, face: { look: [0, -.8] }, hold2: 'book' },
  eat: { keys: [[0, p(0, [0, .9, -.3, 1.2], { nod: .05 }), { mouth: 'open' }], [.33, p(0, [0, 1.15, -.35, 1.75], { nod: .1 }), { mouth: 'laugh', ms: .8 }], [.58, p(0, [0, .9, -.3, 1.2]), { mouth: 'small', eyes: 'glad' }], [.83, p(0, [0, .9, -.3, 1.2]), { mouth: 'flat', eyes: 'glad' }]], loop: 1.1 },
  show: { keys: [[0, both([.1, .9, -.1, 1], { crouch: .2 })], [.25, both([.12, 1.55, -.1, .3], { lean: -.06, y: .02 })]] },
  hold_up: { keys: [[0, both([.1, .9, 0, 1], { crouch: .5 })], [.25, both([.18, 2.85, -.1, .1], { lean: -.06, nod: -.18, y: .03 })]] },
  sweep: { keys: [[0, p([.2, .7, -.3, .6], [-.1, .9, -.4, .5], { turn: -.3, lean: .15 })], [.42, p([-.1, .9, -.4, .5], [.2, .7, -.3, .6], { turn: .3, lean: .15 })]], loop: .84 },
  climb: { keys: [[0, p([.15, 2.6, 0, .2], [.15, 1.7, 0, .9], { lL: [-.2, .2], lR: [-1, 1.3] })], [.33, p([.15, 1.7, 0, .9], [.15, 2.6, 0, .2], { lL: [-1, 1.3], lR: [-.2, .2] })]], loop: .67 },
  fall_over: { keys: [[0, both([1.6, .4, .4, .2], { lean: -.25, y: .1 }), { mouth: 'o', wide: 1.18 }], [.25, both([1.9, .4, .4, .2], { lean: -.5, y: .18, lL: [-.9, .4], lR: [-.7, .4] }), { mouth: 'o', wide: 1.18 }], [.5, both([.7, -.4, 0, .1], { sit: 1, sq: .93 }), { mouth: 'wobble', eyes: 'shut' }], [.83, both([.7, -.4, 0, .1], { sit: 1 }), { mouth: 'small' }]], fast: 1 },
  bow: { keys: [[0, p(0, 0)], [.33, p([.3, -.4, 0, .1], [-.1, .8, -.6, .9], { lean: .75, nod: .2 })], [1, p([.3, -.4, 0, .1], [-.1, .8, -.6, .9], { lean: .75, nod: .2 })], [1.25, p(0, 0)]], loop: 2.5 },
  stomp: { keys: [[0, both([.35, .1, 0, .7], { lL: [-.8, 1.1], tilt: .06 })], [.25, both([.35, .1, 0, .5], { crouch: .25 })], [.42, both([.35, .1, 0, .7], { lR: [-.8, 1.1], tilt: -.06 })], [.67, both([.35, .1, 0, .5], { crouch: .25 })]], loop: .84, fists: 1 },
  gasp: { keys: [[0, both([.4, .5, 0, .8], { crouch: .3 })], [.17, both([.9, .8, .5, 1.2], { lean: -.16, y: .06, sq: 1.04 }), { mouth: 'o', wide: 1.18, brow: .1 }], [.6, both([.8, .8, .5, 1.2], { lean: -.1 }), { mouth: 'o', wide: 1.12, brow: .08 }]] },
};
// carrying: what the arms do while something is held
export const GRIP = { two: { L: [-.02, .92, -.12, .62], R: [-.02, .92, -.12, .62] }, one: { R: [.1, .75, -.1, .95] }, up: { L: [.16, 2.85, -.1, .1], R: [.16, 2.85, -.1, .1] }, balloon: { R: [.3, 1.5, 0, .9] } };
export const MOODS = {
  happy: { mouth: 'smile', brow: .02 }, excited: { mouth: 'grin', brow: .06, wide: 1.06 }, amazed: { mouth: 'open', brow: .08, wide: 1.1 }, laughing: { mouth: 'laugh', eyes: 'glad' }, puzzled: { mouth: 'wobble', tilt: .16, brow: .03 }, sleepy: { mouth: 'small', eyes: 'low' }, sad: { mouth: 'frown', eyes: 'half', tilt: .3, brow: .02 }, surprised: { mouth: 'o', wide: 1.12, brow: .1 },
  proud: { mouth: 'smile', eyes: 'glad', brow: .05 }, worried: { mouth: 'wobble', tilt: .32, brow: .05 }, cross: { mouth: 'frown', eyes: 'half', tilt: -.3, brow: -.05 }, scared: { mouth: 'wobble', wide: 1.16, tilt: .3, brow: .09 }, terrified: { mouth: 'o', wide: 1.3, tilt: .5, brow: .14 }, shy: { mouth: 'smile', eyes: 'half', look: [-.5, -.6], tilt: .15 }, cheeky: { mouth: 'grin', eyes: 'half', tilt: -.12 }, calm: { mouth: 'smile', eyes: 'half' }, determined: { mouth: 'flat', tilt: -.26, brow: -.03 }, loving: { mouth: 'smile', eyes: 'glad' }, yummy: { mouth: 'tongue', eyes: 'glad' },
};
const KEYS = Object.keys(N), mix = (a, b, k) => { const o = {}; for (const n of KEYS) { const x = a[n] ?? N[n], y = b[n] ?? N[n]; o[n] = Array.isArray(x) ? x.map((v, i) => lerp(v, y[i], k)) : lerp(x, y, k); } o.sit = lerp(a.sit ?? 0, b.sit ?? 0, k); o.lie = lerp(a.lie ?? 0, b.lie ?? 0, k); return o; };
/** The pose l seconds into an action that lasts d. Moves take two drawn pictures, go slightly too far, then settle and hold. */
export function pose(name, l, d = 3) {
  const A = ACTS[name] ?? ACTS.idle, pay = A.payoff ? d * A.payoff : 0, ks = A.keys.map(([t, q, f]) => [typeof t === 'string' ? pay + +t : t, q, f]); const turn = A.loop ? floor(l / A.loop) : 0, q = A.loop ? l - turn * A.loop : l; let i = ks.length - 1; while (i > 0 && ks[i][0] > q + 1e-4) i--;
  const from = i ? ks[i - 1][1] : turn ? ks[ks.length - 1][1] : N, mv = A.slow || (ks[i + 1]?.[0] ?? A.loop ?? 9) - ks[i][0] > .9 && A.loop > 2 ? .42 : .25, u = (q - ks[i][0]) / mv, k = u >= 1 ? 1 : 1 - pow(1 - min(1, u + .33), 2.2), over = u > .5 && u < 1 && !A.slow ? 1.07 : k; const r = mix(from, ks[i][1], u >= 1 ? 1 : over); if (name === 'spin' && turn && i === 0) r.yaw = lerp(0, -.5, k); return { ...r, face: { ...A.face, ...(ks[i][2] ?? {}) }, fists: A.fists ?? 0, air: A.air };
}
/** Walking: contact, down, passing, up. ph counts steps. */
export function stride(ph, run, human) { const s = sin(ph * PI), c = cos(ph * PI), a = run ? .85 : .55, b = run ? .9 : .42; return { ...N, L: [.16, -s * b * -1, 0, run ? 1.25 : .3], R: [.16, s * b * -1, 0, run ? 1.25 : .3], lL: [-s * a, max(0, c) * (run ? 1.3 : .75)], lR: [s * a, max(0, -c) * (run ? 1.3 : .75)], y: run ? abs(c) * .13 : abs(c) * .03, lean: run ? .22 : .05, tilt: c * (human ? .035 : .1), ht: -c * .04, turn: s * .1, sit: 0, lie: 0, face: {} }; }
/** Puts a pose on a puppet. seat: height of what it sits or lies on. Returns nothing. */
export function wear(a, q, { x = 0, y = 0, z = 0, yaw = 0, seat = 0, breath = 0, hx = 0, hy = 0 } = {}) {
  const u = a.userData, s0 = u.size, sit = q.sit ?? 0, lie = q.lie ?? 0, c = clamp(q.crouch, 0, 1.5) * .85, drop = (u.tl + u.sl) * (1 - cos(c)) ; a.position.set(x + q.x, y + q.y * s0, z); a.rotation.set(0, yaw + q.yaw, 0);
  u.hip.position.set(0, u.legH - drop, 0); u.hip.rotation.set(0, 0, 0);
  if (sit > 0) a.position.y = lerp(a.position.y, seat + (.1 - u.legH) * s0, sit); if (lie > 0) { a.rotation.set(0, 0, lie * PI / 2); a.position.y = lerp(a.position.y, seat + .34 * s0, lie); a.position.x += lie * u.h * .5; }
  const b = 1 + breath * .012; u.body.rotation.set(q.lean, q.turn, q.tilt); u.body.scale.set(1 / sqrt(q.sq), q.sq * b, 1 / sqrt(q.sq)); u.head.rotation.set(q.nod + hx - q.lean * .45, q.look + hy, q.ht - q.tilt * .5);
  u.arm.forEach((m, i) => { const [out, fwd, ez, el] = i ? q.R : q.L; m.sh.rotation.set(-fwd, 0, m.s * out); m.el.rotation.set(-el, 0, m.s * ez); const f = (i ? q.fistR : q.fistL) ?? q.fists; m.fist.visible = !!f; m.open.visible = !f; });
  u.leg.forEach((m, i) => { const [sw, kn] = i ? q.lR : q.lL, hi = lerp(sw - c, seat > .15 ? -1.5 : -1.42, sit), ki = lerp(kn + 2 * c, seat > .15 ? 1.45 : .05, sit); m.hip.rotation.set(hi, 0, m.s * lerp(.02, .12, sit)); m.kn.rotation.x = ki; m.foot.rotation.x = lerp(-(sw + kn) * .55 - c, 0, sit); });
}
/** Ears, tails, wings and trunks follow a little later than the body. */
export function trail(a, t, q) { const u = a.userData, k = floor(t * 4) / 4, w = sin(k * 3.1); u.ears?.forEach((e, i) => e.rotation.x = -.06 - (q.y ?? 0) * .5 + w * .03); if (u.tail) { u.tail.rotation.y = .5 + sin(k * 4.2) * .28; u.tail.rotation.z = w * .06; } u.wings?.forEach((g, i) => { const f = q.air ? sin(floor(t * 12) / 12 * TAU * 3) * .6 : sin(k * 2.2) * .1; g.rotation.y = (i ? 1 : -1) * (.3 + f); }); u.trunk?.forEach((g, i) => g.rotation.x = (i ? -.17 : -.1) + sin(k * 2.4 + i * .5) * .07); }
