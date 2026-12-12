// Renderiza las ilustraciones a PNG y arma una hoja de contacto para revisarlas.
// Uso: node tools/hoja_contacto.js
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const dir = path.join(__dirname, '..', 'img', 'productos');
(async () => {
  const files = fs.readdirSync(dir).filter(f => f.endsWith('.svg')).sort();
  const cells = files.map(f => `<figure><img src="file://${dir}/${f}"><figcaption>${f.replace('.svg','')}</figcaption></figure>`).join('');
  const html = `<style>body{margin:0;font:14px Arial;display:grid;grid-template-columns:repeat(9,200px);gap:4px;background:#ddd;padding:4px}
  figure{margin:0;background:#fff}img{width:200px;height:200px;display:block}figcaption{text-align:center;padding:2px}</style>${cells}`;
  fs.writeFileSync('/tmp/claude-0/s/077848900420/scratchpad/hoja.html', html);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 9*204+8, height: 800 } });
  await p.goto('file:///tmp/claude-0/s/077848900420/scratchpad/hoja.html');
  await p.waitForTimeout(1500);
  await p.screenshot({ path: path.join(__dirname, '..', 'capturas', 'ilustraciones.png'), fullPage: true });
  await b.close();
})();
