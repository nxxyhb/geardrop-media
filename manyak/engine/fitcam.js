// node fitcam.js scene.html shotIndex  -> 머리가 모두 x 50..490 안(또는 완전히 밖)이 되는 look 회전·fov 탐색
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const path = require('path');
const sub=(a,b)=>a.map((x,i)=>x-b[i]), cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]], dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2], nrm=a=>{const l=Math.hypot(...a);return a.map(x=>x/l)};
function proj(cam, p) { const f=nrm(sub(cam.look,cam.pos)), r=nrm(cross(f,[0,1,0])), u=cross(r,f); const d=sub(p,cam.pos); const z=dot(d,f); if(z<0.05) return null; const t=Math.tan(cam.fov*Math.PI/360); return [ (dot(d,r)/z/(t*0.5625)*0.5+0.5)*540, (0.5-dot(d,u)/z/t*0.5)*960, z]; }
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.resolve(process.argv[2]));
  const si = +process.argv[3]; const REQ = (process.argv[4] || '').split(','); const T0 = await p.evaluate(() => window.SHOT_T0); const dur = await p.evaluate(() => window.DURATION);
  const a = T0[si], e = si + 1 < T0.length ? T0[si + 1] : dur; const samples = [];
  for (let t = a; t < e - 1e-6; t += 0.1) samples.push(await p.evaluate((t) => { window.renderAt(t); return { t, h: window.__act.h3, cam: window.__act.cam, tgt: window.shotCam(window.SHOT_T0.length ? 0 : 0, t) }; }, t));
  const base = await p.evaluate(([si, t]) => window.shotCam(si, t), [si, a]);
  const res = [];
  for (let fov = base.fov - 8; fov <= base.fov + 26; fov += 2) for (let dy = -30; dy <= 30; dy += 2) for (let dp = -8; dp <= 8; dp += 4) {
    let ok = true, worst = 0;
    for (const s of samples) {
      const c0 = s.cam; const f = sub(c0.look, c0.pos); const ang = dy * Math.PI / 180; const fr = [f[0] * Math.cos(ang) + f[2] * Math.sin(ang), f[1] + Math.hypot(f[0], f[2]) * Math.tan(dp * Math.PI / 180), -f[0] * Math.sin(ang) + f[2] * Math.cos(ang)];
      const cam = { pos: c0.pos, look: c0.pos.map((v, k) => v + fr[k]), fov };
      for (const h of s.h) { const c = proj(cam, h.p), tp = proj(cam, [h.p[0], h.p[1] + h.r, h.p[2]]); if (!c || !tp) continue; const R = Math.hypot(tp[0] - c[0], tp[1] - c[1]) * 1.02; if (R < 14) continue;
        const L = c[0] - R, Rr = c[0] + R; const out = Rr < 0 || L > 540 || c[1] + R < 0 || c[1] - R > 960; if (out && REQ.includes(h.who)) { ok = false; break; } if (out) continue; if (L < 50 || Rr > 490) { ok = false; worst = Math.max(worst, Math.max(50 - L, Rr - 490)); } }
      if (!ok) break;
    }
    if (ok) res.push({ fov, dy, dp, score: Math.abs(fov - base.fov) * 1 + Math.abs(dy) * 0.5 + Math.abs(dp) * 0.5 });
  }
  res.sort((x, y) => x.score - y.score);
  console.log('shot', si, a, e, 'base fov', base.fov, 'best', JSON.stringify(res.slice(0, 4)));
  await b.close();
})();
