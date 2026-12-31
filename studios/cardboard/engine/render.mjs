// node render.mjs <timeline.json> <out.mp4> [--workers 2] | node render.mjs <timeline.json> <folder> --stills 0.5,3
import { chromium } from 'playwright-core'; import { build } from 'esbuild'; import fs from 'fs'; import path from 'path'; import { spawn, spawnSync } from 'child_process'; import { fileURLToPath, pathToFileURL } from 'url';
const here = path.dirname(fileURLToPath(import.meta.url)), [tl, out, ...rest] = process.argv.slice(2), opt = n => { const i = rest.indexOf('--' + n); return i < 0 ? null : rest[i + 1]; };
const E = JSON.parse(fs.readFileSync(tl, 'utf8')), FF = process.env.FFMPEG || 'ffmpeg', tmp = path.join(path.dirname(path.resolve(tl)), 'render'); fs.mkdirSync(tmp, { recursive: true });
const js = (await build({ entryPoints: [path.join(here, 'player.js')], bundle: true, write: false, logLevel: 'error' })).outputFiles[0].text, font = fs.readFileSync(path.join(here, 'node_modules/@fontsource/chango/files/chango-latin-400-normal.woff2')).toString('base64');
const page0 = path.join(tmp, 'page.html'); fs.writeFileSync(page0, `<!doctype html><meta charset=utf-8><style>@font-face{font-family:Chango;src:url(data:font/woff2;base64,${font})}body{margin:0}</style><canvas id=o width=1080 height=1920></canvas><script>window.EPISODE=${JSON.stringify(E).replace(/</g, '\\u003c')}</script><script>${js.replace(/<\/script/g, '<\\/script')}</script>`);
const gpu = process.platform === 'win32' && process.env.RENDER_CPU !== '1' ? ['--use-angle=d3d11', '--ignore-gpu-blocklist'] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'];
const br = await chromium.launch({ ...(process.env.CHROME ? { executablePath: process.env.CHROME } : { channel: 'chrome' }), args: gpu });
async function open() { const p = await br.newPage(); p.on('pageerror', e => { console.error('PAGE ERROR', e.message); process.exit(1); }); await p.goto(pathToFileURL(page0).href); const g = await p.evaluate(() => window.ready); return [p, g]; }
const total = Math.round(E.duration * E.fps);
if (opt('stills')) { fs.mkdirSync(out, { recursive: true }); const [p] = await open(); for (const t of opt('stills').split(',')) fs.writeFileSync(path.join(out, `${t}.jpg`), Buffer.from(await p.evaluate(i => window.renderFrame(i), Math.round(+t * E.fps)), 'base64')); }
else {
  const n = +(opt('workers') || 2), t0 = Date.now(); let done = 0; const parts = [...Array(n)].map((_, i) => [Math.round(total * i / n), Math.round(total * (i + 1) / n), path.join(tmp, `part${i}.mp4`)]);
  await Promise.all(parts.map(async ([a, b, f], w) => { const [p, g] = await open(); if (!w) console.log('Graphics:', g);
    const ff = spawn(FF, ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(E.fps), '-c:v', 'mjpeg', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,fps=30,format=yuv420p', '-c:v', 'libx264', '-crf', '22', '-preset', 'medium', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-video_track_timescale', '15360', f], { stdio: ['pipe', 1, 2] }); const closed = new Promise((r, j) => ff.on('close', c => c ? j(Error('ffmpeg exit ' + c)) : r()));
    for (let i = a; i < b; i++) { if (!ff.stdin.write(Buffer.from(await p.evaluate(i => window.renderFrame(i), i), 'base64'))) await new Promise(r => ff.stdin.once('drain', r)); if (++done % 45 === 0) console.log(`frame ${done}/${total}, ${((Date.now() - t0) / done / 1000).toFixed(2)} s each`); } ff.stdin.end(); await closed; }));
  const list = path.join(tmp, 'list.txt'); fs.writeFileSync(list, parts.map(p => `file '${p[2].replace(/\\/g, '/')}'`).join('\n')); const r = spawnSync(FF, ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', out], { stdio: 'inherit' }); if (r.status) process.exit(1);
}
await br.close(); process.exit(0);
