// node devcheck.js scene.html -> 0.1초 간격: 폰·스피커·청소기 눈 중심이 화면에 보일 때 crop=880:1920:100:0 (CSS x 50..490) 안인지
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.resolve(process.argv[2]));
  const dur = await p.evaluate(() => window.DURATION); let bad = 0, n = 0;
  for (let i = 0; i <= Math.round(dur * 10); i++) {
    const t = i / 10;
    const a = await p.evaluate((t) => { window.renderAt(t); return window.__act; }, t); n++;
    const pts = Object.assign({ phone: a.phone }, a.dev || {});
    for (const k in pts) { const q = pts[k]; if (!q || q[2] <= 0) continue;
      const vis = q[1] > 0 && q[1] < 960 && q[0] > -60 && q[0] < 600;
      if (vis && (q[0] < 70 || q[0] > 470)) { bad++; console.log('EDGE', t.toFixed(1), k, q[0], q[1]); } }
  }
  console.log(JSON.stringify({ frames: n, edge: bad }));
  await b.close();
})();
