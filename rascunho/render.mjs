// Renderizador do rascunho (Three.js -> quadros -> MP4 com FFmpeg).
// Uso: node rascunho/render.mjs teste
//      node rascunho/render.mjs cena01
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright-core';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';

const TARGETS = {
  teste: {
    page: '/rascunho/teste.html',
    frames: path.join(ROOT, 'rascunho', 'frames-teste'),
    out: path.join(ROOT, 'saida', 'teste-5s.mp4'),
    w: 1280, h: 720, fps: 24,
  },
  cena01: {
    page: '/cena01/animatic.html',
    frames: path.join(ROOT, 'rascunho', 'frames-cena01'),
    out: path.join(ROOT, 'saida', 'cena01-animatic.mp4'),
    w: 1280, h: 720, fps: 24,
  },
};

const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8', '.json': 'application/json',
  '.css': 'text/css', '.png': 'image/png', '.jpg': 'image/jpeg', '.wasm': 'application/wasm',
};

function startServer() {
  return new Promise((resolve) => {
    const srv = http.createServer((req, res) => {
      const urlPath = decodeURIComponent(req.url.split('?')[0]);
      const file = path.join(ROOT, urlPath === '/' ? 'index.html' : urlPath);
      if (!file.startsWith(ROOT) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) {
        res.writeHead(404); res.end('not found'); return;
      }
      res.writeHead(200, { 'Content-Type': MIME[path.extname(file).toLowerCase()] || 'application/octet-stream' });
      fs.createReadStream(file).pipe(res);
    });
    srv.listen(0, '127.0.0.1', () => resolve(srv));
  });
}

const name = process.argv[2] || 'teste';
const cfg = TARGETS[name];
if (!cfg) { console.error('Alvo desconhecido:', name); process.exit(1); }

const srv = await startServer();
const port = srv.address().port;
fs.rmSync(cfg.frames, { recursive: true, force: true });
fs.mkdirSync(cfg.frames, { recursive: true });
fs.mkdirSync(path.dirname(cfg.out), { recursive: true });

const browser = await chromium.launch({
  executablePath: EDGE,
  headless: true,
  args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--disable-gpu-sandbox', '--hide-scrollbars'],
});
const page = await browser.newPage({ viewport: { width: cfg.w, height: cfg.h }, deviceScaleFactor: 1 });
page.on('console', (m) => { if (m.type() === 'error') console.error('[pagina]', m.text()); });
page.on('pageerror', (e) => console.error('[pagina]', e.message));
await page.goto(`http://127.0.0.1:${port}${cfg.page}?w=${cfg.w}&h=${cfg.h}&fps=${cfg.fps}&capture=1`);
await page.waitForFunction('window.__ready === true', null, { timeout: 60000 });

const info = await page.evaluate(() => ({ duration: window.__duration, fps: window.__fps }));
const total = Math.round(info.duration * info.fps);
console.log(`[${name}] ${info.duration}s @ ${info.fps}fps = ${total} quadros (${cfg.w}x${cfg.h})`);

const t0 = Date.now();
for (let i = 0; i < total; i++) {
  const t = i / info.fps;
  const dataUrl = await page.evaluate((tt) => {
    window.__renderAt(tt);
    return document.querySelector('canvas').toDataURL('image/jpeg', 0.93);
  }, t);
  const buf = Buffer.from(dataUrl.split(',')[1], 'base64');
  fs.writeFileSync(path.join(cfg.frames, `frame_${String(i).padStart(5, '0')}.jpg`), buf);
  if (i % 24 === 0) process.stdout.write(`  quadro ${i}/${total}\r`);
}
await browser.close();
srv.close();
console.log(`\n[${name}] quadros gravados em ${((Date.now() - t0) / 1000).toFixed(1)}s`);

const ff = spawnSync('ffmpeg', [
  '-y', '-hide_banner', '-loglevel', 'error',
  '-framerate', String(info.fps),
  '-i', path.join(cfg.frames, 'frame_%05d.jpg'),
  '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
  '-movflags', '+faststart', cfg.out,
], { stdio: 'inherit' });
if (ff.status !== 0) { console.error('ffmpeg falhou'); process.exit(1); }
console.log(`[${name}] video pronto: ${path.relative(ROOT, cfg.out)}`);
