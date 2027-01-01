// The craft table: paper, card, felt, tape and pins, and how they are cut, stacked and folded.
// 1 unit is about 10 cm of a real puppet set. Texture sizes are in the same units, so nothing is ever stretched.
import { THREE, TAU, S, rng, clamp, lerp } from './0_shapes.js';
const { sin, cos, PI, min, max, abs, floor } = Math;
export const rand = rng(20270101);                       // one fixed dice: every build of a film comes out the same
const cv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const toTex = (c, srgb = true) => { const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
// draws something so that it also wraps round the edges
const wrap = (g, N, x, y, f) => { for (const a of [-N, 0, N]) for (const b of [-N, 0, N]) { if (x + a < -80 || x + a > N + 80 || y + b < -80 || y + b > N + 80) continue; g.save(); g.translate(x + a, y + b); f(g); g.restore(); } };

/* ---------- surfaces ---------- */
const N = 1024;
function clouds(g, r, n, a) { for (let i = 0; i < n; i++) { const R = 60 + r() * 130, dark = r() < .5, k = a * r(); wrap(g, N, r() * N, r() * N, q => { const gr = q.createRadialGradient(0, 0, 0, 0, 0, R); gr.addColorStop(0, `rgba(${dark ? '60,40,20' : '255,255,255'},${k})`); gr.addColorStop(1, 'rgba(128,128,128,0)'); q.fillStyle = gr; q.fillRect(-R, -R, R * 2, R * 2); }); } }
function fibres(g, r, n, len, a, cols = ['90,60,30', '255,255,255']) { for (let i = 0; i < n; i++) { const t = r() * TAU, l = len * (.3 + r()), c = cols[floor(r() * cols.length)], k = a * (.3 + r() * .7), b = (r() - .5) * l * .5, w = .7 + r() * .9; wrap(g, N, r() * N, r() * N, q => { q.rotate(t); q.strokeStyle = `rgba(${c},${k})`; q.lineWidth = w; q.beginPath(); q.moveTo(-l / 2, 0); q.quadraticCurveTo(0, b, l / 2, 0); q.stroke(); }); } }
const grain = (g, r, a) => { const im = g.getImageData(0, 0, N, N), d = im.data; for (let i = 0; i < d.length; i += 4) { const n = (r() - .5) * a; d[i] += n; d[i + 1] += n; d[i + 2] += n; } g.putImageData(im, 0, 0); };
const SURF = {                                           // size: how many units one tile covers
  card: [2.2, .5, (g, r) => { clouds(g, r, 60, .018); fibres(g, r, 1500, 16, .1); grain(g, r, 14); }],
  kraft: [1.5, .9, (g, r) => { for (let x = 0; x < N; x += 32) { const k = g.createLinearGradient(x, 0, x + 32, 0); k.addColorStop(0, 'rgba(70,35,5,.13)'); k.addColorStop(.5, 'rgba(255,240,210,.10)'); k.addColorStop(1, 'rgba(70,35,5,.13)'); g.fillStyle = k; g.fillRect(x, 0, 32, N); } clouds(g, r, 60, .035); fibres(g, r, 2600, 20, .22, ['80,45,15', '80,45,15', '255,235,200']); grain(g, r, 20); }],
  paint: [2, 1.3, (g, r) => { clouds(g, r, 30, .05); for (let i = 0; i < 420; i++) { const l = 120 + r() * 260, a = (r() - .5) * .22, k = .03 + r() * .07, c = r() < .5 ? '40,25,15' : '255,255,255', h = 1 + r() * 5; wrap(g, N, r() * N, r() * N, q => { q.rotate(a); q.fillStyle = `rgba(${c},${k})`; q.fillRect(-l / 2, 0, l, h); }); } grain(g, r, 9); }],
  felt: [1.1, 1.6, (g, r) => { fibres(g, r, 9000, 26, .2, ['30,20,20', '255,255,255']); grain(g, r, 22); }],
  corr: [1, 4, (g, r) => { for (let x = 0; x < N; x++) { const v = 205 + 50 * sin(x / N * TAU * 11); g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(x, 0, 1, N); } fibres(g, r, 800, 14, .12); grain(g, r, 10); }],
};
const surf = {}; function surface(k) { if (surf[k]) return surf[k]; const [size, bump, draw] = SURF[k], [c, g] = cv(N, N); g.fillStyle = '#f4f4f4'; g.fillRect(0, 0, N, N); draw(g, rng(k.length * 97 + 5)); const a = toTex(c), b = toTex(c, false); a.repeat.setScalar(1 / size); b.repeat.setScalar(1 / size); return surf[k] = { c, map: a, bump: b, k: bump }; }
// paper with a pattern printed on it: name -> [units covered, draw(g, colours)]
const PRINT = {
  dots: [1, (g, a, b) => { for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { g.fillStyle = b; g.beginPath(); g.arc((x + .5 + (y % 2) * .5) * 256 % N, (y + .5) * 256, 52, 0, TAU); g.fill(); } }],
  stripes: [1.2, (g, a, b) => { g.fillStyle = b; for (let x = 0; x < 6; x++) g.fillRect(x * N / 6, 0, N / 12, N); }],
  checks: [1, (g, a, b) => { g.fillStyle = b; g.globalAlpha = .55; for (let i = 0; i < 4; i++) { g.fillRect(i * 256, 0, 128, N); g.fillRect(0, i * 256, N, 128); } g.globalAlpha = 1; }],
  tiles: [1.6, (g, a, b) => { g.fillStyle = b; for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) if ((i + j) % 2) g.fillRect(i * 512, j * 512, 512, 512); g.strokeStyle = 'rgba(70,45,25,.28)'; g.lineWidth = 7; for (let i = 0; i <= 2; i++) { g.beginPath(); g.moveTo(i * 512, 0); g.lineTo(i * 512, N); g.moveTo(0, i * 512); g.lineTo(N, i * 512); g.stroke(); } }],
  stars: [1.5, (g, a, b) => { g.fillStyle = b; [[200, 220, 1], [700, 140, .7], [470, 560, .9], [880, 640, 1], [180, 830, .75], [640, 900, .8]].forEach(([x, y, k]) => { g.beginPath(); for (let i = 0; i < 10; i++) { const q = (i % 2 ? 30 : 66) * k, t = i * PI / 5 - PI / 2; g.lineTo(x + cos(t) * q, y + sin(t) * q); } g.fill(); }); }],
  flowers: [1.5, (g, a, b) => { [[200, 220], [690, 150], [450, 560], [880, 640], [170, 840], [660, 930]].forEach(([x, y]) => { g.fillStyle = b; for (let i = 0; i < 5; i++) { g.beginPath(); g.arc(x + cos(i * TAU / 5) * 34, y + sin(i * TAU / 5) * 34, 24, 0, TAU); g.fill(); } g.fillStyle = a; g.beginPath(); g.arc(x, y, 18, 0, TAU); g.fill(); }); }],
  planks: [3, (g, a, b) => { const r = rng(6); for (let i = 0; i < 6; i++) { g.fillStyle = i % 2 ? a : b; g.fillRect(0, i * N / 6, N, N / 6); g.fillStyle = 'rgba(60,30,10,.4)'; g.fillRect(0, i * N / 6, N, 5); g.fillRect(((i * 397) % N), i * N / 6, 5, N / 6); g.strokeStyle = 'rgba(70,35,10,.16)'; g.lineWidth = 3; for (let k = 0; k < 4; k++) { const y = (i + .2 + k * .2) * N / 6; g.beginPath(); g.moveTo(0, y); for (let x = 0; x <= N; x += 64) g.lineTo(x, y + sin(x / N * TAU * 2 + i + k) * 7); g.stroke(); } } }],
  bricks: [2, (g, a, b) => { g.fillStyle = b; g.fillRect(0, 0, N, N); const r = rng(9); for (let y = 0; y < 8; y++) for (let x = -1; x < 5; x++) { g.fillStyle = a; g.globalAlpha = .82 + r() * .18; g.fillRect((x + (y % 2) * .5) * 256 + 9, y * 128 + 9, 238, 110); } g.globalAlpha = 1; }],
};
const ms = new Map(), std = o => new THREE.MeshStandardMaterial({ roughness: .93, metalness: 0, ...o });
/** A material from a short name: '#e8505b' coloured card, 'kraft', 'kraft:#a87a4a', 'paint:#..', 'felt:#..', 'corr:#..', 'dots:#paper:#ink', 'glow:#..:1.5', 'pin', 'plain:#..' */
export function M(s, double) {
  if (s.isMaterial) return s; const key = s + (double ? '|2' : ''); if (ms.has(key)) return ms.get(key);
  const [k, a, b] = s[0] === '#' ? ['card', s] : s.split(':'); let m;
  if (k === 'pin') m = std({ color: '#d9a441', roughness: .38, metalness: .55 });
  else if (k === 'plain') m = std({ color: a });
  else if (k === 'glow') m = std({ color: a, emissive: a, emissiveIntensity: +(b ?? 1), map: surface('card').map });
  else if (PRINT[k]) { const [size, draw] = PRINT[k], [c, g] = cv(N, N); g.fillStyle = a; g.fillRect(0, 0, N, N); draw(g, a, b ?? '#ffffff'); g.globalCompositeOperation = 'multiply'; g.drawImage(surface('card').c, 0, 0); g.globalCompositeOperation = 'source-over'; const t = toTex(c); t.repeat.setScalar(1 / size); m = std({ map: t, bumpMap: surface('card').bump, bumpScale: .5 }); }
  else { const f = surface(k); m = std({ color: a ?? '#c89c68', map: f.map, bumpMap: f.bump, bumpScale: f.k, roughness: k === 'felt' ? 1 : .93 }); }
  if (double) m.side = THREE.DoubleSide; ms.set(key, m); return m;
}
// the cut edge of corrugated board: two liners with a wave between them. Thin paper has a pale edge.
const flute = (() => { const [c, g] = cv(512, 64); g.fillStyle = '#b98a55'; g.fillRect(0, 0, 512, 64); const w = (o, lw, col) => { g.strokeStyle = col; g.lineWidth = lw; g.beginPath(); for (let x = -4; x <= 516; x += 2) g.lineTo(x, 32 + o + sin(x / 512 * TAU * 6) * 16); g.stroke(); }; w(3, 12, '#6b4522'); w(0, 6, '#e6c08a'); g.fillStyle = '#dcb47e'; g.fillRect(0, 0, 512, 9); g.fillRect(0, 55, 512, 9); const t = toTex(c); t.repeat.set(1.25, 1); return std({ map: t }); })();
const ply = std({ color: '#e7d3b1' });
export const KRAFT = 'kraft', shade = (c, l = 0, s = 0, h = 0) => '#' + new THREE.Color(c).offsetHSL(h, s, l).getHexString();
const tint = (spec, l) => spec[0] === '#' ? shade(spec, l) : /^(felt|paint|kraft|corr):/.test(spec) ? spec.split(':')[0] + ':' + shade(spec.split(':')[1], l) : spec;

