// The studio: camera, lamps and film. Each picture is the average of many exposures with the lamp, the lens and the sky light
// in slightly different places. That gives real soft shadows, real contact shadows and real lens blur, as in a photo of a small set.
import { THREE, TAU, rng, lerp } from './0_shapes.js';
const { sin, cos, PI, sqrt, abs } = Math;
export const W = 1080, H = 1920;
export const R = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true }); R.setPixelRatio(1); R.setSize(W, H, false); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap;
export const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(28, W / H, .3, 90);
const lamp = (size, box) => { const l = new THREE.DirectionalLight(); l.castShadow = true; l.shadow.mapSize.set(size, size); l.shadow.bias = -.0005; l.shadow.normalBias = .022; l.shadow.radius = 2.2; Object.assign(l.shadow.camera, { left: -box, right: box, top: box, bottom: -box, near: 1, far: 46 }); scene.add(l, l.target); return l; };
const key = lamp(2048, 7.5), dome = lamp(1024, 8.5), amb = new THREE.HemisphereLight(); scene.add(amb);
export const glows = [0, 1, 2].map(() => { const p = new THREE.PointLight('#ffb45a', 0, 9, 1.7); scene.add(p); return p; });
/* name: main lamp [direction, colour, strength, size], sky light [colour, strength], bounce [sky, floor, strength], backdrop tint */
export const LIGHTS = {
  day: { key: [[-5, 8, 7], '#fff0d6', 2.5, 1.3], dome: ['#dbe9ff', 1.5], amb: ['#eaf3ff', '#e0b892', .5] },
  morning: { key: [[-8, 4.6, 6], '#ffdcaa', 2.7, 1.1], dome: ['#ffe6d2', 1.35], amb: ['#ffeedd', '#e8b48c', .5] },
  room: { key: [[-4.5, 8, 8], '#fff0da', 2.5, 1.7], dome: ['#fbf3ea', 1.6], amb: ['#fdf7ef', '#e6c6a2', .8] },
  evening: { key: [[6, 4.6, 7], '#ffc58c', 2.4, 1.4], dome: ['#dcc4de', 1.2], amb: ['#f5d6c6', '#b0849a', .55] },
  night: { key: [[-2.5, 6.5, 8], '#c3cdfb', 1.75, 1.5], dome: ['#8f9ce0', 1.05], amb: ['#a3a8e2', '#8a6a86', .75] },
  party: { key: [[-4, 8, 8], '#ffe2b8', 2.6, 1.7], dome: ['#ffd3e6', 1.5], amb: ['#fff0f4', '#f0bd8a', .6] },
  space: { key: [[-6, 7, 6], '#fff1dc', 2.4, 1.1], dome: ['#b7a6ff', 1.15], amb: ['#cabdff', '#7d6bc4', .5] },
  sea: { key: [[-2.5, 10, 5], '#fffdf0', 2.9, 2], dome: ['#b5ebf2', 1.7], amb: ['#d6f6f6', '#8cc0c4', .8] },
  storm: { key: [[-4, 9, 6], '#d5dff0', 1.5, 2], dome: ['#a9bad6', 1.25], amb: ['#bccae0', '#7c8296', .5] },
  magic: { key: [[-5, 6.5, 7], '#ffd9f2', 2.1, 1.3], dome: ['#b9b2ff', 1.3], amb: ['#e0d0ff', '#8f78c8', .55] },
};
let L = LIGHTS.day;
const kdir = new THREE.Vector3();
export function light(name, aim = [0, 0], az = 0) { L = LIGHTS[name] ?? LIGHTS.day; key.color.set(L.key[1]); dome.color.set(L.dome[0]); amb.color.set(L.amb[0]); amb.groundColor.set(L.amb[1]); amb.intensity = L.amb[2] * 1.15; for (const l of [key, dome]) { l.target.position.set(aim[0], 1, aim[1]); l.target.updateMatrixWorld(); } glows.forEach(g => g.intensity = 0); kdir.set(...L.key[0]); kdir.x *= .62; kdir.z += 1.5; kdir.applyAxisAngle(new THREE.Vector3(0, 1, 0), az * .5); return L; }

