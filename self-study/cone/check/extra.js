// Beyond controls.js: the keyboard alone (Tab through the whole page, a ring on every stop, Enter and Space), the ends of
// every slider in every combination of a figure (no NaN, no word outside its drawing, no sideways scroll), a theme switch
// and a new window size while both 3D views are mounted, a 3D view that is scrolled away in the middle of a camera move,
// and libraries that do not arrive.
// usage (from the cone folder): node check/drive.js cone.html <empty scratch folder> check/extra.js
module.exports = async (api) => {
  const fig = (name) => api.ev(`JSON.parse(JSON.stringify(window.__cone.figs.${name}))`);
  const attr = (sel, a) => api.ev(`(document.querySelector(${JSON.stringify(sel)}) || { getAttribute: () => null }).getAttribute(${JSON.stringify(a)})`);
  const text = (sel) => api.ev(`(document.querySelector(${JSON.stringify(sel)}) || {}).textContent || ''`);
  const wait3d = async (name) => { for (let i = 0; i < 60; i++) { if (await api.ev(`!!(window.__fig3d && window.__fig3d.views.${name} && window.__fig3d.views.${name}.ready)`)) return true; await api.sleep(300); } return false; };
  const cam = (name) => api.ev(`JSON.parse(JSON.stringify(window.__fig3d.views.${name}.api.state()))`);
  const press = async (sel, which) => { await api.focus(sel); if (which === 'Enter') await api.key('Enter', 'Enter', 13, 1, '\r'); else await api.key(' ', 'Space', 32, 1, ' '); };
  const faults = () => api.ev(`(() => { const bad = [];
    for (const e of document.querySelectorAll('main *')) { for (const a of e.attributes) if (/NaN|Infinity|undefined/.test(a.value)) bad.push(e.tagName + '@' + a.name + '=' + a.value.slice(0, 40));
      for (const n of e.childNodes) if (n.nodeType === 3 && /NaN|Infinity|undefined/.test(n.textContent)) bad.push(e.tagName + ':' + n.textContent.trim().slice(0, 40)); }
    for (const t of document.querySelectorAll('.widget .fig svg text')) { const s = t.ownerSVGElement.getBoundingClientRect(), r = t.getBoundingClientRect();
      if (r.width && (r.left < s.left - 1 || r.right > s.right + 1 || r.top < s.top - 2 || r.bottom > s.bottom + 2)) bad.push('cut: ' + t.closest('.widget').dataset.fig + ' ' + t.textContent); }
    if (document.documentElement.scrollWidth > document.documentElement.clientWidth) bad.push('sideways scroll');
    return bad.slice(0, 8); })()`);
  const KEYOF = `(e) => e.tagName + '#' + (e.id || '') + '[' + ['data-phi', 'data-show', 'data-lay', 'data-grip', 'data-toggle', 'data-jump', 'data-key', 'data-step', 'data-live', 'data-case', 'data-role', 'href'].map((a) => e.getAttribute(a)).filter((x) => x !== null).join(',') + ']' + (e.closest('.widget') ? e.closest('.widget').dataset.fig : '') + (e.textContent || '').trim().slice(0, 12)`;

  /* ======== 1. the keyboard alone, 1280 px, light ======== */
  await api.send('Emulation.setFocusEmulationEnabled', { enabled: true });
  await api.view(1280, 900, false, false);
  await api.center('.fig3d[data-fig="cone3d"]');
  api.check('the 3D cone is mounted before the Tab walk', await wait3d('cone3d'));
  await api.ev('window.scrollTo(0, 0); if (document.activeElement) document.activeElement.blur(); true');
  const seen = [], noRing = [], offScreen = [];
  for (let i = 0; i < 400; i++) {
    await api.send('Input.dispatchKeyEvent', { type: 'rawKeyDown', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9, nativeVirtualKeyCode: 9 });
    await api.send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9, nativeVirtualKeyCode: 9 });
    await api.sleep(40);
    const d = await api.ev(`(() => { const e = document.activeElement; if (!e || e === document.body) return null; const st = getComputedStyle(e), r = e.getBoundingClientRect();
      return { key: (${KEYOF})(e), ring: (st.outlineStyle !== 'none' && parseFloat(st.outlineWidth) > 0) || st.boxShadow !== 'none', inView: r.bottom > 0 && r.top < innerHeight && r.width > 0 }; })()`);
    if (!d) { if (seen.length) break; continue; }
    for (let w = 0; w < 14 && !d.inView; w++) { await api.sleep(100); d.inView = await api.ev('(() => { const r = document.activeElement.getBoundingClientRect(); return r.bottom > 0 && r.top < innerHeight && r.width > 0; })()'); }
    if (seen.length && d.key === seen[0].key) break;
    seen.push(d);
    if (!d.ring) noRing.push(d.key);
    if (!d.inView) offScreen.push(d.key);
  }
  const expected = await api.ev(`[...document.querySelectorAll('a[href], button, input, summary, [tabindex]')].filter((e) => {
      if (e.tabIndex < 0 || e.disabled || !e.getClientRects().length || getComputedStyle(e).visibility === 'hidden') return false;
      const d = e.closest('details:not([open])'); return !(d && d.querySelector(':scope > summary') !== e); }).map(${KEYOF})`);
  const keys = new Set(seen.map((d) => d.key)), missing = expected.filter((k) => !keys.has(k));
  api.note('Tab stops', seen.length);
  api.check('keyboard: Tab reaches every control of the page', !missing.length && seen.length >= expected.length - 2, { missing, seen: seen.length, expected: expected.length });
  api.check('keyboard: every stop shows a focus ring', !noRing.length, noRing.slice(0, 8));
  api.check('keyboard: every stop is scrolled into the window', !offScreen.length, offScreen.slice(0, 8));
  await press('[data-fig="contact"] [data-show="finger"]', 'Space');
  await press('[data-fig="contact"] [data-phi="62"]', 'Enter');
  api.check('keyboard: Space and Enter on the first figure', (await fig('contact')).state.show === 'finger' && (await fig('contact')).state.phi === 62);
  await press('[data-fig="wedge"] [data-grip="3"]', 'Enter');
  api.check('keyboard: Enter on a run of page 34', (await fig('wedge')).state.grip === 3);
  await press('details.short > summary', 'Enter');
  api.check('keyboard: Enter opens the short answers', await api.ev("document.querySelector('details.short').open"));
  await press('.quiz > summary', 'Space');
  api.check('keyboard: Space opens an answer', await api.ev("document.querySelector('.quiz').open"));
  await press('.fig3d[data-fig="slope3d"] .fig3d-start button', 'Enter');
  api.check('keyboard: Enter starts the slope experiment, the focus goes into it', (await wait3d('slope3d')) && (await api.sleep(300), await api.ev(`document.activeElement === document.querySelector('.fig3d[data-fig="slope3d"] .fig3d-stage')`)));

  /* ======== 2. the ends of the sliders, in every combination, at 1280 and at 400 px ======== */
  const sets = { contact: ['con-phi'], wedge: ['wed-n', 'wed-m', 'wed-mu', 'wed-d'], slope: ['slo-d', 'slo-mu'], limit: ['lim-d'], bench: ['ben-t'], calc: ['cal-m', 'cal-mu', 'cal-a', 'cal-s'] };
  const sweep = async (name) => {
    for (const [f, ids] of Object.entries(sets)) {
      const bad = [];
      const modes = f === 'contact' ? ['box', 'finger', 'both'].flatMap((a) => ['p33', 'p34'].map((b) => [a, b])) : f === 'bench' ? ['0.8', '3'].flatMap((a) => ['pyr1', 'ell10'].map((b) => [a, b])) : [null];
      for (const mode of modes) for (let n = 0; n < 3 ** ids.length; n++) {
        await api.ev(`(() => { ${mode && f === 'contact' ? `document.querySelector('[data-fig=contact] [data-show=${mode[0]}]').click(); document.querySelector('[data-fig=contact] [data-lay=${mode[1]}]').click();` : ''}
          ${mode && f === 'bench' ? `document.querySelector('[data-fig=bench] [data-grip="${mode[0]}"]').click(); document.querySelector('[data-fig=bench] [data-key=${mode[1]}]').click();` : ''}
          ${JSON.stringify(ids)}.forEach((id, i) => { const e = document.getElementById(id), k = Math.floor(${n} / 3 ** i) % 3; e.value = k === 0 ? e.min : k === 1 ? e.max : (Number(e.min) + Number(e.max)) / 2; e.dispatchEvent(new Event('input', { bubbles: true })); }); })()`);
        const b = await faults();
        if (b.length) bad.push([mode, n, b]);
      }
      api.check(`${name}: ${f}, every end of its sliders, no NaN and no cut word`, !bad.length, bad.slice(0, 3));
    }
  };
  await sweep('1280 px');

  /* ======== 3. theme and window size change while both 3D views are mounted ======== */
  await api.center('.fig3d[data-fig="cone3d"]'); await api.sleep(500);
  const corner = (n) => api.ev(`(() => { const v = window.__fig3d.views.${n}, t = document.createElement('canvas'); t.width = 8; t.height = 8; const g = t.getContext('2d', { willReadFrequently: true }); g.drawImage(v.canvas, 0, 0, 40, 40, 0, 0, 8, 8); return [...g.getImageData(1, 1, 1, 1).data.slice(0, 3)]; })()`);
  const light = await corner('cone3d');
  await api.ev("document.documentElement.setAttribute('data-theme', 'dark')"); await api.sleep(700);
  const darkC = await corner('cone3d');
  api.check('theme: the 3D view follows the site\'s switch', light[0] > 200 && darkC[0] < 60, { light, darkC });
  await api.shotOf('[data-fig="wedge"]', 'theme_switched');
  await api.ev("document.documentElement.setAttribute('data-theme', 'light')"); await api.sleep(500);
  api.check('theme: and back', (await corner('cone3d'))[0] > 200);
  await api.send('Emulation.setDeviceMetricsOverride', { width: 400, height: 860, deviceScaleFactor: 1, mobile: false }); await api.sleep(900);
  const m = await api.ev(`(() => ({ cw: document.documentElement.clientWidth, sw: document.documentElement.scrollWidth, svg: [...document.querySelectorAll('.widget .fig')].every((f) => Math.abs(f.querySelector('svg').viewBox.baseVal.width - f.clientWidth) < 2), canvas: Math.abs(window.__fig3d.views.cone3d.canvas.getBoundingClientRect().width - document.querySelector('.fig3d-stage').clientWidth) < 2 }))()`);
  api.check('size: from 1280 to 400 px every drawing is made anew for its width', m.sw <= m.cw && m.svg && m.canvas, m);
  await sweep('400 px');
  await api.send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false }); await api.sleep(900);
  api.check('size: and back to 1280 px without sideways scroll', await api.ev('document.documentElement.scrollWidth <= document.documentElement.clientWidth'));

  /* ======== 4. a camera move that is scrolled away goes on when the view comes back ======== */
  await api.center('.fig3d[data-fig="cone3d"]'); await api.sleep(400);
  await api.ev("window.__fig3d.views.cone3d.api.look('home')"); await api.sleep(1100);
  await api.ev("window.__fig3d.views.cone3d.api.look('side'); window.scrollTo({ top: 0, behavior: 'instant' })"); await api.sleep(500);
  await api.center('.fig3d[data-fig="cone3d"]'); await api.sleep(1500);
  const s = await cam('cone3d');
  api.check('3D: the move ends at its goal after the view was off screen', !s.moving && Math.abs(s.camera[0] - s.target[0]) < 0.01 && Math.abs(s.camera[1]) < 0.01, s);
  api.check('no console errors or warnings so far', !api.badLogs().length, api.badLogs());

  /* ======== 5. the libraries do not arrive ======== */
  const before = api.logs.length;
  await api.send('Network.setCacheDisabled', { cacheDisabled: true });
  await api.send('Network.setBlockedURLs', { urls: ['*cdn.jsdelivr.net*'] });
  await api.view(1280, 900, false, false);
  await api.center('.fig3d[data-fig="cone3d"]'); await api.sleep(2500);
  const f = await api.ev(`(() => { const e = document.querySelector('.fig3d[data-fig="cone3d"]'); return { fallback: !e.querySelector('.fig3d-fallback').hidden, err: (e.querySelector('.fig3d-error') || {}).textContent, stage: !!e.querySelector('.fig3d-stage') }; })()`);
  api.check('blocked libraries: the cone view shows its paragraph and says that the plane figure stays', f.fallback && /평면 그림이 같은 내용/.test(f.err || '') && !f.stage, f);
  await api.click('.fig3d[data-fig="slope3d"] .fig3d-start button'); await api.sleep(1500);
  const g = await api.ev(`(() => { const e = document.querySelector('.fig3d[data-fig="slope3d"]'); const b = e.querySelector('.fig3d-start button'); return { err: (e.querySelector('.fig3d-error') || {}).textContent, again: b && !b.disabled }; })()`);
  api.check('blocked libraries: the slope button can be pressed again', /불러오지 못했습니다/.test(g.err || '') && g.again, g);
  await api.click('[data-fig="wedge"] [data-grip="1.5"]');
  api.check('blocked libraries: the plane figures work', (await fig('wedge')).state.grip === 1.5 && (await attr('[data-fig="wedge"] .status', 'data-state')) === 'hold' && (await text('[data-fig="wedge"] .status')).includes('버팀'));
  api.note('messages of the blocked run (expected)', [...new Set(api.logs.slice(before).map((l) => l.slice(0, 90)))].slice(0, 4));
};
