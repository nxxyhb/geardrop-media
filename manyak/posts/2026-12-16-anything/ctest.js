const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 540, height: 960 } });
  await p.goto('file://' + path.resolve(process.argv[2]));
  const t = +process.argv[3];
  for (const c of JSON.parse(process.argv[4])) {
    const r = await p.evaluate(([t, c]) => { window.OME = c.me; window.CAM_OVERRIDE = c.cam ? { pos: c.cam[0], look: c.cam[1], fov: c.cam[2] } : null; window.renderAt(t); return { h: window.__act.heads.map(h => [h.who, h.x, h.y, h.R]), pts: (c.pts || []).map(q => window.proj(q).slice(0, 2)) }; }, [t, c]);
    console.log(JSON.stringify(c), '=>', JSON.stringify(r));
  }
  await b.close();
})();
