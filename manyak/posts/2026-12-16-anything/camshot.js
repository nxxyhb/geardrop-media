// node camshot.js scene.html t outdir '[[pos,look,fov],...]'  — 카메라 후보별 정지 프레임
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const path = require('path'); const fs = require('fs');
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 540, height: 960 } });
  await p.goto('file://' + path.resolve(process.argv[2]));
  const t = +process.argv[3], dir = process.argv[4]; fs.mkdirSync(dir, { recursive: true });
  const cams = JSON.parse(process.argv[5]);
  for (let i = 0; i < cams.length; i++) {
    const c = cams[i];
    await p.evaluate(([t, c]) => { window.CAM_OVERRIDE = { pos: c[0], look: c[1], fov: c[2] }; window.renderAt(t); }, [t, c]);
    await (await p.$('#stage')).screenshot({ path: path.join(dir, `f_${i}.jpg`), type: 'jpeg', quality: 80 });
  }
  await b.close();
})();
