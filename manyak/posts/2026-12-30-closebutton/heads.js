// node heads.js scene.html t1 t2 ... -> heads per time
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.resolve(process.argv[2]));
  for (const t of process.argv.slice(3)) { const h = await p.evaluate((t) => { window.renderAt(t); return window.__act.heads; }, +t); console.log(t, h.map(e => `${e.who}:${e.x},${e.y},R${e.R}`).join('  ')); }
  await b.close();
})();
