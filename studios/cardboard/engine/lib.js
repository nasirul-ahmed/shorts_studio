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

/* ---------- cardboard textures ---------- */
function canvas(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }
function tex(c, srgb = true) { const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; }
// painted card: near-white multiplier with fibres, flute shadows and brush streaks
const paperC = canvas(512, 512); {
  const g = paperC.getContext('2d'), r = rng(5); g.fillStyle = '#fafafa'; g.fillRect(0, 0, 512, 512);
  for (let x = 0; x < 512; x += 16) { const gr = g.createLinearGradient(x, 0, x + 16, 0); gr.addColorStop(0, 'rgba(0,0,0,.055)'); gr.addColorStop(.5, 'rgba(255,255,255,.08)'); gr.addColorStop(1, 'rgba(0,0,0,.055)'); g.fillStyle = gr; g.fillRect(x, 0, 16, 512); }
  for (let i = 0; i < 34; i++) { g.fillStyle = `rgba(${r() < .5 ? '0,0,0' : '255,255,255'},${.02 + r() * .05})`; g.fillRect(0, r() * 512, 512, 2 + r() * 14); }
  for (let i = 0; i < 1500; i++) { g.strokeStyle = `rgba(${r() < .6 ? '70,40,10' : '255,255,255'},${.05 + r() * .15})`; g.lineWidth = .6 + r(); g.beginPath(); const x = r() * 512, y = r() * 512, a = r() * TAU, l = 3 + r() * 12; g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); }
}
const paper = tex(paperC); paper.repeat.set(.55, .55);
const bumpT = tex(paperC, false); bumpT.repeat.set(.55, .55);
// cut edge: two liners with a wave between
const edgeC = canvas(512, 64); {
  const g = edgeC.getContext('2d'); g.fillStyle = '#c79a63'; g.fillRect(0, 0, 512, 64);
  g.strokeStyle = '#6d4522'; g.lineWidth = 9; g.beginPath(); for (let x = -4; x <= 516; x += 2) { const y = 32 + Math.sin(x / 512 * TAU * 8) * 17; x < 0 ? g.moveTo(x, y) : g.lineTo(x, y); } g.stroke();
  g.strokeStyle = '#edc891'; g.lineWidth = 5; g.beginPath(); for (let x = -4; x <= 516; x += 2) { const y = 29 + Math.sin(x / 512 * TAU * 8) * 17; x < 0 ? g.moveTo(x, y) : g.lineTo(x, y); } g.stroke();
  g.fillStyle = '#e8c08a'; g.fillRect(0, 0, 512, 8); g.fillRect(0, 56, 512, 8);
}
const edgeT = tex(edgeC); edgeT.repeat.set(1.3, 1);
const edgeMat = new THREE.MeshStandardMaterial({ map: edgeT, roughness: .95 });
const plainEdge = new THREE.MeshStandardMaterial({ color: '#d3a66e', roughness: .95 });
const ridgeC = canvas(1024, 8); { const g = ridgeC.getContext('2d'); for (let x = 0; x < 1024; x++) { const v = Math.round(200 + 55 * Math.sin(x / 1024 * TAU * 40)); g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(x, 0, 1, 8); } }

const mats = new Map();
export function mat(color, o = {}) {
  const k = color + JSON.stringify(o); if (mats.has(k)) return mats.get(k);
  const m = new THREE.MeshStandardMaterial({ color, map: paper, bumpMap: bumpT, bumpScale: .6, roughness: o.rough ?? .88, metalness: o.metal ?? 0, side: o.double ? THREE.DoubleSide : THREE.FrontSide });
  if (o.glow) { m.emissive = new THREE.Color(color); m.emissiveIntensity = o.glow; }
  mats.set(k, m); return m;
}
export function ridge(color, reps = 1) {
  const t = tex(ridgeC); t.repeat.set(reps, 1); const b = tex(ridgeC, false); b.repeat.set(reps, 1);
  return new THREE.MeshStandardMaterial({ color, map: t, bumpMap: b, bumpScale: 3, roughness: .85 });
}
const sh = m => { m.castShadow = m.receiveShadow = true; return m; };

