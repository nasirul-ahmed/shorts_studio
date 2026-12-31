// Sets, characters, props, lighting and lens. Carried over from the first film.
import { THREE, TAU, rng, clamp, lerp, seg, ease, outBack, outElastic, mat, ridge, cut, S, at, grp, stack, cyl, boxM, RB, swirl, candy, CT, face, makeBoy, makeDragon, makeAnimal } from './lib.js';
const W = 1080, H = 1920;
const { sin, cos, abs, PI, min, max, floor } = Math;
const R = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true }); R.setSize(W, H, false);
R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(36, W / H, .3, 60);
const hemi = new THREE.HemisphereLight('#ffffff', '#e8c4b0', 1.95), key = new THREE.DirectionalLight('#fff0d2', 2.5), fill = new THREE.DirectionalLight('#bcd8ff', .45);
key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -.0006; key.shadow.normalBias = .03; key.shadow.radius = 4; Object.assign(key.shadow.camera, { left: -6, right: 6, top: 8, bottom: -5, near: 1, far: 34 });
fill.position.set(5, 3, 6); scene.add(hemi, key, key.target, fill);
const glow = new THREE.PointLight('#ffc84a', 0, 7, 1.6); scene.add(glow);

/* ================= set pieces ================= */
const backdrop = (c) => { const g = grp(); const m = new THREE.Mesh(new THREE.PlaneGeometry(40, 30), mat(c)); m.receiveShadow = true; at(m, 0, 6, -13); g.add(m); return g; };
const ground = c => { const m = new THREE.Mesh(new THREE.PlaneGeometry(40, 30), mat(c)); m.rotation.x = -PI / 2; m.receiveShadow = true; m.position.z = 0; return m; };
const string = (x, y, z, l = 12) => at(boxM(.02, l, .02, '#fff8e6'), x, y + l / 2, z);
function hung(o, x, y, z) { const g = grp(o, string(0, .1, -.05)); return at(g, x, y, z); }
function sun(r) { const g = grp(); for (let i = 0; i < 12; i++) { const a = i / 12 * TAU; g.add(at(cut(S.poly([[-.16, 0], [0, .55], [.16, 0]]), .08, i % 2 ? '#ff9a2e' : '#ffc02e'), cos(a) * r * 1.02, sin(a) * r * 1.02, -.08, 0, 0, a - PI / 2)); } const f = grp(cut(S.ell(r), .14, '#ffd93b'), at(cut(S.ell(r * .8), .08, '#ffe566'), 0, 0, .1)); for (const s of [-1, 1]) f.add(at(cut(S.arc(.14, .05, .1 * PI, .9 * PI), .03, '#7a3d10'), s * .27, .06, .16), at(cut(S.ell(.1, .07), .03, '#ff9d7a'), s * .45, -.12, .16)); f.add(at(cut(S.arc(.2, .055, 1.12 * PI, 1.88 * PI), .03, '#7a3d10'), 0, -.03, .16)); const o = grp(g, f); o.userData.rays = g; return o; }
function flower(c, h) { const g = grp(at(cut(S.rr(.06, h, .02), .06, '#2f9e4f'), 0, h / 2, 0), at(cut(S.ell(.16, .07), .04, '#4ccf6b'), .13, h * .4, 0, 0, 0, .5)); const f = grp(); for (let i = 0; i < 6; i++) f.add(at(cut(S.ell(.13, .1), .06, c), cos(i * PI / 3) * .17, sin(i * PI / 3) * .17, 0, 0, 0, i * PI / 3)); f.add(at(cut(S.ell(.11), .08, '#ffd93b'), 0, 0, .04)); f.position.y = h; g.add(f); g.userData.f = f; return g; }
function bush(c, w) { return grp(at(cut(S.cloud(w), .18, c), 0, w * .22, 0), at(cut(S.cloud(w * .68), .12, new THREE.Color(c).offsetHSL(0, 0, .07).getStyle()), w * .1, w * .16, .15)); }
function lollyTree(c, h, r) { const g = grp(at(cyl(.07, .09, h, '#fff3dc', '#fff3dc', .5, 14), 0, h / 2, 0)); const top = swirl(r, .2, c); top.position.y = h + r * .8; g.add(top, at(cut(S.poly([[-.3, .2], [0, 0], [-.3, -.2]]), .07, RB[0]), -.05, h - .05, .1), at(cut(S.poly([[.3, .2], [0, 0], [.3, -.2]]), .07, RB[0]), .05, h - .05, .1), at(cut(S.ell(.07), .09, '#ffd93b'), 0, h - .05, .13)); g.userData.top = top; return g; }
function house(wall, roof, trim) {
  const g = grp(at(cut(S.poly([[-.8, 0], [.8, 0], [.8, 1.1], [0, 1.9], [-.8, 1.1]]), 1.1, wall), 0, 0, 0));
  for (const s of [-1, 1]) { const p = grp(boxM(1.42, .13, 1.45, roof)); for (let i = 0; i < 4; i++) p.add(at(cut(S.ell(.13), .1, RB[(i + 2) % 7]), -.5 + i * .33, .1, .4, -PI / 2, 0, 0), at(cut(S.ell(.17, .2), .06, trim), -.52 + i * .35, -.08, .73)); at(p, s * .47, 1.52, 0, 0, 0, -s * .785); g.add(p); }
  g.add(at(cut(S.rr(.46, .74, .2), .08, '#7b4326'), 0, .36, .58), at(cut(S.ell(.045), .05, '#ffd93b'), .13, .35, .64), at(cut(S.heart(.15), .06, '#ff6fb5'), 0, 1.3, .58));
  for (const s of [-1, 1]) g.add(at(cut(S.rr(.3, .3, .05), .06, '#fff6e6'), s * .52, .72, .58), at(cut(S.rr(.22, .22, .03), .05, '#ffe56b', { glow: .35 }), s * .52, .72, .6), at(cut(S.rr(.03, .24, .01), .03, '#fff6e6'), s * .52, .72, .64));
  for (let i = 0; i < 5; i++) g.add(at(candy('gum', RB[i]), -.64 + i * .32, .08, .64)); return g;
}
// chocolate waterfall: corrugated sheet scrolling + falling drips + bobbing foam
function flowTex() { const c = document.createElement('canvas'); c.width = 256; c.height = 512; const g = c.getContext('2d'), r = rng(8); const pal = ['#7a3f1f', '#8b4d29', '#6c361a', '#a0623a']; for (let k = 9; k >= -1; k--) { const y = k * 64, q = ((k % 8) + 8) % 8, sh = [0, 22, 9, 30, 14, 26, 4, 18][q]; const path = o => { g.beginPath(); g.moveTo(-60, y - 40); for (let i = -1; i < 6; i++) { const x = i * 51.2 + sh, d = 40 + ((i * 7 + 70 + q * 3) % 5) * 9; g.lineTo(x, y + o); g.bezierCurveTo(x + 4, y + d + o, x + 47, y + d + o, x + 51.2, y + o); } g.lineTo(330, y - 40); g.fill(); }; g.fillStyle = 'rgba(30,8,0,.2)'; path(20); g.fillStyle = pal[q % 4]; path(10); g.strokeStyle = 'rgba(255,225,190,.35)'; g.lineWidth = 4; for (let i = -1; i < 6; i++) { const x = i * 51.2 + sh; g.beginPath(); g.moveTo(x + 14, y + 8); g.lineTo(x + 16, y + 28); g.stroke(); } } const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; return t; }
const flowT = flowTex(), flowM = new THREE.MeshStandardMaterial({ map: flowT, roughness: .45 });
const riverT = flowTex(); riverT.repeat.set(1, 3); const riverM = new THREE.MeshStandardMaterial({ map: riverT, roughness: .4 });
function fall(w, h) {
  const g = new THREE.Group(), pg = new THREE.PlaneGeometry(w, h, 10, 24), p = pg.attributes.position; for (let i = 0; i < p.count; i++) { const v = .5 - p.getY(i) / h; p.setZ(i, .55 * Math.sqrt(clamp(v * 5)) + .05 * sin(p.getX(i) * 9)); } pg.computeVertexNormals();
  const m = new THREE.Mesh(pg, flowM); m.castShadow = m.receiveShadow = true; m.position.y = h / 2; g.add(m);
  for (const s of [-1, 1]) g.add(at(stack(k => S.blob([[-.34 * k, 0], [-.28 * k, h * .4], [-.36 * k, h * .75], [0, h + .25 * k], [.36 * k, h * .8], [.26 * k, h * .4], [.36 * k, 0]]), 3, .9, '#ff9ec7'), s * (w / 2 + .2), 0, .1));
  const drips = []; for (let i = 0; i < 7; i++) { const d = cut(S.blob([[-.07, 0], [0, .24], [.07, 0], [0, -.09]]), .07, i % 2 ? '#a9683c' : '#8a4b28'); g.add(d); drips.push(d); }
  const foam = []; for (let i = 0; i < 6; i++) { const d = cut(S.cloud(.62), .1, i % 2 ? '#ffe9cc' : '#c58a56'); g.add(d); foam.push(d); }
  g.userData.tick = t => { drips.forEach((d, i) => { const k = (t * 1.1 + i * .37) % 1; d.position.set((((i * 2.7) % 1) - .5) * w * .8, h * (1 - k), .68); }); foam.forEach((d, i) => { d.position.set((i / 5 - .5) * w * 1.15, .1 + .09 * abs(sin(t * 7 + i * 1.7)), .85 + (i % 2) * .16); }); }; g.userData.tick(0); return g;
}
function gear(r, c) { const p = [], n = 10; for (let i = 0; i < n; i++) for (const [o, q] of [[0, .8], [.12, 1], [.38, 1], [.5, .8]]) { const a = (i + o) / n * TAU; p.push([cos(a) * r * q, sin(a) * r * q]); } return grp(cut(S.poly(p), .16, c), at(cut(S.ell(r * .5), .1, '#fff6e6'), 0, 0, .1), at(cut(S.ell(r * .18), .1, c), 0, 0, .16)); }

