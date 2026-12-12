// Revisión antes de publicar: enlaces, ALT, contraste, móvil, formulario y peso.
// Uso: (cd .. && python3 -m http.server 8765) &  luego  node tools/revisar.js
const { chromium, devices } = require('playwright');
const BASE = 'http://localhost:8765/Cielo-Verde/';
const PAGINAS = ['', 'privacidad.html', 'terminos.html'];

function lum([r, g, b]) {
  const f = c => { c /= 255; return c <= .03928 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4; };
  return .2126 * f(r) + .7152 * f(g) + .0722 * f(b);
}
const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m); return (x + .05) / (y + .05); };

(async () => {
  const b = await chromium.launch();
  const problemas = [];
  for (const pag of PAGINAS) {
    for (const lang of ['es', 'en']) {
      const ctx = await b.newContext({ viewport: { width: 1280, height: 900 } });
      const p = await ctx.newPage();
      const errores = [];
      p.on('pageerror', e => errores.push(e.message));
      const fallos = [];
      p.on('response', r => { if (r.status() >= 400) fallos.push(r.status() + ' ' + r.url()); });
      await p.goto(BASE + pag, { waitUntil: 'networkidle' });
      await p.evaluate(l => document.querySelector(`.idioma button[data-lang=${l}]`).click(), lang);
      // abrir todas las categorías para revisar todo
      await p.evaluate(() => document.querySelectorAll('.lista').forEach(l => l.hidden = false));
      await p.evaluate(() => document.querySelectorAll('img[loading=lazy]').forEach(i => i.loading = 'eager'));
      await p.waitForLoadState('networkidle');
      const r = await p.evaluate(() => {
        const out = { sinAlt: [], anclas: [], enlaces: [], textos: [] };
        document.querySelectorAll('img').forEach(i => { if (!i.hasAttribute('alt')) out.sinAlt.push(i.src); if (i.complete && !i.naturalWidth) out.sinAlt.push('ROTA ' + i.src); });
        document.querySelectorAll('a[href^="#"]').forEach(a => { const id = a.getAttribute('href').slice(1); if (id && !document.getElementById(id)) out.anclas.push(id); });
        document.querySelectorAll('a[href]').forEach(a => out.enlaces.push(a.href));
        const bg = el => { while (el) { const c = getComputedStyle(el).backgroundColor; const m = c.match(/[\d.]+/g); if (m && (m.length < 4 || +m[3] > .5)) return m.slice(0, 3).map(Number); el = el.parentElement; } return [255, 255, 255]; };
        const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
        let n; while (n = walker.nextNode()) {
          const el = n.parentElement; if (!n.textContent.trim() || !el.offsetParent && getComputedStyle(el).position !== 'fixed') continue;
          if (el.closest('.foto,.hp,svg')) continue;
          const cs = getComputedStyle(el);
          out.textos.push({ t: n.textContent.trim().slice(0, 30), c: cs.color.match(/[\d.]+/g).slice(0, 3).map(Number), b: bg(el), s: parseFloat(cs.fontSize), w: +cs.fontWeight });
        }
        return out;
      });
      for (const x of r.textos) {
        const k = ratio(x.c, x.b); const grande = x.s >= 24 || (x.s >= 18.66 && x.w >= 700);
        if (k < (grande ? 3 : 4.5)) problemas.push(`${pag || 'inicio'} contraste ${k.toFixed(2)} "${x.t}"`);
      }
      r.sinAlt.forEach(s => problemas.push(`${pag || 'inicio'} imagen: ${s}`));
      r.anclas.forEach(s => problemas.push(`${pag || 'inicio'} ancla rota #${s}`));
      for (const u of new Set(r.enlaces)) if (u.startsWith(BASE)) { const res = await ctx.request.get(u.split('#')[0]); if (res.status() >= 400) problemas.push(`${pag || 'inicio'} enlace roto ${u}`); }
      fallos.forEach(f => problemas.push(`${pag || 'inicio'} recurso ${f}`));
      errores.forEach(e => problemas.push(`${pag || 'inicio'} error JS ${e}`));
      if (lang === 'es') console.log(pag || 'inicio', '— enlaces externos:', [...new Set(r.enlaces.filter(u => !u.startsWith(BASE)).map(u => u.split('?')[0]))].join(' '));
      await ctx.close();
    }
  }
  // Móvil: sin desbordes a 320 px y en iPhone
  for (const vp of [{ width: 320, height: 640 }, devices['iPhone 13'].viewport]) {
    const p = await b.newPage({ viewport: vp });
    for (const pag of PAGINAS) {
      await p.goto(BASE + pag);
      await p.evaluate(() => document.querySelectorAll('.lista').forEach(l => l.hidden = false));
      const [cw, sw] = await p.evaluate(() => [document.documentElement.clientWidth, document.documentElement.scrollWidth]);
      if (sw > cw) problemas.push(`${pag || 'inicio'} se desborda a ${vp.width}px (${sw}px)`);
    }
    await p.close();
  }
  // 404
  const p4 = await b.newPage(); const r4 = await p4.goto(BASE + 'no-existe.html');
  console.log('404 servida:', r4.status(), await p4.title());
  // Formulario
  const pf = await b.newPage();
  await pf.goto(BASE);
  await pf.waitForTimeout(3200);
  await pf.click('#pedido button[type=submit]');
  const errs = await pf.$$eval('.pedido .error', e => e.map(x => x.textContent).filter(Boolean));
  console.log('Formulario vacío -> errores:', errs);
  await pf.fill('#f-nombre', 'Ana'); await pf.selectOption('#f-zona', 'Hermosa');
  await pf.fill('#f-direccion', 'Frente al súper'); await pf.fill('#f-productos', '2 lechugas romanas');
  await pf.click('#pedido button[type=submit]');
  console.log('Formulario lleno -> enlace:', decodeURIComponent(await pf.getAttribute('#f-enviar', 'href')));
  await pf.goto(BASE); await pf.fill('#f-web', 'spam'); await pf.waitForTimeout(3200);
  await pf.fill('#f-nombre', 'Bot'); await pf.selectOption('#f-zona', 'Hermosa'); await pf.fill('#f-direccion', 'xxxx'); await pf.fill('#f-productos', 'xxx');
  await pf.click('#pedido button[type=submit]');
  console.log('Robot (campo trampa) -> bloqueado:', await pf.$eval('#f-listo', e => e.hidden));
  // Peso de la carga inicial
  const pv = await b.newPage(); let bytes = 0, n = 0;
  pv.on('response', async r => { try { bytes += (await r.body()).length; n++; } catch (e) {} });
  const t0 = Date.now(); await pv.goto(BASE, { waitUntil: 'load' }); const t = Date.now() - t0;
  await pv.waitForLoadState('networkidle');
  console.log(`Carga inicial: ${n} archivos, ${(bytes / 1024).toFixed(0)} KB, ${t} ms (local)`);
  console.log(problemas.length ? 'PROBLEMAS:\n' + [...new Set(problemas)].join('\n') : 'Sin problemas.');
  await b.close();
})();
