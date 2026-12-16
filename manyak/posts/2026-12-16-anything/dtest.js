const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader','--allow-file-access-from-files'] });
  const configs = JSON.parse(process.argv[3]);
  let i=0;
  for (const [dme, dcam] of configs) {
    const p = await b.newPage({ viewport: { width: 540, height: 960 } });
    await p.addInitScript(([a,c]) => { window.DME = a; window.DCAM = c; }, [dme, dcam]);
    await p.goto('file://' + path.resolve(process.argv[2]));
    for (const t of [9.0, 10.8]) { const r = await p.evaluate((t) => { window.renderAt(t); return window.__act.heads; }, t); console.log(i, t, JSON.stringify(r.map(h => [h.who, h.x, h.y, h.R])));
      await (await p.$('#stage')).screenshot({ path: `/tmp/ep/d${i}_${t}.jpg`, type:'jpeg', quality:70 }); }
    i++; await p.close();
  }
  await b.close();
})();
