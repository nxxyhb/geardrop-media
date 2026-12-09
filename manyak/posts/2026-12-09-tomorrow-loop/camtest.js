const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.resolve(process.argv[2]));
  const t = parseFloat(process.argv[3]);
  for (const c of JSON.parse(process.argv[4])) { const r = await p.evaluate(([t, c]) => { window.CAM_OVERRIDE = { pos: c[0], look: c[1], fov: c[2] }; window.renderAt(t); return window.__act; }, [t, c]); console.log(JSON.stringify(c), JSON.stringify(r)); }
  await b.close();
})();