/* ---------- film ---------- */
const F = THREE.HalfFloatType, one = new THREE.WebGLRenderTarget(W, H, { type: F }), sum = new THREE.WebGLRenderTarget(W, H, { type: THREE.FloatType, depthBuffer: false });
const VS = 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), qs = new THREE.Scene(), qc = new THREE.Camera(); quad.frustumCulled = false; qs.add(quad);
const addM = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, uniforms: { T: { value: one.texture }, k: { value: 1 } }, vertexShader: VS, fragmentShader: 'varying vec2 u;uniform sampler2D T;uniform float k;void main(){gl_FragColor=vec4(min(texture2D(T,u).rgb,vec3(6.))*k,1.);}' });
const outM = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { T: { value: sum.texture }, ex: { value: 1 }, sd: { value: 0 } }, vertexShader: VS, fragmentShader: `varying vec2 u;uniform sampler2D T;uniform float ex,sd;
void main(){vec3 s=texture2D(T,u).rgb*ex;float l=dot(s,vec3(.3,.6,.1));s=max(mix(vec3(l),s,1.25),0.);s=mix(s,.62+.38*(1.-exp(-(s-.62)/.38)),step(.62,s));
vec2 v=u-.5;s*=1.-dot(v,v)*.3;s=mix(s*12.92,1.055*pow(max(s,1e-5),vec3(1./2.4))-.055,step(.0031308,s));s=mix(s,s*s*(3.-2.*s),.16);s+=(fract(sin(dot(gl_FragCoord.xy+sd,vec2(12.98,78.23)))*43758.5)-.5)*.014;gl_FragColor=vec4(s,1.);}` });
const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; }, disc = (a, b) => { const r = sqrt(a), t = b * TAU; return [cos(t) * r, sin(t) * r]; };
export let SAMPLES = 28; export const setSamples = n => SAMPLES = n;
/** Aim the camera: position, target, lens angle, distance that is sharp, lens opening. */
export function aim(p, l, fov = 28, focus, open = .07) { cam.position.set(...p); cam.up.set(0, 1, 0); cam.lookAt(...l); cam.fov = fov; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); cam.userData = { focus: focus ?? cam.position.distanceTo(new THREE.Vector3(...l)), open }; }
export function expose(seed = 0, ex = 1) {
  const n = SAMPLES, base = cam.position.clone(), P = cam.projectionMatrix.clone(), rt = new THREE.Vector3(), up = new THREE.Vector3(), bk = new THREE.Vector3(); cam.matrixWorld.extractBasis(rt, up, bk); const { focus, open } = cam.userData, kd = kdir.clone(), a = new THREE.Vector3(0, 1, 0).cross(kd).normalize(), b = kd.clone().cross(a).normalize(), tg = key.target.position;
  R.setRenderTarget(sum); R.setClearColor(0, 0); R.clear(); key.intensity = L.key[2]; dome.intensity = L.dome[1];
  for (let i = 0; i < n; i++) {
    const [kx, ky] = disc(halton(i + 1, 2), halton(i + 1, 3)), [lx, ly] = disc(halton(i + 1, 5), halton(i + 1, 7)), h = .12 + .88 * halton(i + 1, 3), az = halton(i + 1, 2) * TAU + .4, rr = sqrt(1 - h * h);
    key.position.copy(tg).addScaledVector(kd, 1.6).addScaledVector(a, kx * L.key[3]).addScaledVector(b, ky * L.key[3]); dome.position.set(tg.x + cos(az) * rr * 20, tg.y + h * 20, tg.z + (sin(az) * rr + .25) * 20);
    cam.position.copy(base).addScaledVector(rt, lx * open).addScaledVector(up, ly * open); cam.updateMatrixWorld(); cam.projectionMatrix.copy(P); const e = cam.projectionMatrix.elements; e[8] += -P.elements[0] * lx * open / focus + (halton(i + 1, 11) - .5) * 2 / W; e[9] += -P.elements[5] * ly * open / focus + (halton(i + 1, 13) - .5) * 2 / H; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
    R.setRenderTarget(one); R.setClearColor('#cfc6b8', 1); R.clear(); R.render(scene, cam); addM.uniforms.k.value = 1 / n; quad.material = addM; R.autoClear = false; R.setRenderTarget(sum); R.render(qs, qc); R.autoClear = true;
  }
  cam.position.copy(base); cam.projectionMatrix.copy(P); cam.projectionMatrixInverse.copy(P).invert(); cam.updateMatrixWorld(); outM.uniforms.ex.value = ex * 1.3; outM.uniforms.sd.value = seed * 13.7 % 900; quad.material = outM; R.setRenderTarget(null); R.render(qs, qc);
}
