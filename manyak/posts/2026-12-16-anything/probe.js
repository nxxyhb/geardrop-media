// node probe.js scene.html t1 t2 ... -> heads (CSS px) per time
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 540, height: 960 } });
  p.on('pageerror', e => console.error('[pageerror]', e.message));
  await p.goto('file://' + path.resolve(process.argv[2]));
  for (const t of process.argv.slice(3)) { const r = await p.evaluate((t) => { window.renderAt(t); return window.__act.heads; }, +t); console.log(t, JSON.stringify(r.map(h => [h.who, h.x, h.y, h.R]))); }
  await b.close();
})();