/* ---------- cutting ---------- */
export const at = (o, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => { o.position.set(x, y, z); o.rotation.set(rx, ry, rz); return o; };
export const grp = (...c) => { const g = new THREE.Group(); c.flat().forEach(x => x && g.add(x)); return g; };
export const joint = (...c) => { const g = grp(...c); g.userData.joint = true; return g; };
const sh = m => { m.castShadow = m.receiveShadow = true; return m; };
// scissors are never perfect: the outline drifts by a hair
function byHand(shape, k, n) { const q = rand() * 9, p = shape.extractPoints(n), mv = v => new THREE.Vector2(v.x + k * sin(v.y * 7 + q), v.y + k * sin(v.x * 6 + q * 2)), s = new THREE.Shape(p.shape.map(mv)); s.holes = p.holes.map(h => new THREE.Path(h.map(mv))); return s; }
/** One cut piece, lying in the x-y plane, d thick. From .05 up it is corrugated board and shows its waves at the edge. */
export function cut(shape, d, spec, o = {}) {
  const b = o.flat || d < .012 ? 0 : min(.013, d * .26), depth = max(.001, d - 2 * b), g = new THREE.ExtrudeGeometry(byHand(shape, o.wob ?? .006, o.seg ?? 14), { depth, bevelEnabled: b > 0, bevelThickness: b, bevelSize: b, bevelOffset: -b, bevelSegments: 1, curveSegments: 1 }); g.translate(0, 0, -depth / 2);
  const uv = g.attributes.uv, p = g.attributes.position, ox = rand() * 5, oy = rand() * 5;
  for (const q of g.groups) for (let i = q.start; i < q.start + q.count; i++) q.materialIndex ? uv.setXY(i, uv.getX(i) + ox, p.getZ(i) / d + .5) : uv.setXY(i, uv.getX(i) + ox, uv.getY(i) + oy);
  return sh(new THREE.Mesh(g, [M(spec), o.edge ? M(o.edge) : d >= .05 ? flute : ply]));
}
export const dark = (shape, d, c, o = {}) => cut(shape, d, c, { edge: c, flat: true, wob: .002, ...o });       // small face parts: clean and even
export const slab = (w, h, d, spec, r = .03, o) => cut(S.rr(w, h, r), d, spec, o);
/** Layers of board glued together: the heart of the look. fn(k) gives the outline of a layer, k 0..1. */
export function stack(fn, n, depth, spec, o = {}) { const g = grp(), t = depth / n; for (let i = 0; i < n; i++) { const u = (i + .5) / n * 2 - 1, k = Math.sqrt(1 - Math.pow(abs(u) * (o.round ?? .74), 2.2)); g.add(at(cut(fn(k), t * .9, tint(spec, (rand() - .5) * .014), o), (rand() - .5) * .008, (rand() - .5) * .008, u * depth / 2, 0, 0, (rand() - .5) * .012)); } return g; }
/** A box glued from six panels, so its corners show cut edges. Stands on y = 0. */
export function carton(w, h, d, spec, o = {}) { const t = o.t ?? .07, top = o.top ?? spec, g = grp(at(slab(w, h, t, spec), 0, h / 2, d / 2 - t / 2), at(slab(w, h, t, spec), 0, h / 2, -d / 2 + t / 2), at(slab(d - t * 2, h, t, spec), w / 2 - t / 2, h / 2, 0, 0, PI / 2), at(slab(d - t * 2, h, t, spec), -w / 2 + t / 2, h / 2, 0, 0, PI / 2), at(slab(w - .04, d - .04, t, spec), 0, t / 2 + .005, 0, -PI / 2)); if (!o.open) g.add(at(slab(w + (o.lip ?? .05), d + (o.lip ?? .05), t, top), 0, h + t / 2 - .01, 0, -PI / 2)); return g; }
function worldUV(g, f) { const p = g.attributes.position, uv = g.attributes.uv, a = rand() * 5; for (let i = 0; i < p.count; i++) { const [u, v] = f(uv.getX(i), uv.getY(i), p, i); uv.setXY(i, u + a, v + a); } return g; }
/** A rolled paper tube. */
export function roll(r1, r2, h, spec, o = {}) { const g = new THREE.CylinderGeometry(r1, r2, h, o.n ?? 28, 1, !!o.hollow); let side = true, c = (r1 + r2) * PI; worldUV(g, (u, v, p, i) => { const n = g.attributes.normal.getY(i); return abs(n) > .9 ? [p.getX(i), p.getZ(i)] : [u * c, v * h]; }); return sh(new THREE.Mesh(g, [M(spec, o.hollow), M(o.top ?? spec), M(o.top ?? spec)])); }
export const ball = (r, spec, sy = 1) => { const g = new THREE.SphereGeometry(r, 26, 18); worldUV(g, (u, v) => [u * r * TAU, v * r * PI]); const m = sh(new THREE.Mesh(g, M(spec))); m.scale.y = sy; return m; };
/** Folded paper: a fan of n creases, w wide, h tall. */
export function pleat(w, h, n, amp, spec, w2 = w) { const P = [], U = [], q = (a, b, c, d) => { for (const [v, u] of [[a, [0, 0]], [b, [1, 0]], [c, [1, 1]], [a, [0, 0]], [c, [1, 1]], [d, [0, 1]]]) { P.push(...v); U.push(v[0], v[1]); } }; for (let i = 0; i < n * 2; i++) { const x = k => (k / (n * 2) - .5), z = k => (k % 2 ? amp : 0); q([x(i) * w2, 0, z(i)], [x(i + 1) * w2, 0, z(i + 1)], [x(i + 1) * w, h, z(i + 1)], [x(i) * w, h, z(i)]); } return raw(P, U, spec); }
export function pleatRing(r1, r2, h, n, spec, deep = .09) { const P = [], U = [], pt = (i, r, y) => { const a = i / (n * 2) * TAU, k = r * (i % 2 ? 1 : 1 - deep); return [sin(a) * k, y, cos(a) * k]; }; for (let i = 0; i < n * 2; i++) { const a = pt(i, r2, 0), b = pt(i + 1, r2, 0), c = pt(i + 1, r1, h), d = pt(i, r1, h), s = r2 * TAU / (n * 2); for (const [v, u] of [[a, [i * s, 0]], [b, [(i + 1) * s, 0]], [c, [(i + 1) * s, h]], [a, [i * s, 0]], [c, [(i + 1) * s, h]], [d, [i * s, h]]]) { P.push(...v); U.push(...u); } } return raw(P, U, spec); }
function raw(P, U, spec) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.computeVertexNormals(); return sh(new THREE.Mesh(g, M(spec, true))); }
/** A flat sheet with its true size on it. */
export function sheet(w, h, spec) { const g = new THREE.PlaneGeometry(w, h); worldUV(g, (u, v) => [u * w, v * h]); const m = new THREE.Mesh(g, M(spec)); m.receiveShadow = true; return m; }
/** A torn strip of paper tape. */
export const tape = (l, c = '#eadcb4', w = .17) => { const p = [], n = 5; for (let i = 0; i <= n; i++) p.push([-l / 2 + (i % 2) * .025, -w / 2 + w * i / n]); for (let i = n; i >= 0; i--) p.push([l / 2 - (i % 2) * .025, -w / 2 + w * i / n]); return cut(S.poly(p), .008, c); };
export const pin = (r = .035) => { const m = ball(r, 'pin', 1); m.scale.z = .5; return m; };
export const line = (x, y, z, l = 9) => at(roll(.008, .008, l, 'plain:#f3ead8', { n: 5 }), x, y + l / 2, z);

