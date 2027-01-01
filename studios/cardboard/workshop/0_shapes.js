// Plain shapes and small maths. No drawing here.
import * as THREE from 'three';
export { THREE };
export const TAU = Math.PI * 2;
export function rng(seed) { let s = seed >>> 0 || 1; return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, k) => a + (b - a) * k;
export const seg = (t, a, b) => clamp((t - a) / (b - a));
export const ease = k => k * k * (3 - 2 * k);
export const outBack = k => 1 + 2.7 * Math.pow(k - 1, 3) + 1.7 * Math.pow(k - 1, 2);
export const outElastic = k => k <= 0 ? 0 : k >= 1 ? 1 : Math.pow(2, -9 * k) * Math.sin((k * 9 - .75) * TAU / 3) + 1;
export const S = {
  ell(rx, ry = rx, x = 0, y = 0) { const s = new THREE.Shape(); s.absellipse(x, y, rx, ry, 0, TAU); return s; },
  ring(r, r2) { const s = S.ell(r); const h = new THREE.Path(); h.absarc(0, 0, r2, 0, TAU, true); s.holes.push(h); return s; },
  rr(w, h, r = .1, x = 0, y = 0) { const s = new THREE.Shape(), a = x - w / 2, b = y - h / 2; r = Math.min(r, w / 2, h / 2); s.moveTo(a + r, b); s.lineTo(a + w - r, b); s.quadraticCurveTo(a + w, b, a + w, b + r); s.lineTo(a + w, b + h - r); s.quadraticCurveTo(a + w, b + h, a + w - r, b + h); s.lineTo(a + r, b + h); s.quadraticCurveTo(a, b + h, a, b + h - r); s.lineTo(a, b + r); s.quadraticCurveTo(a, b, a + r, b); return s; },
  poly(p) { const s = new THREE.Shape(); p.forEach(([x, y], i) => i ? s.lineTo(x, y) : s.moveTo(x, y)); s.closePath(); return s; },
  blob(p) { const c = new THREE.CatmullRomCurve3(p.map(([x, y]) => new THREE.Vector3(x, y, 0)), true, 'catmullrom', .5); return new THREE.Shape(c.getPoints(p.length * 6).slice(0, -1).map(v => new THREE.Vector2(v.x, v.y))); },
  star(r, r2 = r * .5, n = 5) { const p = []; for (let i = 0; i < n * 2; i++) { const a = Math.PI / 2 + i * Math.PI / n, q = i % 2 ? r2 : r; p.push([Math.cos(a) * q, Math.sin(a) * q]); } return S.poly(p); },
  heart(r) { const s = new THREE.Shape(); s.moveTo(0, -r); s.bezierCurveTo(-r * 1.7, r * .1, -r * .9, r * 1.35, 0, r * .5); s.bezierCurveTo(r * .9, r * 1.35, r * 1.7, r * .1, 0, -r); return s; },
  half(r, sy = 1) { const s = new THREE.Shape(); s.moveTo(-r, 0); for (let i = 0; i <= 16; i++) { const a = Math.PI + i / 16 * Math.PI; s.lineTo(Math.cos(a) * r, Math.sin(a) * r * sy); } s.closePath(); return s; },
  arc(r, w, a0, a1) { const p = [], n = 14; for (let i = 0; i <= n; i++) { const a = lerp(a0, a1, i / n); p.push([Math.cos(a) * r, Math.sin(a) * r]); } for (let i = n; i >= 0; i--) { const a = lerp(a0, a1, i / n); p.push([Math.cos(a) * (r - w), Math.sin(a) * (r - w)]); } return S.poly(p); },
  cloud(w) { return S.scal([[-.5, 0, .22], [-.22, .16, .28], [.12, .2, .32], [.45, .02, .24], [0, -.05, .3]], w); },
  scal(cs, w) { // union-ish outline via polar march
    const p = []; for (let i = 0; i < 72; i++) { const a = i / 72 * TAU, dx = Math.cos(a), dy = Math.sin(a); let best = .01; for (const [x, y, r] of cs) { const b = x * dx + y * dy, c = x * x + y * y - r * r, D = b * b - c; if (D > 0) best = Math.max(best, b + Math.sqrt(D)); } p.push([dx * best * w, dy * best * w]); } return S.poly(p); },
  hill(w, h, seed, base = -3) { const r = rng(seed), p = [[-w / 2, base]]; const a = r() * 6, b = r() * 6; for (let i = 0; i <= 40; i++) { const x = -w / 2 + w * i / 40; p.push([x, h * (.6 + .28 * Math.sin(x * .55 + a) + .14 * Math.sin(x * 1.3 + b))]); } p.push([w / 2, base]); return S.poly(p); }
};
export const RB = ['#e8505b', '#f08a3c', '#f4c542', '#5bb96b', '#3f9fd0', '#8a6bd1', '#ee7fae'];
