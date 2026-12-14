// node hud_overlay.js <scene.html> <outdir> <t0> <t1>  -> 투명 배경 HUD PNG (30fps), 3D 캔버스 숨김
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const path = require('path'); const fs = require('fs');
(async () => {
  const [scene, dir, a, b] = process.argv.slice(2); fs.mkdirSync(dir, { recursive: true });
  const br = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--allow-file-access-from-files'] });
  const p = await br.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2 });
  await p.goto('file://' + path.resolve(scene)); await p.evaluate(() => document.fonts.ready);
  await p.waitForFunction(() => typeof window.renderAt === 'function');
  await p.addStyleTag({ content: 'html,body,#stage{background:transparent!important} #c{visibility:hidden!important} #flash{display:none!important}' });
  const st = await p.$('#stage');
  const n0 = Math.round(parseFloat(a) * 30), n1 = Math.round(parseFloat(b) * 30);
  for (let i = n0; i < n1; i++) {
    await p.evaluate((t) => window.renderAt(t), i / 30);
    await st.screenshot({ path: `${dir}/h_${String(i - n0).padStart(4, '0')}.png`, omitBackground: true });
  }
  await br.close();
})();
