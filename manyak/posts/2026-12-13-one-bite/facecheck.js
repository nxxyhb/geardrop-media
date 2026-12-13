// node facecheck.js scene.html -> 0.1초 간격: 두 사람 얼굴(눈·입 영역 원) ↔ 보이는 글자 박스 겹침, 얼굴 크롭 경계(x 50..490 CSS)
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.resolve(process.argv[2])); await p.evaluate(() => document.fonts.ready);
  const dur = await p.evaluate(() => window.DURATION); let bad = 0, crop = 0, n = 0;
  for (let i = 0; i <= Math.round(dur * 10); i++) {
    const t = i / 10;
    const r = await p.evaluate((t) => { window.renderAt(t); return { heads: window.__act.heads, hud: window.hudCheck(), card: (() => { const op = parseFloat(getComputedStyle(document.getElementById('endRow')).opacity); if (op < 0.05) return null; const r = document.getElementById('end').getBoundingClientRect(); return { top: r.top, bottom: r.bottom, left: r.left, right: r.right }; })() }; }, t); n++;
    const boxes = r.hud.map(e => ({ text: e.text, left: e.left, right: e.right, top: e.top, bottom: e.bottom }));
    if (r.card) boxes.push(Object.assign({ text: '[엔딩카드]' }, r.card));
    for (const h of r.heads) {
      if (h.R < 14) continue;
      const fx = h.x, fy = h.y + 0.1 * h.R, fr = 0.75 * h.R;
      for (const e of boxes) {
        const cx = Math.max(e.left, Math.min(fx, e.right)), cy = Math.max(e.top, Math.min(fy, e.bottom));
        if (Math.hypot(cx - fx, cy - fy) < fr) { bad++; console.log('OVERLAP', t.toFixed(1), h.who, e.text, JSON.stringify(h)); }
      }
      if (h.y - h.R < 960 && h.y + h.R > 0 && h.x + h.R > 0 && h.x - h.R < 540 && (h.x - 1.02 * h.R < 50 || h.x + 1.02 * h.R > 490)) { crop++; console.log('CROP?', t.toFixed(1), JSON.stringify(h)); }
    }
  }
  console.log(JSON.stringify({ frames: n, overlaps: bad, crop }));
  await b.close();
})();
