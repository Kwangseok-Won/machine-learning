// The page in a browser without WebGL (run with NOGL=1: --disable-gpu --disable-3d-apis). The two fallback paragraphs must
// stay readable, no start button may promise what cannot run, nothing of the 3D libraries may be fetched, and the plane
// figures must work, at 1280 px light and 400 px dark.
// usage (from the cone folder): NOGL=1 node check/drive.js cone.html <empty scratch folder> check/nogl.js
const fs = require('fs');
const path = require('path');
const D = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'data.json'), 'utf8'));
const near = (a, b, tol = 1e-9) => Math.abs(a - b) <= tol;

module.exports = async (api) => {
  const fig = (name) => api.ev(`JSON.parse(JSON.stringify(window.__cone.figs.${name}))`);
  const contrast = (sel) => api.ev(`(() => { const p = document.querySelector(${JSON.stringify(sel)});
      const rgb = (s) => (s.match(/[\\d.]+/g) || []).map(Number);
      const lin = (c) => { c /= 255; return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); };
      const L = (c) => 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2]);
      let bg = null; for (let a = p; a; a = a.parentElement) { const c = rgb(getComputedStyle(a).backgroundColor); if (c.length >= 3 && (c.length < 4 || c[3] > 0.5)) { bg = c; break; } }
      const a = L(rgb(getComputedStyle(p).color)), b = L(bg || [255, 255, 255]);
      return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05); })()`);
  for (const [name, w, h, mobile, dark] of [['d-light', 1280, 900, false, false], ['p-dark', 400, 860, true, true]]) {
    await api.view(w, h, mobile, dark);
    api.check(`${name}: this browser has no WebGL`, (await api.ev(`(() => { const c = document.createElement('canvas'); return Boolean(c.getContext('webgl2') || c.getContext('webgl')); })()`)) === false);
    for (const key of ['cone3d', 'slope3d']) {
      const sel = `.fig3d[data-fig="${key}"]`;
      await api.center(sel);
      await api.sleep(1500);
      const fb = await api.ev(`(() => { const e = document.querySelector('${sel}'), p = e.querySelector('.fig3d-fallback'), st = getComputedStyle(p), r = p.getBoundingClientRect();
        return { hidden: p.hidden, display: st.display, fs: parseFloat(st.fontSize), h: r.height, right: r.right, cw: document.documentElement.clientWidth, text: p.textContent.trim(),
          root: Boolean(e.querySelector('.fig3d-root')), err: Boolean(e.querySelector('.fig3d-error')), start: Boolean(e.querySelector('.fig3d-start')) }; })()`);
      api.check(`${name}: the fallback paragraph of ${key} is shown and readable, no start button`, !fb.hidden && fb.display !== 'none' && fb.fs >= 12 && fb.h > 20 && fb.text.length > 40 && fb.right <= fb.cw && !fb.root && !fb.err && !fb.start, fb);
      const ratio = await contrast(`${sel} .fig3d-fallback`);
      api.check(`${name}: the fallback text of ${key} has contrast 4.5 or more`, ratio >= 4.5, ratio);
    }
    await api.click('[data-fig="wedge"] [data-grip="3"]');
    api.check(`${name}: the wedge works`, near((await fig('wedge')).judge.tilt, D.arrows[2].angle, 1e-5));
    await api.click('[data-fig="slope"] [data-jump="above"]');
    api.check(`${name}: the slope works`, (await fig('slope')).slope.state === 'slip');
    await api.ev("document.getElementById('wed-d').value = 90; document.getElementById('wed-d').dispatchEvent(new Event('input', { bubbles: true }))");
    api.check(`${name}: the direction slider does no harm`, (await fig('wedge')).state.dir === 90);
    const m = await api.ev(`(() => { const W = document.documentElement.clientWidth; return { client: W, scroll: document.documentElement.scrollWidth, body: document.body.scrollWidth }; })()`);
    api.check(`${name}: no horizontal scroll`, m.scroll <= m.client && m.body <= m.client, m);
    await api.shotOf('[data-fig="wedge"]', `nogl_${name}_wedge`);
    await api.shotOf('[data-fig="slope"]', `nogl_${name}_slope`);
  }
  api.check('no 3D library was fetched', !api.requests.some((u) => /cdn\.jsdelivr\.net/.test(u)), api.requests.filter((u) => /jsdelivr/.test(u)));
  api.check('no console errors or warnings', !api.badLogs().length, api.badLogs());
};