/* ---------- cut-outs ---------- */
export function cutGeo(shape, d, seg = 10) {
  const g = new THREE.ExtrudeGeometry(shape, { depth: d, bevelEnabled: false, curveSegments: seg });
  g.translate(0, 0, -d / 2); const gr = g.groups.find(x => x.materialIndex === 1), uv = g.attributes.uv;
  if (gr) for (let i = gr.start; i < gr.start + gr.count; i++) uv.setY(i, uv.getY(i) > 1 - d / 2 ? 1 : 0);
  return g;
}
export function cut(shape, d, color, o = {}) {
  const face = color.isMaterial ? color : mat(color, o);
  return sh(new THREE.Mesh(cutGeo(shape, d, o.seg ?? 12), [face, o.edge ?? (d < .045 ? plainEdge : edgeMat)]));
}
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
export function at(o, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) { o.position.set(x, y, z); o.rotation.set(rx, ry, rz); return o; }
export function grp(...c) { const g = new THREE.Group(); c.forEach(x => x && g.add(x)); return g; }
// stacked layers of card giving a stepped 3D form, front face at z=+depth/2
export function stack(fn, n, depth, color, o = {}) {
  const g = new THREE.Group(), lt = depth / n;
  for (let i = 0; i < n; i++) { const u = (i + .5) / n * 2 - 1, k = Math.sqrt(1 - Math.pow(Math.abs(u) * (o.round ?? .72), 2.2)); g.add(at(cut(fn(k), lt * .96, color, { seg: 16, ...o.cut }), 0, 0, u * depth / 2)); }
  return g;
}
export function cyl(r1, r2, h, sideColor, topColor, reps = 1, n = 36) { const m = sh(new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, h, n), [ridge(sideColor, reps), mat(topColor ?? sideColor), mat(topColor ?? sideColor)])); return m; }
export function boxM(w, h, d, color, o) { return sh(new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat(color, o))); }

export const RB = ['#ff4f5e', '#ff9a2e', '#ffd93b', '#4ccf6b', '#2fb4f0', '#8f63e8', '#ff6fb5'];

/* ---------- swirls ---------- */
function swirlTex(cols) { const c = canvas(256, 256), g = c.getContext('2d'), im = g.createImageData(256, 256), pal = cols.map(x => new THREE.Color(x).convertLinearToSRGB()); for (let y = 0; y < 256; y++)for (let x = 0; x < 256; x++) { const dx = x - 128, dy = y - 128, r = Math.hypot(dx, dy) / 128, a = Math.atan2(dy, dx) / TAU; let k = (a * 2 + r * 2.6) % 1; if (k < 0) k += 1; const q = pal[Math.floor(k * cols.length) % cols.length], n = .93 + .07 * Math.sin(x * .8), i = (y * 256 + x) * 4; im.data[i] = q.r * 255 * n; im.data[i + 1] = q.g * 255 * n; im.data[i + 2] = q.b * 255 * n; im.data[i + 3] = 255; } g.putImageData(im, 0, 0); return tex(c); }
const swM = new Map();
export function swirl(r, d, cols) { const k = cols.join(); if (!swM.has(k)) swM.set(k, new THREE.MeshStandardMaterial({ map: swirlTex(cols), roughness: .7 })); const m = sh(new THREE.Mesh(new THREE.CylinderGeometry(r, r, d, 40), [plainEdge, swM.get(k), swM.get(k)])); m.rotation.x = Math.PI / 2; return grp(m); }

