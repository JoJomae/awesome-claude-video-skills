// Renders each rig in a neutral pose (for rig-vs-sheet comparison sheets). usage: node compare.js <buildDir> <outDir>
const { chromium } = require('playwright'); const path = require('path'), fs = require('fs');
const [buildDir, outDir] = process.argv.slice(2);
(async () => { fs.mkdirSync(outDir, { recursive: true });
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 900, height: 700 } });
  p.on('pageerror', e => { console.error('PAGE ERROR', e.message); process.exitCode = 1; });
  await p.goto('file://' + path.resolve(buildDir, 'compare.html'));
  for (const n of ['glassback', 'mother', 'widow', 'stag']) { await p.evaluate(n => frame(n, 1.0), n); await p.screenshot({ path: path.join(outDir, `rig_${n}.png`) }); }
  await b.close(); })();