/* ---------- garden ---------- */
const garden = grp(backdrop('#7fd4f7'), ground('#6fcf57')); const flowers = [], clouds = [];
{
  const s = hung(sun(.8), 1.55, 6.1, -9); garden.add(s); garden.userData.sun = s.children[0];
  [[-2.3, 6.7, -8, 1.9], [2.7, 4.7, -7.5, 1.5], [-.3, 8, -9, 2]].forEach(([x, y, z, w]) => { const c = hung(grp(cut(S.cloud(w), .16, '#ffffff'), at(cut(S.cloud(w * .6), .1, '#eaf7ff'), .1, -.05, .13)), x, y, z); clouds.push(c); garden.add(c); });
  garden.add(at(cut(S.hill(22, 3.6, 3), .3, '#a5e07a'), 0, 0, -8), at(cut(S.hill(22, 2.5, 9), .3, '#86d466'), 0, 0, -6.4), at(cut(S.hill(22, 1.4, 14), .3, '#5fc04c'), 0, 0, -4.8));
  for (let i = -6; i <= 6; i++) garden.add(at(cut(S.poly([[-.17, 0], [.17, 0], [.17, 1.1], [0, 1.35], [-.17, 1.1]]), .09, '#fffdf4'), i * .5, 0, -3)); garden.add(at(boxM(7, .13, .07, '#fff2d6'), 0, .4, -3.08), at(boxM(7, .13, .07, '#fff2d6'), 0, .9, -3.08));
  const tr = grp(at(cyl(.2, .28, 2, '#a9713e'), 0, 1, 0), at(stack(k => S.scal([[-.5, 0, .32], [-.2, .3, .4], [.25, .28, .38], [.5, -.05, .3], [0, -.15, .4]], 1.6 * k), 4, .9, '#3fb45a'), 0, 2.6, 0)); for (let i = 0; i < 6; i++) tr.add(at(cut(S.heart(.14), .08, '#ff4f5e'), -.8 + (i % 3) * .75, 2.2 + floor(i / 3) * .75, .5)); garden.add(at(tr, -2.35, 0, -3.8));
  garden.add(at(bush('#3fae55', 1.5), 2.1, 0, -2.2), at(bush('#57c266', 1.2), -1.9, 0, -2));
  const r = rng(4); for (let i = 0; i < 15; i++) { const f = flower(RB[i % 7], .4 + r() * .45); const x = (i % 2 ? 1 : -1) * (1.25 + r() * 1.7); at(f, x, 0, -1.9 + r() * 3.2); flowers.push(f); garden.add(f); }
}
/* ---------- golden box ---------- */
const box = new THREE.Group(), lid = new THREE.Group(), boxRays = new THREE.Group();
{
  const G = '#ffbf1f', G2 = '#ffdf6b', o = { rough: .45, metal: .15 }, w = 1.6, h = .95, d = 1.15;
  const wall = (a, b) => cut(S.rr(a, b, .03), .09, G, o);
  box.add(at(wall(w, h), 0, h / 2, d / 2), at(wall(w, h), 0, h / 2, -d / 2), at(wall(d, h), w / 2 - .04, h / 2, 0, 0, PI / 2, 0), at(wall(d, h), -w / 2 + .04, h / 2, 0, 0, PI / 2, 0), at(boxM(w - .1, .08, d - .1, '#7b4326'), 0, .06, 0));
  box.add(at(cut(S.rr(w + .1, .15, .04), .06, G2, o), 0, .1, d / 2 + .07), at(cut(S.rr(w + .1, .13, .04), .06, G2, o), 0, h - .07, d / 2 + .07));
  for (const s of [-1, 1]) box.add(at(cut(S.star(.17, .08), .06, '#ff4f5e'), s * .52, .48, d / 2 + .08), at(cut(S.rr(.12, h, .03), .1, G2, o), s * (w / 2), h / 2, d / 2 + .05));
  // chocolate drips from the rim
  [[-.6, .3], [-.38, .18], [-.12, .1], [.14, .14], [.36, .26], [.62, .2]].forEach(([x, l]) => box.add(at(cut(S.rr(.2, l + .14, .09), .05, '#7b4326'), x, h - .02 - l / 2, d / 2 + .115)));
  lid.position.set(0, h + .02, -d / 2); lid.add(at(boxM(w + .16, .13, d + .16, G2, o), 0, .06, d / 2), at(stack(k => S.half(.82 * k, -.42), 4, d + .1, G, { round: .25, cut: o }), 0, .1, d / 2), at(cut(S.heart(.24), .1, '#ff4f5e'), 0, .06, d + .14), at(cut(S.heart(.1), .06, '#ffd3dc'), -.04, .1, d + .21)); box.add(lid);
  for (let i = 0; i < 18; i++) { const a = i / 18 * TAU; boxRays.add(at(cut(S.poly([[-.05, .8], [.05, .8], [.4, 3.7], [-.4, 3.7]]), .03, i % 2 ? '#fff3a8' : '#ffd84a', { glow: .4 }), 0, 0, 0, 0, 0, a)); }
}
/* ---------- candy factory ---------- */
const gears = [], falls = [], puffs = [], tops = [];
function addTree(set, c, h, r, x, z) { const t = lollyTree(c, h, r); at(t, x, 0, z); set.add(t); tops.push(t.userData.top); }
function addFall(set, w, h, x, z, ry = 0) { const f = fall(w, h); at(f, x, 0, z, 0, ry, 0); set.add(f); falls.push(f); }
const factory = grp(backdrop('#c9a6ff'), ground('#9ff0c8'));
{
  const F = factory, b = grp(at(cut(S.rr(5.6, 4.2, .12), .5, '#ff7fb0'), 0, 2.1, 0), at(cut(S.poly([[-2.8, 0], [-2.8, 1.1], [-1.4, 0], [-1.4, 1.1], [0, 0], [0, 1.1], [1.4, 0], [1.4, 1.1], [2.8, 0]]), .5, '#ff5d97'), 0, 4.15, 0));
  for (let i = 0; i < 6; i++) b.add(at(cut(S.rr(.62, .85, .28), .08, '#fff6e6'), -2.2 + (i % 3) * 2.2, 1.55 + floor(i / 3) * 1.35, .28), at(cut(S.rr(.46, .68, .22), .08, '#ffe56b', { glow: .4 }), -2.2 + (i % 3) * 2.2, 1.55 + floor(i / 3) * 1.35, .32));
  for (const [x, h, c] of [[-1.9, 2.4, 0], [0.1, 3.1, 4], [1.9, 2.1, 5]]) { const ch = grp(); for (let i = 0; i < 6; i++) ch.add(at(cyl(.3, .3, h / 6, i % 2 ? '#fff6e6' : RB[c], null, .5, 18), 0, h / 6 * (i + .5), 0)); ch.add(at(cyl(.4, .36, .22, RB[2], null, .5, 18), 0, h, 0)); at(ch, x, 4.4, -.1); b.add(ch); for (let k = 0; k < 4; k++) { const p = cut(S.cloud(.9), .12, ['#ffd1e8', '#fff', '#d2f3ff', '#fff3b8'][k]); p.userData = { x, y: 4.6 + h, k: k / 4 + x * .1 }; puffs.push(p); b.add(p); } }
  const sign = grp(cut(S.rr(2.7, .8, .25), .14, '#ffd93b'), at(cut(S.rr(2.5, .62, .2), .08, '#7b4326'), 0, 0, .1)); [...Array(5)].forEach((_, i) => sign.add(at(candy(CT[i], RB[(i * 2) % 7]), -.92 + i * .46, i === 5 ? 0 : 0, .22))); b.add(at(sign, 0, 4.35, .36));
  [[-.95, 2.3, .55, 2, 1], [-.35, 2.95, .4, 4, -1.3], [1.05, 2.4, .6, 1, -1]].forEach(([x, y, r, c, v]) => { const g = gear(r, RB[c]); at(g, x, y, .42); g.userData.v = v; gears.push(g); b.add(g); });
  F.add(at(b, 0, 0, -6.6));
  addFall(F, 1.5, 4.6, -1.95, -4.6, .2); addFall(F, 1.5, 3.8, 2.05, -4.2, -.2);
  const rv = new THREE.Mesh(new THREE.PlaneGeometry(30, 1.7), riverM); at(rv, 0, .03, -2.5, -PI / 2); rv.receiveShadow = true; F.add(rv);
  for (const z of [-3.4, -1.6]) F.add(at(cut(S.hill(24, .16, z * 9, 0), .12, '#ffc7e0'), 0, 0, z));
  const br = grp(); for (let i = 0; i < 9; i++) br.add(at(boxM(1.3, .1, .26, i % 2 ? '#e2a868' : '#c98548'), 0, .28 + .3 * sin((i + .5) / 9 * PI), -1.2 + i * .3)); at(br, 0, 0, -2.5); F.add(br);
  F.add(at(house('#ffe3a6', '#ff6f91', '#fff6e6'), -1.95, 0, -.8, 0, .35), at(house('#bff0ff', '#8f63e8', '#fff6e6'), 2.1, 0, -1, 0, -.35), at(house('#ffd0e5', '#4ccf6b', '#fff6e6'), 5.4, 0, -1), at(house('#fff1b0', '#2fb4f0', '#fff6e6'), -5.3, 0, -1));
  addTree(F, [RB[0], '#fff6e6'], 1.7, .5, -1, -3.7); addTree(F, [RB[4], RB[2]], 2.1, .55, 1.15, -3.9); addTree(F, [RB[3], '#fff6e6'], 1.5, .5, 3.7, -.6); addTree(F, [RB[6], RB[2]], 1.6, .5, -3.6, -.6); addTree(F, [RB[1], '#fff6e6'], 1.2, .42, -1.3, .9); addTree(F, [RB[5], '#ffd1e8'], 1.1, .4, 1.45, .7);
  [[-2.2, 8.3, -9], [2.3, 7.4, -9]].forEach(([x, y, z], i) => F.add(hung(cut(S.cloud(1.9), .16, i ? '#ffd1e8' : '#fff'), x, y, z)));
  const r = rng(12); for (let i = 0; i < 26; i++) F.add(at(candy(CT[i % 6], RB[i % 7]), (r() - .5) * 9, .16, 0 + r() * 1.9, -.5, r() * .8 - .4, r()));
}
// conveyor
const belt = new THREE.Group(), slats = [], wheels = [];
{ belt.add(at(boxM(16, .16, 1.25, '#8f63e8'), 0, .62, 0), at(boxM(16, .1, .08, '#ffd93b'), 0, .72, .66)); for (let i = 0; i < 40; i++) { const s = boxM(.32, .05, 1.2, i % 2 ? '#ff6fb5' : '#ff9ccb'); slats.push(s); belt.add(s); } for (let i = 0; i < 14; i++) { const w = grp(cut(S.ell(.24), .1, RB[i % 7]), at(cut(S.star(.15, .07), .06, '#fff6e6'), 0, 0, .07)); at(w, -7.5 + i * 1.15, .32, .62); wheels.push(w); belt.add(w); } }
/* ---------- candy meadow ---------- */
const meadow = grp(backdrop('#8fe3f2'), ground('#ffb3d4'));
{
  const M = meadow; M.add(at(cut(S.hill(22, 3.8, 21), .3, '#ffd77a'), 0, 0, -8), at(cut(S.hill(22, 2.4, 32), .3, '#ff9f6b'), 0, 0, -6.2), at(cut(S.hill(22, 1.1, 5), .3, '#ff86b3'), 0, 0, -4.6));
  addFall(M, 1.5, 3.6, -1.95, -4.4, .2); M.add(at(house('#c9f7d0', '#ff9a2e', '#fff6e6'), 2, 0, -3.2, 0, -.4));
  addTree(M, [RB[5], '#fff6e6'], 2.2, .62, -.75, -4.4); addTree(M, [RB[0], '#fff6e6'], 1.5, .5, -2.3, -1.6); addTree(M, [RB[3], RB[2]], 1.9, .55, 2.5, -1.7); addTree(M, [RB[4], '#fff6e6'], 1.5, .5, .95, -5);
  const rb = grp(); RB.slice(0, 6).forEach((c, i) => rb.add(at(cut(S.arc(3.5 - i * .3, .3, 0, PI), .12, c), 0, 0, -i * .04))); M.add(at(rb, .2, 2.4, -9.5));
  [[-1.9, 7.3, -9], [1.9, 6.6, -8.8], [.2, 8.6, -9]].forEach(([x, y, z]) => M.add(hung(cut(S.cloud(1.7), .16, '#ffffff'), x, y, z)));
  const r = rng(77); for (let i = 0; i < 34; i++) { const x = (r() - .5) * 8, z = -3.4 + r() * 4.6; if (abs(x) < 1.2 && z > -2) continue; M.add(at(candy(CT[i % 6], RB[i % 7]), x, .17, z, -.4, r() - .5, r())); }
}
/* ---------- cake land ---------- */
const cakeSet = grp(backdrop('#5ecbf5'), ground('#ffe89a')); const cake = new THREE.Group(), cakeTop = new THREE.Group(), burst = new THREE.Group(), flames = [];
{
  for (let i = 0; i < 28; i++) { const a = i / 28 * TAU, w = .42; burst.add(at(cut(S.poly([[-.12, .8], [.12, .8], [1.0, 11], [-1.0, 11]]), .05, i % 2 ? '#fff6c9' : ['#ffb3d4', '#ffd98a', '#b8f0c0', '#a5e4ff', '#d6c2ff', '#ffc2a8', '#ffb3d4'][(i / 2) % 7]), 0, 0, 0, 0, 0, a)); } at(burst, 0, 3.6, -11); cakeSet.add(burst);
  let y = .16; cake.add(at(cyl(1.95, 2.05, .16, '#fff6e6', '#ffffff', 2, 48), 0, .08, 0));
  const tier = (r, h, c, top) => {
    const g = grp(at(cyl(r, r, h, c, '#fff6e6', r * 1.6, 48), 0, h / 2, 0)); const n = Math.round(r * 9), pg = new THREE.CylinderGeometry(r + .045, r + .045, 1, n * 10, 1, true), p = pg.attributes.position;
    for (let i = 0; i < p.count; i++) { const a = Math.atan2(p.getZ(i), p.getX(i)); p.setY(i, p.getY(i) > 0 ? .02 : -.07 - .13 * Math.pow(abs(sin(a * n / 2)), .6) - .03 * sin(a * 3)); } pg.computeVertexNormals();
    const ic = new THREE.Mesh(pg, mat('#fffaf0', { double: 1 })); ic.castShadow = ic.receiveShadow = true; ic.position.y = h; g.add(ic, at(cyl(r + .05, r + .05, .05, '#fffaf0', '#fffaf0', 1, 48), 0, h + .02, 0));
    const m = Math.round(r * 7); for (let i = 0; i < m; i++) { const a = (i + .5) / m * PI; g.add(at(candy(['gum', 'heart', 'star'][i % 3], RB[(i + top) % 7]), cos(a) * (r + .05), h * .24, sin(a) * (r + .05), 0, PI / 2 - a, 0)); } g.children.slice(3).forEach(c => c.scale.setScalar(.62)); return g;
  };
  [[1.75, .82, 0], [1.45, .74, 1], [1.18, .68, 2], [.93, .62, 3]].forEach(([r, h, c]) => { const g = tier(r, h, RB[c], c + 2); g.position.y = y; cake.add(g); y += h + .03; });
  cake.userData.top = y; const t5 = tier(.7, .56, RB[4], 5); cakeTop.add(at(t5, 0, 0, .7));
  const t6 = tier(.46, .42, RB[5], 1); cakeTop.add(at(t6, 0, .6, .7)); cakeTop.add(at(cut(S.star(.36, .18), .14, '#ffd93b', { glow: .15 }), 0, 1.42, .7)); cakeTop.position.set(0, y, -.7); cake.add(cakeTop);
  at(cake, 0, 0, -3); cakeSet.add(cake);
  for (let j = 0; j < 2; j++) for (let i = 0; i < 13; i++) { const x = -3.6 + i * .6; cakeSet.add(at(cut(S.poly([[-.24, 0], [.24, 0], [0, -.48]]), .05, RB[(i + j * 3) % 7]), x, 7.6 + j * .95 + .06 * x * x, -6 - j, 0, 0, x * .08)); }
  cakeSet.add(at(cut(S.hill(22, 1.6, 41), .3, '#7fdc8b'), 0, 0, -7.5), at(cut(S.hill(22, .9, 52), .3, '#4ccf6b'), 0, 0, -6));
  addTree(cakeSet, [RB[0], '#fff6e6'], 1.6, .5, -2.35, -4.2); addTree(cakeSet, [RB[5], RB[2]], 1.6, .5, 2.4, -4.2);
  const r = rng(31); for (let i = 0; i < 30; i++) { const x = (r() - .5) * 8, z = -2.6 + r() * 4; if (abs(x) < 1.7 && z > -1.4) continue; cakeSet.add(at(candy(CT[i % 6], RB[i % 7]), x, .17, z, -.4, r() - .5, r())); }
}
const sets = { garden, factory, meadow, cakeSet }; Object.values(sets).forEach(s => scene.add(s));
/* ---------- actors & effects ---------- */
const boy = makeBoy(), dragon = makeDragon(); scene.add(boy, dragon, box, boxRays, belt); const bu = boy.userData, du = dragon.userData;
const animals = [['bunny', '#ff9ccb', '#fff0f6'], ['bear', '#ff9a2e', '#ffe3b0'], ['cat', '#8f63e8', '#e6d7ff'], ['chick', '#ffd93b', '#fff6c9'], ['ele', '#4cc3f5', '#d8f4ff'], ['frog', '#4ccf6b', '#d9ffd0']].map(a => { const x = makeAnimal(...a); scene.add(x); return x; });
const held = lollyTree([RB[0], '#fff6e6'], .4, .24); held.scale.setScalar(.95); at(held, 0, -.66, .1, 0, 0, PI); scene.add(held);
const pool = []; { const r = rng(99); for (let i = 0; i < 230; i++) { const c = candy(CT[i % 6], RB[(i * 5 + floor(i / 6)) % 7]); c.userData = { a: r() * TAU, s: r(), u: r(), v: r(), w: r(), q: r() }; scene.add(c); pool.push(c); } }
const sparks = []; for (let i = 0; i < 26; i++) { const c = cut(S.star(.15, .05, 4), .03, i % 3 ? '#fff3a0' : '#ffffff', { glow: .8 }); scene.add(c); sparks.push(c); }
const drops = []; for (let i = 0; i < 46; i++) { const c = cut(S.blob([[-.09, 0], [0, .12], [.1, .02], [.02, -.1]]), .06, ['#7b4326', '#a9683c', '#ffd93b', '#ff6fb5', '#2fb4f0'][i % 5]); scene.add(c); drops.push(c); }
const bubble = new THREE.Group(); {
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: { value: 0 } }, vertexShader: 'varying vec3 n,v,o;void main(){o=position;vec4 p=modelViewMatrix*vec4(position,1.);n=normalize(normalMatrix*normal);v=normalize(-p.xyz);gl_Position=projectionMatrix*p;}', fragmentShader: `varying vec3 n,v,o;uniform float t;void main(){float f=1.-abs(dot(normalize(n),normalize(v)));float s=.5+.5*sin(o.y*7.+sin(o.x*5.+t)*1.5+t);vec3 c=mix(vec3(.62,.33,.16),vec3(.30,.12,.045),smoothstep(.35,.95,f));c=mix(c,vec3(.85,.55,.32),s*.25*(1.-f));float a=mix(.16,.95,smoothstep(.25,.93,f));a+=s*.08;gl_FragColor=vec4(c*c,a);}` });
  const s = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), m); s.renderOrder = 5; bubble.add(s); bubble.userData = { m };
  const hi = grp(at(cut(S.arc(.78, .13, .62 * PI, .88 * PI), .02, '#fff3e2', { glow: .5 }), 0, 0, 0), at(cut(S.ell(.07), .02, '#fff3e2', { glow: .5 }), -.72, .02, 0), at(cut(S.arc(.8, .06, 1.72 * PI, 1.88 * PI), .02, '#e2a878', { glow: .3 }), 0, 0, 0)); hi.position.z = .62; bubble.add(hi); bubble.userData.hi = hi; scene.add(bubble);
}
// subscribe sign
const sign = new THREE.Group(); {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 256; const g = c.getContext('2d'); const draw = () => { g.fillStyle = '#ff2f3f'; g.fillRect(0, 0, 1024, 256); g.font = '150px Chango'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = 'rgba(110,0,10,.55)'; g.fillText('SUBSCRIBE', 518, 142, 940); g.fillStyle = '#fff'; g.fillText('SUBSCRIBE', 512, 134, 940); t.needsUpdate = true; }; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; draw(); sign.userData.draw = draw;
  sign.add(cut(S.rr(2.62, .84, .28), .16, '#fff6e6'), at(cut(S.rr(2.46, .7, .22), .1, '#ff2f3f'), 0, 0, .1)); const p = new THREE.Mesh(new THREE.PlaneGeometry(2.24, .56), new THREE.MeshStandardMaterial({ map: t, roughness: .8 })); p.position.z = .16; p.receiveShadow = true; sign.add(p, string(-1, .4, 0, 9), string(1, .4, 0, 9)); scene.add(sign);
}
const bell = grp(at(cut(S.blob([[-.3, -.2], [-.2, .02], [-.16, .24], [0, .34], [.16, .24], [.2, .02], [.3, -.2], [0, -.23]]), .14, '#ffd93b'), 0, 0, 0), at(cut(S.ell(.08), .1, '#ff9a2e'), 0, -.27, 0), string(0, .3, 0, 9)); scene.add(bell);