/* ---------- candies ---------- */
const candyCache = {};
export function candy(type, color, c2 = '#fff6e6') {
  const k = type + color; if (!candyCache[k]) {
    let g;
    if (type === 'wrap') { g = grp(swirl(.2, .12, [color, c2])); for (const s of [-1, 1]) { g.add(at(cut(S.poly([[0, 0], [.24, .19], [.19, 0.06], [.25, 0], [.19, -.06], [.24, -.19]]), .04, color), s * .17, 0, 0, 0, s < 0 ? Math.PI : 0, 0)); } }
    if (type === 'star') g = grp(cut(S.star(.26, .14), .1, color));
    if (type === 'heart') g = grp(cut(S.heart(.21), .1, color));
    if (type === 'donut') { g = grp(cut(S.ring(.25, .09), .09, '#e2a868'), at(cut(S.ring(.225, .11), .04, color), 0, 0, .06)); for (let i = 0; i < 6; i++) g.add(at(cut(S.rr(.07, .025, .01), .02, RB[(i * 3) % 7]), Math.cos(i * 1.05) * .165, Math.sin(i * 1.05) * .165, .09, 0, 0, i * 2)); }
    if (type === 'gum') g = grp(cut(S.blob([[-.2, -.16], [-.15, .1], [0, .2], [.15, .1], [.2, -.16], [0, -.18]]), .16, color), at(cut(S.ell(.03, .07), .02, '#ffffff'), -.08, .03, .09, 0, 0, -.4));
    if (type === 'lolly') g = grp(at(swirl(.2, .08, [color, c2]), 0, .1, 0), at(cut(S.rr(.05, .4, .02), .05, '#fff3dc'), 0, -.28, 0));
    candyCache[k] = g;
  } return candyCache[k].clone();
}
export const CT = ['wrap', 'star', 'heart', 'donut', 'gum', 'lolly'];

/* ---------- faces ---------- */
function eye(r, pr, iris) {
  const g = new THREE.Group(), open = new THREE.Group();
  open.add(cut(S.ell(r + .018, r * 1.14 + .018), .03, '#3a2320', { edge: mat('#3a2320') }), at(cut(S.ell(r, r * 1.14), .035, '#ffffff', { edge: mat('#ffffff'), glow: .12 }), 0, 0, .012));
  const pu = grp(cut(S.ell(pr * 1.16), .02, iris, { edge: mat(iris) }), at(cut(S.ell(pr * .84), .02, '#1d1216', { edge: mat('#1d1216') }), 0, 0, .012), at(cut(S.ell(pr * .32), .015, '#ffffff', { glow: .6 }), -pr * .32, pr * .4, .026), at(cut(S.ell(pr * .16), .015, '#ffffff', { glow: .6 }), pr * .34, -pr * .3, .026));
  pu.position.z = .04; open.add(pu);
  const happy = cut(S.arc(r * .95, r * .3, .12 * Math.PI, .88 * Math.PI), .04, '#3a2320', { edge: mat('#3a2320') }); happy.position.y = -r * .45;
  g.add(open, happy); g.userData = { open, pu, happy, r, pr }; return g;
}
function mouths(s, dark = '#7a1f2b') {
  const e = { edge: mat(dark) }, g = new THREE.Group();
  const smile = cut(S.arc(.2 * s, .05 * s, 1.12 * Math.PI, 1.88 * Math.PI), .03, dark, e); smile.position.y = .12 * s;
  const open = grp(cut(S.half(.21 * s, 1.15), .03, dark, e), at(cut(S.half(.12 * s, .75), .02, '#ff7d92', { edge: mat('#ff7d92') }), 0, -.13 * s, .015), at(cut(S.rr(.3 * s, .055 * s, .02), .02, '#ffffff', { edge: mat('#ffffff') }), 0, -.035 * s, .017)); open.position.y = .06 * s;
  const o = grp(cut(S.ell(.1 * s, .14 * s), .03, dark, e), at(cut(S.ell(.06 * s, .05 * s), .02, '#ff7d92', { edge: mat('#ff7d92') }), 0, -.06 * s, .015));
  const wob = cut(S.poly([[-.16, .02], [-.08, .07], [0, .02], [.08, .07], [.16, .02], [.16, -.03], [.08, .02], [0, -.03], [-.08, .02], [-.16, -.03]].map(p => p.map(v => v * s))), .03, dark, e);
  const m = { smile, open, o, wob }; Object.values(m).forEach(x => g.add(x)); g.userData = m; return g;
}
export function face(c, f) {
  const { eyes, mouth, brows } = c.userData; const d = { eyes: 'open', mouth: 'smile', look: [0, 0], brow: 0, tilt: 0, ms: 1, wide: 1, ...f };
  eyes.forEach((e, i) => { const u = e.userData; u.open.visible = d.eyes !== 'happy'; u.happy.visible = d.eyes === 'happy'; const lim = u.r - u.pr * .75; u.pu.position.x = d.look[0] * lim; u.pu.position.y = d.look[1] * lim * 1.1; u.open.scale.set(d.wide, d.eyes === 'blink' ? .12 : d.eyes === 'squint' ? .5 : d.wide, 1); });
  for (const k in mouth.userData) mouth.userData[k].visible = k === d.mouth; mouth.scale.set(d.ms, d.ms, 1);
  brows?.forEach((b, i) => { b.position.y = b.userData.y + d.brow; b.rotation.z = (i ? -1 : 1) * d.tilt; });
}

