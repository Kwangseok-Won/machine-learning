// Attempts to break the page: a storm of random input on every control (with both 3D views and the MuJoCo engine running),
// widths between the usual two, a browser without WebAssembly, a physics engine that does not arrive and then does, WebGL
// contexts that are taken away, and the page left open. After each burst of the storm every status sentence is compared
// with the numbers of its figure, computed here once more.
// usage (from the cone folder): node check/drive.js cone.html <empty scratch folder> check/hard.js     (engine files: LAB_DIR)
// REST=<ms> sets how long the page is left alone at the end (default 60000).
module.exports = async (api) => {
  const text = (sel) => api.ev(`((document.querySelector(${JSON.stringify(sel)}) || {}).textContent || '')`);
  const wait = async (expr, n = 80, ms = 250) => { for (let i = 0; i < n; i++) { if (await api.ev(expr)) return true; await api.sleep(ms); } return false; };
  const ready = (name) => wait(`!!(window.__fig3d && window.__fig3d.views.${name} && window.__fig3d.views.${name}.ready)`);
  const expected = [];                                                    // messages that a test below causes on purpose
  const surprises = () => api.badLogs().filter((l) => !expected.some((re) => re.test(l)));

  // ---- 1 the storm
  let seed = 7;
  const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
  if (!api.hasLab) api.note('SKIPPED', 'the engine files are not here (LAB_DIR): the live bench takes no part in the storm');
  for (const [name, width, phone, dark, reduced] of [['desktop', 1280, false, false, false], ['phone, dark, motion reduced', 400, true, true, true]]) {
    await api.view(width, 900, phone, dark, reduced);
    await api.center('[data-fig="cone3d"]'); await ready('cone3d');
    await api.click('.fig3d-start button'); await ready('slope3d');
    if (api.hasLab) { await api.ev('document.querySelector(\'details.live\').open = true; document.querySelector(\'[data-live="begin"]\').click()'); await wait('!document.querySelector(\'[data-role="live-panel"]\').hidden'); }
    const wrong = [];
    for (let burst = 0; burst < 40; burst++) {
      await api.ev(`(() => { let s = ${Math.floor(rnd() * 1e9)}; const r = () => (s = (s * 1103515245 + 12345) % 2147483648) / 2147483648;
        const ranges = [...document.querySelectorAll('main input[type=range]')], buttons = [...document.querySelectorAll('.widget button')].filter((b) => !b.disabled && b.offsetParent);
        for (let i = 0; i < 40; i++) {
          if (r() < 0.6) { const e = ranges[Math.floor(r() * ranges.length)]; e.value = +e.min + (e.max - e.min) * r(); e.dispatchEvent(new Event('input', { bubbles: true })); }
          else buttons[Math.floor(r() * buttons.length)].click();
        } })()`);
      if (burst % 6 === 0) { const c = await api.center('[data-fig="wedge"] [data-role="wedge"]'); await api.drag([c[0] - 60, c[1]], [c[0] + 400 * rnd() - 150, c[1] + 40], 3); }
      wrong.push(...await api.ev(`(() => { const f = window.__cone.figs, bad = [], says = (n) => document.querySelector('[data-fig="' + n + '"] .status').textContent;
        for (const e of document.querySelectorAll('main *')) {
          for (const n of e.childNodes) if (n.nodeType === 3 && /NaN|undefined|Infinity/.test(n.textContent)) bad.push('text ' + n.textContent.slice(0, 40));
          if (e.ownerSVGElement) for (const a of e.attributes) if (/NaN|undefined|Infinity/.test(a.value)) bad.push('attribute ' + a.value.slice(0, 40));
        }
        const DEG = 180 / Math.PI, WORD = { hold: '버팀', edge: '가장자리', slip: '미끄러짐' };
        const state = (n, t, mu) => { const d = (Math.atan2(t, n) - Math.atan(mu)) * DEG; return d > 0.15 ? 'slip' : d < -0.15 ? 'hold' : 'edge'; };
        const w = f.wedge.state, s = f.slope.state, c = f.contact.state, k = f.calc;
        if (!says('wedge').startsWith(WORD[state(w.grip, w.mass * 9.81 / 2, w.mu)])) bad.push('wedge says ' + says('wedge').slice(0, 20));
        if (!says('contact').startsWith(WORD[state(Math.cos(c.phi / DEG), Math.sin(c.phi / DEG), 1)])) bad.push('contact says ' + says('contact').slice(0, 20));
        if (!says('slope').startsWith(WORD[state(Math.cos(s.deg / DEG), Math.sin(s.deg / DEG), s.mu)])) bad.push('slope says ' + says('slope').slice(0, 20));
        const least = k.state.mass * (9.81 + k.state.accel) / (2 * k.state.mu);
        if (Math.abs(k.least - least) > 1e-9 || Math.abs(k.grip - least * k.state.safe) > 1e-9) bad.push('calc ' + k.least);
        if (document.documentElement.scrollWidth > document.documentElement.clientWidth) bad.push('sideways scroll');
        return bad; })()`));
      await api.sleep(50);
    }
    api.check(`${name}: 1,600 random inputs, every sentence agrees with its numbers`, wrong.length === 0, wrong.slice(0, 5));
    const both = await api.ev('[window.__fig3d.views.cone3d.api.state().snap.n, window.__cone.cone.get().n, window.__fig3d.views.slope3d.api.state().deg, window.__cone.slope.get().deg]');
    api.check(`${name}: the 3D views follow the last input`, both[0] === both[1] && both[2] === both[3], both);
    api.check(`${name}: no error in the console`, surprises().length === 0, surprises().slice(0, 3));
  }

  // ---- 2 other widths
  for (const width of [320, 360, 480, 640, 768, 900, 980, 982, 1100, 1600, 2200]) {
    await api.view(width, 900, width < 700, false);
    const r = await api.ev(`(() => { const cut = []; for (const e of document.querySelectorAll('main p, main li, main td, main th, main dd, main dt, main button, main summary, main h2, main h3')) { const r = e.getBoundingClientRect(); if (r.width && getComputedStyle(e).display !== 'inline' && e.scrollWidth > e.clientWidth + 1) cut.push(e.tagName + ' ' + e.textContent.trim().slice(0, 30)); }
      return [document.documentElement.scrollWidth - document.documentElement.clientWidth, cut]; })()`);
    api.check(`${width} px: no sideways scroll, no cut text`, r[0] <= 0 && r[1].length === 0, r);
  }

  // ---- 3 no WebAssembly
  const script = await api.send('Page.addScriptToEvaluateOnNewDocument', { source: 'delete window.WebAssembly;' });
  expected.push(/cone live bench: Error: no WebAssembly/);
  await api.view(1280, 900, false, false);
  api.check('no WebAssembly: the slope view keeps its paragraph and offers nothing', await api.ev(`getComputedStyle(document.querySelector('[data-fig="slope3d"] .fig3d-fallback')).display !== 'none' && !document.querySelector('.fig3d-start')`));
  await api.ev("document.querySelector('details.live').open = true"); await api.click('[data-live="begin"]'); await api.sleep(600);
  api.check('no WebAssembly: the live bench says that it could not start', /불러오지 못했습니다/.test(await text('[data-role="live-note"]')) && await api.ev("!document.querySelector('[data-live=\"begin\"]').disabled"), await text('[data-role="live-note"]'));
  await api.ev("document.querySelector('[data-fig=\"bench\"] [data-grip=\"1.5\"]').click()"); await api.sleep(400);
  api.check('no WebAssembly: the recorded runs play', (await api.ev('window.__cone.figs.bench.state.k')) > 2);
  await api.send('Page.removeScriptToEvaluateOnNewDocument', { identifier: script.result.identifier });

  // ---- 4 the physics engine does not arrive, then it does
  expected.push(/cone3d: slope3d TypeError: Failed to fetch dynamically imported module/);
  await api.send('Network.setBlockedURLs', { urls: ['*rapier*'] });
  await api.view(1280, 900, false, false);
  await api.center('[data-fig="cone3d"]');
  api.check('Rapier blocked: the cone view comes all the same', await ready('cone3d'));
  await api.click('.fig3d-start button'); await api.sleep(1500);
  api.check('Rapier blocked: a sentence, and the button can be pressed again', /불러오지 못했습니다/.test(await text('[data-fig="slope3d"]')) && await api.ev("!document.querySelector('.fig3d-start button').disabled"));
  await api.send('Network.setBlockedURLs', { urls: [] });
  await api.click('.fig3d-start button');
  api.check('Rapier allowed again: the second try starts the trial', await ready('slope3d') && !/불러오지 못했습니다/.test(await text('[data-fig="slope3d"]')));

  // ---- 5 the browser takes the WebGL context of a view
  expected.push(/THREE\.WebGLRenderer: (WEBGL_lose_context extension not supported|Context Lost|Context Restored)/);
  await api.center('[data-fig="cone3d"]'); await api.sleep(400);
  await api.ev("(() => { const c = window.__fig3d.views.cone3d.canvas; (c.getContext('webgl2') || c.getContext('webgl')).getExtension('WEBGL_lose_context').loseContext(); })()");
  await api.sleep(2500);
  const colours = await api.ev(`(() => { const o = document.createElement('canvas'); o.width = o.height = 80; const x = o.getContext('2d'); x.drawImage(document.querySelector('[data-fig="cone3d"] canvas'), 0, 0, 80, 80); const d = x.getImageData(0, 0, 80, 80).data, s = new Set(); for (let i = 0; i < d.length; i += 4) s.add((d[i] >> 3) + ',' + (d[i + 1] >> 3) + ',' + (d[i + 2] >> 3)); return s.size; })()`);
  api.check('lost WebGL context: the cone is drawn again', colours > 20, colours);
  await api.click('[data-fig="wedge"] [data-grip="3"]'); await api.sleep(400);
  api.check('lost WebGL context: the cone view follows the buttons', (await api.ev('window.__fig3d.views.cone3d.api.state().snap.n')) === 3);

  // ---- 6 left open
  const size = async () => { await api.send('HeapProfiler.collectGarbage'); return [Math.round((await api.send('Runtime.getHeapUsage')).result.usedSize / 1e5) / 10, await api.ev("document.querySelectorAll('*').length")]; };
  await api.send('HeapProfiler.enable');
  const before = await size();
  for (let i = 0; i < 2; i++) { await api.ev('window.__cone.turnWedge()'); await api.sleep(6600); }
  await api.sleep(Number(process.env.REST || 60000));
  const after = await size();
  api.note('memory (MB) and elements before and after', [before, after]);
  api.check('left open: neither memory nor elements grow', after[0] < before[0] + 8 && Math.abs(after[1] - before[1]) < 30, [before, after]);
  await api.click('[data-fig="wedge"] [data-grip="0.95"]');
  api.check('left open: it answers at once', (await text('[data-fig="wedge"] .status')).startsWith('미끄러짐'));
  api.check('no error in the console beyond the ones caused here', surprises().length === 0, surprises().slice(0, 3));
};
