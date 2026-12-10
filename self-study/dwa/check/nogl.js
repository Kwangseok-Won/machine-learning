// Stage dwa:check (2026-12-10): the page in a browser without WebGL (run with NOGL=1: --disable-gpu --disable-3d-apis).
// The fallback paragraph of the 3D view must stay readable, nothing else may break, at 1280 px light and 400 px dark.
// usage (from the dwa folder): NOGL=1 node check/drive.js dwa.html <empty scratch folder> check/nogl.js
const fs = require('fs');
const path = require('path');
const D = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'data.json'), 'utf8'));
const near = (a, b, tol = 1e-9) => Math.abs(a - b) <= tol;
const pairNear = (a, b, tol = 1e-9) => a && b && near(a[0], b[0], tol) && near(a[1], b[1], tol);

module.exports = async (api) => {
  const fig = (name) => api.ev(`JSON.parse(JSON.stringify(window.__dwa.figs.${name}))`);
  const contrast = `(() => { const p = document.querySelector('.fig3d-fallback');
      const rgb = (s) => (s.match(/[\\d.]+/g) || []).map(Number);
      const lin = (c) => { c /= 255; return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); };
      const L = (c) => 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2]);
      let bg = null; for (let a = p; a; a = a.parentElement) { const c = rgb(getComputedStyle(a).backgroundColor); if (c.length >= 3 && (c.length < 4 || c[3] > 0.5)) { bg = c; break; } }
      if (!bg) bg = [255, 255, 255];
      const fg = rgb(getComputedStyle(p).color); const a = L(fg), b = L(bg);
      return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05); })()`;
  for (const [name, w, h, mobile, dark] of [['d-light', 1280, 900, false, false], ['p-dark', 400, 860, true, true]]) {
    await api.view(w, h, mobile, dark);
    const gl = await api.ev(`(() => { const c = document.createElement('canvas'); return Boolean(c.getContext('webgl2') || c.getContext('webgl')); })()`);
    api.check(`${name}: this browser has no WebGL`, gl === false, gl);
    await api.center('.fig3d[data-fig="score3d"]');
    await api.sleep(3000);
    const fb = await api.ev(`(() => { const p = document.querySelector('.fig3d-fallback'); const st = getComputedStyle(p); const r = p.getBoundingClientRect();
        return { hidden: p.hidden, display: st.display, vis: st.visibility, fs: parseFloat(st.fontSize), w: r.width, h: r.height, right: r.right, cw: document.documentElement.clientWidth,
          text: p.textContent.trim(), root: Boolean(document.querySelector('.fig3d-root')), err: Boolean(document.querySelector('.fig3d-error')),
          box: (() => { const b = document.querySelector('.fig3d[data-fig="score3d"]').getBoundingClientRect(); return [Math.round(b.width), Math.round(b.height)]; })() }; })()`);
    api.note(`${name} fallback`, fb);
    api.check(`${name}: the fallback paragraph is shown, readable and inside the window`, !fb.hidden && fb.display !== 'none' && fb.vis === 'visible' && fb.fs >= 12 && fb.h > 20 && fb.text.length > 40 && fb.right <= fb.cw && !fb.root && !fb.err, fb);
    const ratio = await api.ev(contrast);
    api.check(`${name}: the fallback text has contrast 4.5 or more`, ratio >= 4.5, ratio);
    await api.click('[data-fig="score"] [data-var="both"]');
    api.check(`${name}: the plane score figure still works`, pairNear((await fig('score')).cmd, D.var.both.cmd));
    await api.click('[data-fig="score"] [data-var="p81"]');
    const m = await api.ev(`(() => { const W = document.documentElement.clientWidth; return { client: W, scroll: document.documentElement.scrollWidth, body: document.body.scrollWidth }; })()`);
    api.check(`${name}: no horizontal scroll`, m.scroll <= m.client && m.body <= m.client, m);
    await api.shotOf('.fig-pair', `nogl_${name}_pair`);
  }
  api.note('known setup warnings seen (see drive.js)', api.knownSeen());
  api.check('no console errors or warnings', !api.badLogs().length, api.badLogs());
};
