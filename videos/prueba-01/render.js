// Renderiza escena.html cuadro por cuadro y arma el MP4 con ffmpeg.
// Uso: node render.js [fps] [solo_cuadros_en_segundos,...]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

const FPS = Number(process.argv[2] || 60);
const muestras = process.argv[3] ? process.argv[3].split(',').map(Number) : null;
const dir = __dirname;
const salida = path.join(dir, 'salida');
fs.mkdirSync(salida, { recursive: true });

(async () => {
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(dir, 'escena.html'));
  await page.evaluate(() => Promise.all([...document.images].map(i => i.decode().catch(() => {}))));
  await page.evaluate(() => document.fonts.ready);
  const dur = await page.evaluate(() => window.DURACION);

  if (muestras) {
    for (const t of muestras) {
      await page.evaluate(t => seek(t), t);
      await page.screenshot({ path: path.join(salida, `muestra-${t.toFixed(2)}.jpg`), type: 'jpeg', quality: 85 });
    }
    await browser.close();
    return;
  }

  const total = Math.round(dur * FPS);
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
    path.join(salida, 'video-sin-audio.mp4')], { stdio: ['pipe', 'inherit', 'inherit'] });

  const t0 = Date.now();
  for (let f = 0; f < total; f++) {
    await page.evaluate(t => seek(t), f / FPS);
    const buf = await page.screenshot({ type: 'jpeg', quality: 95 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 120 === 0) console.log(`cuadro ${f}/${total} (${((Date.now() - t0) / 1000).toFixed(0)} s)`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
  console.log('listo', total, 'cuadros en', ((Date.now() - t0) / 1000).toFixed(0), 's');
})();