/* ---------- the boy ---------- */
export function makeBoy() {
  const SK = '#f0b07c', root = new THREE.Group(), body = new THREE.Group(), head = new THREE.Group();
  const limb = (w, l, c) => { const g = new THREE.Group(); g.add(at(cut(S.rr(w, l, w * .45), .14, c), 0, -l / 2 + w * .3, 0)); return g; };
  const legs = [-1, 1].map(s => { const g = limb(.2, .5, SK); g.add(at(cut(S.rr(.22, .13, .04), .16, '#ffffff'), 0, -.3, 0), at(cut(S.rr(.22, .05, .02), .17, '#ff6fb5'), 0, -.3, 0), at(stack(k => S.blob([[-.17 * k, -.09], [.17 * k, -.09], [.17 * k, .04], [.05, .11 * k], [-.12 * k, .08]]), 3, .36, '#ff4f5e'), 0, -.46, .06)); g.position.set(s * .17, .55, 0); root.add(g); return g; });
  // body: tee + dungaree shorts
  body.position.y = .5;
  const tor = k => S.blob([[-.36 * k, 0], [-.35 * k, .35], [-.24 * k, .72], [.24 * k, .72], [.35 * k, .35], [.36 * k, 0], [0, -.06]]);
  body.add(stack(tor, 5, .5, '#ffd93b', { round: .6 }));
  const bot = k => S.blob([[-.39 * k, -.1], [-.39 * k, .3], [0, .34], [.39 * k, .3], [.39 * k, -.1], [.06, -.12], [0, -.02], [-.06, -.12]]);
  body.add(stack(bot, 5, .56, '#2fa9d8', { round: .6 }));
  body.add(at(cut(S.rr(.38, .34, .06), .05, '#2fa9d8'), 0, .43, .25), at(cut(S.star(.12, .06), .04, '#ff4f5e'), 0, .43, .29));
  for (const s of [-1, 1]) body.add(at(cut(S.rr(.075, .3, .03), .04, '#2fa9d8'), s * .17, .63, .235, -.12), at(cut(S.ell(.04), .04, '#fff3c4'), s * .17, .56, .29));
  const arms = [-1, 1].map(s => { const g = new THREE.Group(); g.add(at(cut(S.rr(.17, .56, .08), .13, SK), 0, -.24, 0), at(cut(S.rr(.22, .24, .08), .19, '#ffd93b'), 0, -.05, 0), at(cut(S.ell(.12), .14, SK), 0, -.55, 0), at(cut(S.ell(.04, .08), .13, SK), -s * .1, -.5, .01, 0, 0, -s * .6), at(cut(S.ell(.035), .03, '#d9a23c'), 0, 0, .11)); g.position.set(s * .37, .6, .02); body.add(g); return g; });
  // head
  head.position.y = .7; const H = new THREE.Group(); H.position.y = .56; head.add(H);
  H.add(stack(k => S.blob([[-.6 * k, .02], [-.5 * k, -.38 * k], [0, -.54 * k], [.5 * k, -.38 * k], [.6 * k, .02], [.5 * k, .42 * k], [0, .56 * k], [-.5 * k, .42 * k]]), 7, .84, SK));
  for (const s of [-1, 1]) H.add(at(cut(S.ell(.14, .17), .12, SK), s * .62, -.04, 0), at(cut(S.ell(.08, .1), .03, '#e0925f'), s * .63, -.04, .07));
  const HR = '#5a2f1c';
  H.add(at(stack(k => S.blob([[-.68 * k, -.02], [-.62 * k, .42 * k], [-.2, .72 * k], [.3 * k, .7 * k], [.64 * k, .4 * k], [.68 * k, -.02], [.55 * k, .16], [0, .3], [-.55 * k, .16]]), 5, .8, HR), 0, .03, -.09));
  H.add(at(cut(S.blob([[-.6, .2], [-.46, .52], [0, .66], [.46, .52], [.6, .2], [.42, .3], [.26, .22], [.08, .36], [-.12, .24], [-.3, .36], [-.46, .2]]), .09, HR), 0, .04, .37));
  const tuft = cut(S.blob([[-.1, 0], [-.16, .2], [-.02, .34], [.18, .36], [.08, .22], [.12, 0]]), .1, HR); at(tuft, 0, .66, 0); H.add(tuft);
  const eyes = [-1, 1].map(s => { const e = eye(.17, .1, '#7a4a21'); at(e, s * .235, .0, .435); H.add(e); return e; });
  const brows = [-1, 1].map(s => { const b = cut(S.rr(.2, .05, .025), .035, HR, { edge: mat(HR) }); at(b, s * .235, .26, .45); b.userData.y = .26; H.add(b); return b; });
  for (const s of [-1, 1]) H.add(at(cut(S.ell(.095, .07), .025, '#ff8f8a'), s * .4, -.2, .43));
  H.add(at(cut(S.ell(.055, .045), .06, '#e0925f'), 0, -.13, .46));
  const mouth = mouths(.95); at(mouth, 0, -.31, .44); H.add(mouth);
  body.add(head); root.add(body);
  root.userData = { body, head, H, arms, legs, eyes, mouth, brows, tuft }; face(root, {}); return root;
}

