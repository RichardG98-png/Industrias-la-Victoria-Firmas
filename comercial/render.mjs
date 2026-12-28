// node render.mjs [9x16|16x9]            -> dist/victory-premium-<formato>.mp4
// node render.mjs 9x16 --fotos 0.5,2,7.5 carpeta  -> fotogramas sueltos
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process'; import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const root = import.meta.dirname, fmt = process.argv[2] || '9x16', FPS = 30, V = process.env.V || '', N = { lanzamiento: 424, '30s': 900 }[V] || 300, WORKERS = +(process.env.WORKERS || 4);
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.jpg': 'image/jpeg', '.png': 'image/png', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { const f = path.join(root, path.normalize(decodeURIComponent(q.url.split('?')[0]))); fs.readFile(f, (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': mime[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(0, '127.0.0.1');
await new Promise(r => srv.once('listening', r));
const args = ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'];
async function open() {
  const b = await chromium.launch({ args }), p = await b.newPage(); p.on('console', m => m.type() === 'error' && console.error(m.text()));
  await p.goto(`http://127.0.0.1:${srv.address().port}/escena.html?f=${fmt}&export${process.env.V ? '&v=' + process.env.V : ''}`); await p.waitForFunction('window.ready||window.err', null, { timeout: 120000 });
  const e = await p.evaluate('window.err'); if (e) throw new Error(e); return { b, shot: async t => Buffer.from(await p.evaluate(t => window.frame(t), t), 'base64') };
}
if (process.argv[3] === '--fotos') {
  const { b, shot } = await open(), dir = process.argv[5]; fs.mkdirSync(dir, { recursive: true });
  for (const t of process.argv[4].split(',')) { const t0 = Date.now(); fs.writeFileSync(path.join(dir, `${fmt}-${t}.jpg`), await shot(+t)); console.log(t, Date.now() - t0, 'ms'); }
  await b.close();
} else {
  const outF = path.join(root, 'dist', `victory-premium-${V ? V + '-' : ''}${process.env.VISTA ? 'vista-previa-' : ''}${fmt}.mp4`);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', FPS, '-i', '-', '-i', path.join(root, V ? `dist/audio-${V}.wav` : 'dist/audio.wav'),
    '-vf', 'scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
    '-c:a', 'aac', '-b:a', '256k', '-t', String(N / FPS), '-movflags', '+faststart', outF], { stdio: ['pipe', 'inherit', 'inherit'] });
  const done = new Promise((r, j) => ff.on('close', c => c ? j(new Error('ffmpeg ' + c)) : r()));
  const buf = new Map(); let next = 0, write = 0;
  await Promise.all(Array.from({ length: WORKERS }, async () => {
    const { b, shot } = await open();
    while (next < N) { const i = next++; buf.set(i, await shot(i / FPS)); while (buf.has(write)) { ff.stdin.write(buf.get(write)); buf.delete(write++); if (write % 30 === 0) console.log(`${fmt} ${write}/${N}`); } }
    await b.close();
  }));
  ff.stdin.end(); await done; console.log('listo', outF);
}
srv.close(); process.exit(0);
