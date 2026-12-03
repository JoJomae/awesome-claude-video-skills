// Motion tests: render a time range of a film shot or a synthetic rig test, save every frame + the rig's joint data.
// usage: node mtest.js <buildDir> <outDir> <test> <t0> <t1> [fps=30] [zoom cx cy scale]
//   test: 'film' (renderScene) | 'walkSide' | 'walkSideL' (mirrored, facing left) | 'walk34' (3/4, uphill)
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
const [buildDir, outDir, test, t0s, t1s, fpsS, zx, zy, zs] = process.argv.slice(2);
(async () => {
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch({ args: ['--disable-gpu', '--force-color-profile=srgb'] });
  const p = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  p.on('pageerror', e => console.error('PAGE ERROR', e.message));
  await p.goto('file://' + path.resolve(buildDir, 'index.html'));
  await p.waitForFunction(() => window.READY === true);
  if (process.env.MT_INIT) await p.evaluate(process.env.MT_INIT);
  await p.evaluate(([test, zx, zy, zs]) => {
    const film = renderScene;
    const synth = (t, mode) => {
      const s = 0.3, d = WALK_SPEED * t, gy = 600;
      const fx = mode === 'walk34' ? +(window.MT_FX || 0.72) : 1, fy = mode === 'walk34' ? +(window.MT_FY || -0.3) : 0, mir = mode === 'walkSideL' ? -1 : 1;
      const x0 = mir > 0 ? 160 : 1120, rx = x0 + mir * d * s * fx, ry = gy + d * s * fy;
      let g = rect(0, 0, W, H, '#c9d2d8');
      for (let i = -40; i < 80; i++) { const gx = x0 + mir * i * 40 * fx, gyy = gy + i * 40 * fy; g += P([[gx - 1, gyy - 4], [gx + 1, gyy - 4], [gx + 1, gyy + 4], [gx - 1, gyy + 4]], '#7d8894'); }
      g += `<path d="M${x0 - mir * 2000 * fx},${gy - 2000 * fy} L${x0 + mir * 3000 * fx},${gy + 3000 * fy}" stroke="#6b7680" stroke-width="2"/>`;
      g += `<g transform="translate(${rx} ${ry}) scale(${mir} 1)">` + wesley({ x: 0, y: -WES.G * s, s, lean: 0.2, head: 0.12, face: { down: 0.4 }, pal: wesPal({ warm: 0, day: 1 }),
        walk: Object.assign({ d, fx, fy }, SNOW_WALK, window.MT_W || {}), shovel: true, day: 1, dbg: mode, dbgT: [rx, ry, mir] }) + '</g>';
      return { svg: g, bright: 1, grain: 0, specks: 0, vigOp: 0 };
    };
    window.renderScene = t => {
      const r = test === 'film' ? film(t) : synth(t, test);
      if (zs) r.svg = `<g transform="translate(${640 - zx * zs} ${360 - zy * zs}) scale(${zs})">${r.svg}</g>`;
      return r;
    };
  }, [test, +zx, +zy, +zs]);
  const fps = +(fpsS || 30), t0 = +t0s, t1 = +t1s, out = [];
  for (let i = 0; t0 + i / fps < t1; i++) {
    const t = t0 + i / fps;
    const dbg = await p.evaluate(t => { WESDBG = []; frame(t); const d = WESDBG; WESDBG = null;
      // screen-pixel positions of the debug markers (foot pivots, ground anchors) as actually laid out by the browser
      const pts = {}; for (const e of document.querySelectorAll('.dbgpt')) { const r = e.getBoundingClientRect(); pts[e.dataset.k] = [r.x + r.width / 2, r.y + r.height / 2]; }
      return { d, pts }; }, t);
    await p.screenshot({ path: path.join(outDir, `f${String(i).padStart(4, '0')}.png`) });
    out.push({ i, t, dbg: dbg.d, pts: dbg.pts });
  }
  fs.writeFileSync(path.join(outDir, 'joints.json'), JSON.stringify(out));
  await browser.close();
  console.log(test, out.length, 'frames ->', outDir);
})();