/* ---------- chocolate dragon ---------- */
export function makeDragon() {
  const C = '#8a4c2a', CD = '#5b2d17', CR = '#ffdfae', root = new THREE.Group(), body = new THREE.Group(), head = new THREE.Group();
  const feet = [-1, 1].map(s => { const g = grp(at(stack(k => S.blob([[-.17 * k, -.08], [.17 * k, -.08], [.16 * k, .06], [0, .13 * k], [-.16 * k, .06]]), 3, .36, C), 0, 0, .08)); for (const q of [-1, 0, 1]) g.add(at(cut(S.ell(.035, .045), .04, CR), q * .09, -.04, .27)); g.position.set(s * .22, .09, .02); root.add(g); return g; });
  body.position.y = .12;
  body.add(stack(k => S.blob([[-.4 * k, .1], [-.36 * k, .42], [-.2 * k, .72], [.2 * k, .72], [.36 * k, .42], [.4 * k, .1], [0, -.04]]), 6, .64, C));
  body.add(at(cut(S.blob([[-.24, .06], [-.23, .35], [-.12, .56], [.12, .56], [.23, .35], [.24, .06], [0, 0]]), .05, CR), 0, 0, .33));
  for (let i = 0; i < 3; i++) body.add(at(cut(S.rr(.36 - i * .06, .03, .01), .02, '#e0a765'), 0, .12 + i * .14, .36));
  // tail with gumdrop spikes
  const tail = new THREE.Group(); let p = tail; for (let i = 0; i < 5; i++) { const g = new THREE.Group(); g.add(at(cut(S.ell(.2 - i * .028, .17 - i * .024), .2 - i * .025, C), .1, 0, 0), at(cut(S.poly([[-.07, 0], [0, .15], [.07, 0]]), .06, RB[i]), .1, .15 - i * .02, 0)); if (i) g.position.set(.19 - i * .012, .02, 0); g.rotation.z = i ? .3 : -.1; p.add(g); p = g; } p.add(at(cut(S.heart(.14), .08, '#ff6fb5'), .28, .02, 0, 0, 0, -1.2)); tail.position.set(.3, .15, -.14); tail.rotation.y = .35; body.add(tail);
  const wings = [-1, 1].map(s => { const g = new THREE.Group(); const w = cut(S.poly([[0, 0], [.1, .5], [.36, .62], [.72, .5], [.6, .32], [.62, .12], [.42, .14], [.34, -.04], [.18, .04]]), .06, '#ffb52e'); g.add(w); for (const a of [.5, .85, 1.2]) g.add(at(cut(S.rr(.42, .035, .015), .02, '#ff7f3f'), Math.cos(a) * .3, Math.sin(a) * .3, .045, 0, 0, a), at(cut(S.rr(.42, .035, .015), .02, '#ff7f3f'), Math.cos(a) * .3, Math.sin(a) * .3, -.045, 0, 0, a)); const h = grp(g); h.scale.x = s; at(h, s * .26, .4, -.2); body.add(h); return g; });
  const arms = [-1, 1].map(s => { const g = grp(at(cut(S.rr(.13, .32, .06), .13, C), 0, -.12, 0), at(cut(S.ell(.085), .14, C), 0, -.27, 0)); g.position.set(s * .33, .5, .16); body.add(g); return g; });
  head.position.y = .66; const H = new THREE.Group(); H.position.y = .42; head.add(H);
  H.add(stack(k => S.blob([[-.56 * k, .02], [-.5 * k, -.3 * k], [0, -.42 * k], [.5 * k, -.3 * k], [.56 * k, .02], [.42 * k, .4 * k], [0, .5 * k], [-.42 * k, .4 * k]]), 7, .8, C));
  const sn = grp(stack(k => S.blob([[-.36 * k, 0], [-.3 * k, -.19 * k], [0, -.25 * k], [.3 * k, -.19 * k], [.36 * k, 0], [.24 * k, .16 * k], [0, .19 * k], [-.24 * k, .16 * k]]), 4, .32, '#94552f')); at(sn, 0, -.18, .46); H.add(sn);
  for (const s of [-1, 1]) sn.add(at(cut(S.ell(.04, .05), .03, CD), s * .1, .09, .165));
  for (const s of [-1, 1]) { const h = grp(at(cut(S.blob([[-.09, 0], [-.07, .2], [.02, .36], [.08, .2], [.09, 0]]), .13, '#ffe08a'), 0, 0, 0), at(cut(S.rr(.16, .045, .01), .14, '#ff6fb5'), 0, .08, 0), at(cut(S.rr(.12, .04, .01), .14, '#ff6fb5'), .005, .18, 0)); at(h, s * .3, .4, 0, 0, 0, -s * .35); H.add(h); H.add(at(cut(S.blob([[0, -.1], [.2, -.06], [.36, .12], [.16, .16], [0, .08]]), .08, C), s * .5, .06, -.02, 0, s < 0 ? Math.PI : 0, .15)); }
  RB.slice(0, 4).forEach((c, i) => H.add(at(cut(S.poly([[-.12, 0], [0, .26 - i * .02], [.12, 0]]), .07, c), 0, .46 - i * .09, .12 - i * .17, 0, .0, 0)));
  const eyes = [-1, 1].map(s => { const e = eye(.18, .115, '#d2571e'); at(e, s * .23, .13, .415); H.add(e); return e; });
  for (const s of [-1, 1]) H.add(at(cut(S.ell(.085, .06), .025, '#ff8fb0'), s * .43, -.1, .42));
  const mouth = mouths(.72, '#4a1420'); at(mouth, 0, -.07, .17); sn.add(mouth);
  body.add(head); root.add(body); root.userData = { body, head, H, arms, legs: feet, eyes, mouth, wings, tail, sn }; face(root, {}); return root;
}

