const { chromium } = require('/opt/npm-tools/node_modules/playwright'); const path = require('path');
(async () => { const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 540, height: 960 } }); await p.goto('file://' + path.resolve(process.argv[2]));
  const out = [];
  for (let i = 0; i <= 199; i++) { const t = i / 10; const r = await p.evaluate((t) => { window.__maxReach = 0; window.renderAt(t); return window.__maxReach; }, t); if (r > 0.66) out.push(t.toFixed(1) + ':' + r.toFixed(2)); }
  console.log('어깨→손 거리 0.66m 초과(팔 늘어남):', out.length ? out.join(' ') : '없음'); await b.close(); })();
