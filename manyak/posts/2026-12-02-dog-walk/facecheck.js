// node facecheck.js scene.html -> 0.1초 간격: 주인공 얼굴(눈·입 영역 원) ↔ 보이는 글자 박스 겹침, 얼굴 크롭 경계(x 50..490 CSS) 확인
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.resolve(process.argv[2])); await p.evaluate(() => document.fonts.ready);
  const dur = await p.evaluate(() => window.DURATION); let bad = 0, n = 0;
  for (let i = 0; i <= Math.round(dur * 10); i++) {
    const t = i / 10;
    const r = await p.evaluate((t) => { window.renderAt(t); const a = window.__act; const H = window.__headW; return { a, hud: window.hudCheck(), card: (() => { const e = document.getElementById('end'); const op = parseFloat(getComputedStyle(document.getElementById('endRow')).opacity); if (op < 0.05) return null; const r = e.getBoundingClientRect(); return { top: r.top, bottom: r.bottom, left: r.left, right: r.right }; })() }; }, t); n++;
    if (!r.a.H) continue;
    const [hx, hy] = r.a.H, R = r.a.R || 70;
    const boxes = r.hud.map(e => ({ text: e.text, left: e.left, right: e.right, top: e.top, bottom: e.bottom }));
    if (r.card) boxes.push(Object.assign({ text: '[엔딩카드]' }, r.card));
    // 얼굴 핵심(눈·입) = 머리 중심 기준 아래쪽 원 반경 0.75R
    const fx = hx, fy = hy + 0.1 * R, fr = 0.75 * R;
    for (const e of boxes) {
      const cx = Math.max(e.left, Math.min(fx, e.right)), cy = Math.max(e.top, Math.min(fy, e.bottom));
      if (Math.hypot(cx - fx, cy - fy) < fr) { bad++; console.log('OVERLAP', t.toFixed(1), e.text, JSON.stringify({ hx, hy, R: Math.round(R) })); }
    }
    if (hx - 0.8 * R < 50 || hx + 0.8 * R > 490) console.log('CROP?', t.toFixed(1), JSON.stringify({ hx, hy, R: Math.round(R) }));
  }
  console.log(JSON.stringify({ frames: n, overlaps: bad }));
  await b.close();
})();
