const { chromium } = require('/opt/npm-tools/node_modules/playwright'); const path=require('path');
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await b.newPage({viewport:{width:540,height:960}});await p.goto('file://'+path.resolve('scene.html'));
const r=await p.evaluate(()=>{const o={};
 window.renderAt(2.6); const a=proj([0.75-0.43,0.7,-0.42]), c=proj([0.75+0.44,0.7,-0.62]); o.sneaker_2_6=[a[0],c[0], ((c[0]-a[0])/540*100).toFixed(1)+'%'];
 window.renderAt(17.3); const s1=proj([1.5-0.18,0.13,-2.15]), s2=proj([1.5+0.18,0.13,-2.15]); o.small_17_3=[s1,s2,((s2[0]-s1[0])/540*100).toFixed(1)+'%'];
 window.renderAt(11.0); o.big_11=[proj([0.6-0.57,0.5,1.0]),proj([0.6+0.57,0.5,1.0])];
 return o;}); console.log(JSON.stringify(r)); await b.close();})();