/* ================= posing ================= */
let F = 0; const J = (i, a) => { const r = rng(F * 131 + i * 977 + 7); r(); return (r() - .5) * 2 * a; };
function hideAll() { [...Object.values(sets), boy, dragon, box, boxRays, belt, bubble, sign, bell, held, ...animals, ...pool, ...sparks, ...drops].forEach(o => o.visible = false); glow.intensity = 0; }
function reset() {
  hideAll(); for (const c of [boy, dragon]) { c.scale.set(1, 1, 1); c.rotation.set(0, 0, 0); c.position.set(0, 0, 0); const u = c.userData; for (const o of [u.body, u.head, u.H, ...u.arms, ...u.legs, ...(u.wings || [])]) { o.rotation.set(0, 0, 0); o.scale.set(1, 1, 1); } u.legs.forEach((l, i) => { l.position.z = c === boy ? 0 : .02; l.position.y = c === boy ? .55 : .09; }); }
  bu.body.position.y = .5; du.body.position.y = .12; du.sn.scale.set(1, 1, 1); lid.rotation.x = 0; box.position.set(0, 0, 0); box.rotation.set(0, 0, 0); box.scale.set(1, 1, 1); cakeTop.rotation.x = 0; cake.scale.set(1, 1, 1); cake.rotation.set(0, 0, 0);
}
const show = (...o) => o.forEach(x => x.visible = true);
const arms = (c, l, r, fl = 0, fr = 0) => { const a = c.userData.arms; a[0].rotation.set(-fl, 0, -l); a[1].rotation.set(-fr, 0, r); };
function idle(c, t, k = 1) { const u = c.userData, b = sin(t * 7) * .02 * k; u.body.scale.set(1 - b, 1 + b, 1 - b); u.head.rotation.z += sin(t * 3.4) * .05 * k; if (u.tuft) u.tuft.rotation.z = sin(t * 9) * .16; if (u.wings) { u.wings.forEach(w => w.rotation.y = -.35 + sin(t * 13) * .5); u.tail.rotation.y = .35 + sin(t * 6) * .3; } }
function walk(c, t, amp = .55, rate = 9) { const u = c.userData, p = t * rate; u.legs.forEach((l, i) => { const s = sin(p + i * PI); if (c === boy) l.rotation.x = -s * amp; else { l.position.z = .02 + s * .13; l.position.y = .09 + max(0, cos(p + i * PI)) * .1; } }); u.body.position.y += abs(cos(p)) * .07; u.body.rotation.z = sin(p) * .05; u.arms[0].rotation.x += sin(p) * amp; u.arms[1].rotation.x -= sin(p) * amp; }
function camera(p, l, fov = 36, focus) { cam.position.set(...p); cam.position.x += J(90, .004); cam.position.y += J(91, .004); cam.fov = fov; cam.updateProjectionMatrix(); cam.lookAt(...l); cam.updateMatrixWorld(); cam.userData.focus = focus ?? cam.position.distanceTo(new THREE.Vector3(...l)); }
const mix3 = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));
function light(x, y, z, tx = 0, tz = 0) { key.position.set(tx + x, y, tz + z); key.target.position.set(tx, 1, tz); key.target.updateMatrixWorld(); }
// candies thrown out of a point
function fountain(t, o, n, { up = 7, spread = 1.7, g = 9, rate = .5, front = 1, floor: fl = .15, size = 1.15 } = {}) { for (let i = 0; i < n; i++) { const c = pool[i], u = c.userData, lt = t - u.u * rate; if (lt <= 0) continue; c.visible = true; const v = up * (.55 + u.v * .75); const x = cos(u.a) * spread * (.25 + u.s), z = sin(u.a) * spread * (.25 + u.s) * .8 + front * u.w; let y = o[1] + v * lt - g * lt * lt / 2; const land = y < fl; if (land) y = fl; const T = (v + Math.sqrt(v * v + 2 * g * (o[1] - fl))) / g, q = land ? T : lt; c.position.set(o[0] + x * q, y, o[2] + z * q); c.rotation.set(land ? -1.1 : q * 4 * (u.q - .5), q * 5 * (u.w - .5), q * 7 * (u.s - .5)); c.scale.setScalar(size * (.75 + u.q * .7) * min(1, lt * 8)); } }
function rain(t, n, z0, z1, off = 0, w = 5, speed = 2.6, h = 8) { for (let i = 0; i < n; i++) { const c = pool[pool.length - 1 - i], u = c.userData; c.visible = true; const y = h - ((t * speed * (.7 + u.v * .6) + u.u * (h + 1)) % (h + 1)); c.position.set((u.s - .5) * w, y, lerp(z0, z1, u.w)); c.rotation.set(t * 3 * (u.q - .5), t * 4 * (u.a / 6 - .5), t * 2 + u.a); c.scale.setScalar(.8 + u.q * .5); } }
// candy wipe right in front of the lens, k 0..1 (covered at .5)
function wipe(k) { if (k <= 0 || k >= 1) return; const f = new THREE.Vector3(), r = new THREE.Vector3(), u = new THREE.Vector3(); cam.matrixWorld.extractBasis(r, u, f); f.negate(); const D = 2.6, hh = Math.tan(cam.fov * PI / 360) * D, hw = hh * W / H; for (let i = 0; i < 84; i++) { const c = pool[i], q = c.userData; c.visible = true; const col = i % 7, row = floor(i / 7); const y = lerp(-3.3, 3.3, k) * hh + (row / 11 - .5) * hh * 2.5 + (q.u - .5) * .1, x = ((col + .5 + (row % 2) * .5) / 7 - .53) * hw * 2.4; c.position.copy(cam.position).addScaledVector(f, D + (i % 3) * .1).addScaledVector(r, x).addScaledVector(u, y); c.quaternion.copy(cam.quaternion); c.rotateZ(q.a + k * 3 * (q.s - .5)); c.scale.setScalar(.62 + q.q * .12); } }
function sparkle(t, o, r, n = 26, sz = 1) { for (let i = 0; i < n; i++) { const c = sparks[i], p = pool[i].userData, k = (t * 1.3 + p.u) % 1; c.visible = true; const a = p.a + floor(t * 1.3 + p.u) * 2.4; c.position.set(o[0] + cos(a) * r * (.85 + p.s * .6), o[1] + sin(a) * r * (.85 + p.v * .6) + k * .3, o[2] + (p.w - .3) * .9); c.scale.setScalar(sin(k * PI) * (.6 + p.q) * sz + .001); c.rotation.z = k * 1.5; } }
const hop = (t, per, h) => { const k = (t % per) / per; return 4 * h * k * (1 - k); };
const blinkAt = (t, ...ts) => ts.some(b => t >= b && t < b + .14);