/* ---------- gluing: everything that never moves on its own becomes one mesh per material, so a frame draws fast ---------- */
export function bake(root) {
  const bins = new Map(), v = new THREE.Vector3(), nm = new THREE.Matrix3(), inner = []; root.updateMatrixWorld(true); const inv = root.matrixWorld.clone().invert();
  const take = o => { if (o !== root && o.userData.joint) { inner.push(o); return; } if (o.isMesh) { const g = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry, m = inv.clone().multiply(o.matrixWorld), flip = m.determinant() < 0; nm.getNormalMatrix(m); const A = g.attributes, list = Array.isArray(o.material) ? g.groups : [{ start: 0, count: A.position.count, materialIndex: 0 }];
      for (const q of list) { const mt = Array.isArray(o.material) ? o.material[q.materialIndex] : o.material; if (!bins.has(mt)) bins.set(mt, { p: [], n: [], u: [] }); const B = bins.get(mt); for (let i = q.start; i < q.start + q.count; i++) { const k = flip ? i - (i - q.start) % 3 + [0, 2, 1][(i - q.start) % 3] : i; v.fromBufferAttribute(A.position, k).applyMatrix4(m); B.p.push(v.x, v.y, v.z); v.fromBufferAttribute(A.normal, k).applyMatrix3(nm).normalize(); B.n.push(v.x, v.y, v.z); B.u.push(A.uv.getX(k), A.uv.getY(k)); } } }
    o.children.forEach(take); };
  root.children.forEach(take); const keep = inner.map(o => { const m = inv.clone().multiply(o.matrixWorld); return [o, m]; }); root.clear();
  for (const [mt, B] of bins) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(B.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(B.n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(B.u, 2)); root.add(sh(new THREE.Mesh(g, mt))); }
  for (const [o, m] of keep) { root.add(o); m.decompose(o.position, o.quaternion, o.scale); bake(o); } return root;
}
