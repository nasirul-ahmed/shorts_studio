export * from './world.js';
import { THREE, cut, S, at, grp, mat } from './lib.js';
// a simple friendly face for props
export function makeEyes(s) { const g = new THREE.Group(), k = { edge: mat('#2a1a1c') }; for (const q of [-1, 1]) g.add(at(cut(S.ell(.075 * s, .1 * s), .03, '#2a1a1c', k), q * .2 * s, 0, 0), at(cut(S.ell(.028 * s), .02, '#ffffff'), q * .2 * s - .02 * s, .035 * s, .03), at(cut(S.ell(.06 * s, .042 * s), .02, '#ff9aa8'), q * .34 * s, -.12 * s, 0)); g.add(at(cut(S.arc(.11 * s, .035 * s, 1.1 * Math.PI, 1.9 * Math.PI), .03, '#2a1a1c', k), 0, -.06 * s, 0)); return g; }
