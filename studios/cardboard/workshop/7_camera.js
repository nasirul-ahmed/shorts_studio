// Camera. A shot is named by what it is for. The distance is worked out from what must be in the picture,
// keeping room for captions at the top and YouTube's buttons at the bottom.
import { THREE, clamp, lerp, ease } from './0_shapes.js';
import { aim, cam, W, H } from './2_stage.js';
const { sin, cos, PI, min, max, abs, tan } = Math, D2 = PI / 180;
// az: turn to the side, el: height angle, xs / ys: how much of the picture the subject fills, yc: where its middle sits (-1 bottom, 1 top)
export const SHOTS = {
  wide: { az: 20, el: 14, xs: 2.05, ys: 1.6, yc: -.14, what: 'set', open: .06, about: 'the whole miniature set' }, full: { az: 15, el: 8, xs: 1.8, ys: 1.02, yc: -.33, what: 'all', open: .075, about: 'everybody from head to feet' }, two: { az: 20, el: 5, xs: 1.74, ys: 1.1, yc: -.2, what: 'waist', open: .065, about: 'two or three friends from the waist up' },
  medium: { az: 22, el: 4, xs: 1.6, ys: 1.25, yc: -.22, what: 'waist', one: 1, open: .055, about: 'one character from the waist up' }, close: { az: 24, el: 3, xs: 1.84, ys: 1.24, yc: -.2, what: 'head', one: 1, open: .04, about: 'one face, paper and feelings' }, detail: { az: 26, el: 24, xs: 1.35, ys: .9, yc: -.12, what: 'thing', open: .035, about: 'a prop, close enough to see the card (focus: the prop)' },
  low: { az: 14, el: -2, xs: 1.74, ys: 1.15, yc: -.42, what: 'all', open: .07, about: 'from the floor, makes things look big' }, high: { az: 12, el: 38, xs: 1.66, ys: 1.1, yc: -.12, what: 'all', open: .07, about: 'from above, makes things look small' }, side: { az: 46, el: 6, xs: 1.66, ys: 1.05, yc: -.2, what: 'all', open: .065, about: 'from the side, shows layers and depth' }, over: { about: "over somebody's shoulder (focus: who we look at, from: whose shoulder)", open: .05 },
};
export const MOVES = { hold: 'stays still', push: 'slowly moves closer', pull: 'slowly moves away', orbit: 'goes round a little', pan_left: 'turns to the left', pan_right: 'turns to the right', crane: 'comes down from high', rise: 'goes up', follow: 'moves along with the focus' };
// old camera names keep working
export const OLD = { push_in: ['full', 'push'], pull_out: ['full', 'pull'], hold: ['full', 'hold'], sway: ['full', 'orbit'], crane_down: ['wide', 'crane'], close_up: ['close', 'push'] };
const v = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
const probe = new THREE.PerspectiveCamera(28, W / H, .1, 200);
const look = (T, az, el, dist) => { const a = az * D2, e = el * D2; probe.position.set(T[0] + sin(a) * cos(e) * dist, T[1] + sin(e) * dist, T[2] + cos(a) * cos(e) * dist); probe.lookAt(T[0], T[1], T[2]); probe.updateMatrixWorld(); };
const span = pts => { let a = 9, b = -9, c = 9, d = -9; for (const p of pts) { v.set(...p).project(probe); a = min(a, v.x); b = max(b, v.x); c = min(c, v.y); d = max(d, v.y); } return [a, b, c, d]; };
/** boxes: [[x0,x1,y0,y1,z0,z1]...] -> target and distance that show them all */
export function fit(boxes, c, fov = 28) {
  const pts = []; for (const [a, b, q, d, e, f] of boxes) for (const x of [a, b]) for (const y of [q, d]) for (const z of [e, f]) pts.push([x, y, z]); const n = pts.length, T = [0, 1, 2].map(i => (min(...pts.map(p => p[i])) + max(...pts.map(p => p[i]))) / 2); probe.fov = fov; probe.updateProjectionMatrix(); let dist = 8;
  for (let k = 0; k < 5; k++) { let lo = 1.2, hi = 40; for (let i = 0; i < 16; i++) { dist = (lo + hi) / 2; look(T, c.az, c.el, dist); const [a, b, q, d] = span(pts); (b - a <= c.xs && d - q <= c.ys && abs(a) < 20) ? hi = dist : lo = dist; } dist = hi; look(T, c.az, c.el, dist); const [a, b, q, d] = span(pts), hh = tan(fov * D2 / 2) * dist, rt = v.clone().set(1, 0, 0).applyQuaternion(probe.quaternion), u = new THREE.Vector3(0, 1, 0).applyQuaternion(probe.quaternion), dx = (a + b) / 2 * hh * W / H, dy = ((q + d) / 2 - c.yc) * hh; for (let i = 0; i < 3; i++) T[i] += rt.getComponent(i) * dx + u.getComponent(i) * dy; }
  return { T, dist };
}
export function roll(plan, k, dx = 0, seed = 0) {          // k: 0..1 through the shot
  let { T, dist, az, el, fov, open, move } = plan, e = ease(clamp(k)), t = [T[0] + dx, T[1], T[2]];
  if (move === 'push') dist *= lerp(1.13, 1, e); if (move === 'pull') dist *= lerp(.9, 1.06, e); if (move === 'orbit') az += lerp(-9, 9, e); if (move === 'pan_left') t[0] += lerp(.9, -.5, e); if (move === 'pan_right') t[0] += lerp(-.9, .5, e); if (move === 'crane') { const c = ease(clamp(k * 1.7)); el += lerp(20, 0, c); dist *= lerp(1.2, 1, c); t[1] += lerp(.7, 0, c); } if (move === 'rise') { el += lerp(0, 16, e); dist *= lerp(1, 1.12, e); }
  const a = az * D2, h = el * D2, p = [t[0] + sin(a) * cos(h) * dist, max(.22, t[1] + sin(h) * dist), t[2] + cos(a) * cos(h) * dist]; aim(p, t, fov, plan.focus ? plan.focus * dist / plan.dist : dist, open * Math.sqrt(dist / 7));
}