const add = (a, b) => a.map((v, i) => v + b[i]);

/* ================= post: AO + depth of field + grade ================= */
const rtA = new THREE.WebGLRenderTarget(W, H, { samples: 4, type: THREE.HalfFloatType }); rtA.depthTexture = new THREE.DepthTexture(W, H, THREE.UnsignedIntType);
const rtB = new THREE.WebGLRenderTarget(W / 2, H / 2), rtC = new THREE.WebGLRenderTarget(W / 2, H / 2);
const VS = 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}';
const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), qs = new THREE.Scene(), qc = new THREE.Camera(); quad.frustumCulled = false; qs.add(quad);
const LZ = 'uniform float n,f;uniform sampler2D D;float lz(vec2 p){float d=texture2D(D,p).r*2.-1.;return 2.*n*f/(f+n-d*(f-n));}';
const U = (o) => Object.fromEntries(Object.entries({ D: rtA.depthTexture, n: .3, f: 60, ...o }).map(([k, v]) => [k, { value: v }]));
const aoM = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: U({ th: .3, as: W / H, fr: 0 }), vertexShader: VS, fragmentShader: `varying vec2 u;uniform float th,as,fr;${LZ}
vec3 P(vec2 p){float z=lz(p);return vec3((p*2.-1.)*vec2(as,1.)*th*z,-z);}
void main(){vec3 p=P(u);vec2 e=vec2(1.2/${W}.,1.2/${H}.);vec3 a=P(u+vec2(e.x,0.))-p,b=p-P(u-vec2(e.x,0.)),c=P(u+vec2(0.,e.y))-p,d=p-P(u-vec2(0.,e.y));vec3 N=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(d.z)?c:d));
float o=0.,r0=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))));for(int i=0;i<14;i++){float k=(float(i)+.5)/14.;float an=(float(i)*2.4+r0*6.283);float R=.42*k;vec2 q=u+vec2(cos(an)/as,sin(an))*R/(2.*th*(-p.z));vec3 v=P(q)-p;float l=length(v);o+=max(0.,dot(v/max(l,1e-4),N)-.12)*smoothstep(.62,.05,l);}gl_FragColor=vec4(vec3(clamp(1.-o/14.*2.1,0.,1.)),1.);}` });
const blM = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: U({ T: rtB.texture }), vertexShader: VS, fragmentShader: `varying vec2 u;uniform sampler2D T;${LZ}void main(){float z=lz(u),s=0.,w=0.;for(int x=-2;x<=2;x++)for(int y=-2;y<=2;y++){vec2 q=u+vec2(float(x),float(y))*2./vec2(${W}.,${H}.);float k=step(abs(lz(q)-z),.12)+.001;s+=texture2D(T,q).r*k;w+=k;}gl_FragColor=vec4(vec3(s/w),1.);}` });
const fiM = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: U({ T: rtA.texture, A: rtC.texture, fo: 6, fl: 1, sd: 0 }), vertexShader: VS, fragmentShader: `varying vec2 u;uniform sampler2D T,A;uniform float fo,fl,sd;${LZ}
float coc(float z){float d=(z-fo)/z;return d>0.?min(max(0.,d-.06)*24.,11.):min(max(0.,-d-.1)*30.,13.);}
vec3 S(vec2 p){float a=texture2D(A,p).r;return min(texture2D(T,p).rgb,vec3(1.6))*mix(vec3(.30,.16,.14),vec3(1.),a);}
void main(){float z=lz(u),c=coc(z);vec3 s=S(u);float w=1.;for(int i=0;i<30;i++){float r=sqrt((float(i)+.5)/30.)*13.,a=float(i)*2.39996;vec2 q=u+vec2(cos(a),sin(a))*r/vec2(${W}.,${H}.);float zq=lz(q),cq=coc(zq);if(zq>z)cq=min(cq,c);float k=smoothstep(r-1.5,r+.5,cq);s+=S(q)*k;w+=k;}s/=w;
s*=fl*1.2;float l=dot(s,vec3(.3,.6,.1));s=mix(vec3(l),s,1.14);s=max(s,0.);s=mix(s,1.-exp(-(s-.7)/.45)*.45+.0-.15*step(9.,l),step(.7,s))*1.;s=min(s,1.);
vec2 v=u-.5;s*=1.-dot(v,v)*.26;s=mix(s*12.92,1.055*pow(max(s,1e-5),vec3(1./2.4))-.055,step(.0031308,s));s+=(fract(sin(dot(gl_FragCoord.xy+sd,vec2(12.98,78.23)))*43758.5)-.5)*.022;gl_FragColor=vec4(s,1.);}` });
fiM.fragmentShader = fiM.fragmentShader.replace("s=mix(s,1.-exp(-(s-.7)/.45)*.45+.0-.15*step(9.,l),step(.7,s))*1.;", "s=mix(s,.7+.3*(1.-exp(-(s-.7)/.3)),step(.7,s));");
function pass(m, rt) { quad.material = m; R.setRenderTarget(rt); R.render(qs, qc); }

