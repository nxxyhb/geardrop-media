// node boxcheck.js scene.html [step] -> 상자 화면 잘림(x 50..490 CSS)·자막 옆 상자 눈·작은 상자 크기
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.resolve(process.argv[2])); await p.evaluate(() => document.fonts.ready);
  const step = parseFloat(process.argv[3] || '0.1'), t0 = parseFloat(process.argv[4] || '0'), dur = parseFloat(process.argv[5] || '0') || await p.evaluate(() => window.DURATION);
  let clip = 0, eye = 0, n = 0; const small = [];
  for (let t = t0; t <= dur + 1e-6; t += step) {
    const r = await p.evaluate((t) => { window.renderAt(t); const s = document.getElementById('sub'); const on = document.getElementById('subRow').style.opacity === '1' && s.textContent;
      return { a: window.__act, sub: on ? (() => { const q = s.getBoundingClientRect(); return [q.left, q.top, q.right, q.bottom]; })() : null }; }, t); n++;
    for (const bx of r.a.boxes) {
      const vis = bx.r > 0 && bx.l < 540 && bx.b > 0 && bx.t < 960;
      if (vis && t < 18.4 && (bx.l < 50 || bx.r > 490) && bx.name !== 'brown') { clip++; console.log('CLIP', t.toFixed(2), bx.name, bx.l, bx.r); }
      if (r.sub) for (const e of bx.eyes) { const [x, y] = e; const S = r.sub; if (x > S[0] - 22 && x < S[2] + 22 && y > S[1] - 14 && y < S[3] + 14) { eye++; console.log('EYE', t.toFixed(2), bx.name, x, y, S.map(Math.round)); break; } }
      if (bx.name === 'small' && t >= 16.8 && t < 18.4) small.push([+t.toFixed(2), ((bx.r - bx.l) / 540 * 100).toFixed(1) + '%', Math.round((bx.l + bx.r) / 2)]);
    }
  }
  console.log(JSON.stringify({ frames: n, clipFails: clip, eyeNearSub: eye, small: small.filter((_, i) => i % 3 === 0) }));
  await b.close();
})();
