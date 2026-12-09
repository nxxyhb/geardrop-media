// node probe.js scene.html t1 t2 ... -> 주인공 머리(H)·NPC(N) 화면 좌표(CSS)·머리 반경 R
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.resolve(process.argv[2])); await p.evaluate(() => document.fonts.ready);
  for (const t of process.argv.slice(3)) { const r = await p.evaluate((t) => { window.renderAt(t); return window.__act; }, parseFloat(t)); console.log(t, JSON.stringify(r)); }
  await b.close();
})();
