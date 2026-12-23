// node clockcheck.js scene.html [t0 t1] -> 0.1초 간격: 벽시계 문자판(원) ↔ 보이는 글자 박스·엔딩 카드 겹침 (video #1 반려 5번)
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.resolve(process.argv[2])); await p.evaluate(() => document.fonts.ready);
  const dur = await p.evaluate(() => window.DURATION);
  const t0 = parseFloat(process.argv[3] || 0), t1 = parseFloat(process.argv[4] || dur);
  let bad = 0, n = 0;
  for (let t = t0; t <= t1 + 1e-6; t += 0.1) {
    const r = await p.evaluate((t) => { window.renderAt(t); const boxes = window.hudCheck().map(e => ({ text: e.text, left: e.left, right: e.right, top: e.top, bottom: e.bottom }));
      const op = parseFloat(getComputedStyle(document.getElementById('endRow')).opacity); if (op > 0.05) { const q = document.getElementById('end').getBoundingClientRect(); boxes.push({ text: '[엔딩카드]', left: q.left, right: q.right, top: q.top, bottom: q.bottom }); }
      return { w: window.__act.wallClock, R: window.__act.wallR, boxes }; }, t); n++;
    const [x, y, wz] = r.w; if (wz <= 0) continue;
    for (const e of r.boxes) { const cx = Math.max(e.left, Math.min(x, e.right)), cy = Math.max(e.top, Math.min(y, e.bottom)); if (Math.hypot(cx - x, cy - y) < r.R * 0.95) { bad++; console.log('CLOCK-OVERLAP', t.toFixed(1), e.text.slice(0, 12), 'clock', x, y, 'R', r.R, 'box', Math.round(e.top), Math.round(e.bottom)); } }
  }
  console.log(JSON.stringify({ frames: n, overlaps: bad }));
  await b.close();
})();