/* ---------- candy animals ---------- */
export function makeAnimal(type, col, c2) {
  const g = new THREE.Group(), b = new THREE.Group(); g.add(b);
  b.add(at(stack(k => S.ell(.2 * k, .21 * k), 4, .32, col), 0, .2, 0), at(cut(S.ell(.12, .13), .03, c2), 0, .19, .18));
  const h = new THREE.Group(); h.position.y = .5; b.add(h); h.add(stack(k => S.ell(.28 * k, .25 * k), 5, .4, col));
  const ear = (fn, inner, x, y, r) => { for (const s of [-1, 1]) { h.add(at(cut(fn, .08, col), s * x, y, 0, 0, 0, -s * r)); if (inner) h.add(at(cut(inner, .03, c2), s * x, y, .055, 0, 0, -s * r)); } };
  if (type === 'bunny') ear(S.ell(.08, .22), S.ell(.045, .15), .13, .38, .2);
  if (type === 'bear') ear(S.ell(.1), S.ell(.055), .2, .2, 0);
  if (type === 'cat') ear(S.poly([[-.1, -.06], [0, .18], [.1, -.06]]), S.poly([[-.05, -.03], [0, .1], [.05, -.03]]), .17, .22, .25);
  if (type === 'chick') { ear(S.ell(.12, .08), null, .3, -.12, .5); h.add(at(cut(S.heart(.09), .06, '#ff4f5e'), 0, .3, 0)); }
  if (type === 'ele') ear(S.ell(.17, .19), S.ell(.11, .13), .33, .03, 0);
  if (type === 'frog') { ear(S.ell(.1), null, .15, .2, 0); }
  const eyes = [-1, 1].map(s => { const e = eye(.075, .055, '#3a2320'); at(e, s * .115, type === 'frog' ? .2 : .04, type === 'frog' ? .06 : .215); h.add(e); return e; });
  if (type === 'chick') h.add(at(cut(S.poly([[-.06, .03], [.06, .03], [0, -.07]]), .06, '#ff9a2e'), 0, -.05, .23));
  else if (type === 'ele') h.add(at(cut(S.rr(.09, .22, .04), .08, col), 0, -.11, .24));
  else h.add(at(cut(S.ell(.035, .025), .03, '#7a1f2b'), 0, -.03, .22));
  for (const s of [-1, 1]) h.add(at(cut(S.ell(.04, .03), .02, '#ff8fb0'), s * .19, -.06, .205));
  const mouth = mouths(.34); at(mouth, 0, type === 'ele' || type === 'chick' ? -.15 : -.1, .215); h.add(mouth);
  const arms = [-1, 1].map(s => { const a = grp(at(cut(S.ell(.06, .11), .08, col), 0, -.07, 0)); a.position.set(s * .19, .3, .05); b.add(a); return a; });
  for (const s of [-1, 1]) b.add(at(cut(S.ell(.08, .055), .16, col), s * .1, .03, .08));
  g.userData = { body: b, head: h, eyes, mouth, arms }; face(g, { mouth: 'open' }); return g;
}