function tick(t) {
  flowT.offset.y = t * .85; riverT.offset.y = t * .3; falls.forEach(f => f.userData.tick(t)); gears.forEach(g => g.rotation.z = t * g.userData.v * 1.6); puffs.forEach(p => { const k = (t * .35 + p.userData.k + 9) % 1; p.position.set(p.userData.x + sin(k * 5) * .15, p.userData.y + k * 2.2, .1); p.scale.setScalar(.25 + k * .9 * (k > .85 ? (1 - k) / .15 : 1) + .001); });
  tops.forEach((s, i) => { s.rotation.z = -t * (.5 + (i % 3) * .3); }); clouds.forEach((c, i) => c.rotation.z = sin(t * 1.4 + i) * .035); garden.userData.sun.userData.rays.rotation.z = t * .4; flowers.forEach((f, i) => { f.rotation.z = sin(t * 3 + i) * .09; f.userData.f.rotation.z = sin(t * 2 + i) * .2; });
}

export { THREE, TAU, rng, clamp, lerp, seg, ease, outBack, outElastic, mat, cut, S, at, grp, stack, cyl, boxM, RB, swirl, candy, face, W, H, R, scene, cam, hemi, key, glow, sets, boy, dragon, animals, box, lid, boxRays, belt, slats, wheels, bubble, sign, bell, held, cake, cakeTop, burst, pool, sparks, drops, tops, clouds, lollyTree, backdrop, ground, hung, sun, J, setFrame, reset, show, idle, walk, camera, light, fountain, rain, wipe, sparkle, hop, tick, rtA, aoM, blM, fiM, rtB, rtC, pass };
function setFrame(i) { F = i; }
