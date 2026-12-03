// Deterministic frame renderer (copied from AFTERFALL; adds resumable atomic frame writes): sets t on the scene graph and screenshots with headless Chromium.
// usage: node render.js <buildDir> frames <outDir> [fps] [duration] [workers]
//        node render.js <buildDir> stills <outDir> t1 t2 ...
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
const [buildDir, mode, outDir, ...rest] = process.argv.slice(2);
(async () => {
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch({ args: ['--disable-gpu', '--force-color-profile=srgb', '--renderer-process-limit=2'] });
  const mkPage = async () => {
    const p = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
    p.on('pageerror', e => console.error('PAGE ERROR', e.message));
    await p.goto('file://' + path.resolve(buildDir, 'index.html'));
    await p.waitForFunction(() => window.READY === true);
    return p;
  };
  if (mode === 'stills') {
    const p = await mkPage();
    for (const ts of rest) { const t = parseFloat(ts); await p.evaluate(t => frame(t), t); await p.screenshot({ path: path.join(outDir, `t${t.toFixed(2)}.png`) }); }
  } else {
    const fps = +(rest[0] || 30), dur = +(rest[1] || 67), workers = +(rest[2] || 2);
    const N = Math.round(fps * dur); let next = 0, done = 0; const t0 = Date.now();
    const work = async () => {
      const p = await mkPage();
      while (true) {
        const i = next++; if (i >= N) break;
        const fp = path.join(outDir, `f${String(i).padStart(5, '0')}.jpg`);
        if (fs.existsSync(fp) && fs.statSync(fp).size > 0) { done++; continue; }   // resume after a restart
        await p.evaluate(t => frame(t), (i + 0.5) / fps - 0.5 / fps);
        await p.screenshot({ path: fp + '.tmp.jpg', type: 'jpeg', quality: 93 });
        fs.renameSync(fp + '.tmp.jpg', fp);
        if (++done % 150 === 0) console.log(`${done}/${N} frames, ${((Date.now() - t0) / 1000).toFixed(0)}s`);
      }
    };
    await Promise.all(Array.from({ length: workers }, work));
  }
  await browser.close();
})();
