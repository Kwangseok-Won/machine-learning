// Layout in four views (1280 px and a true 400 px phone, light and dark): no horizontal scroll, no text under 12 px,
// every figure drawn, the 3D view drawn with WebGL (SwiftShader). Element screenshots of the hero, the five widgets,
// the 3D pair, the boxes of section 7 and a window-sized shot of each section head go to the scratch folder.
// usage (from the dwa folder): node check/drive.js dwa.html <empty scratch folder> check/look.js
module.exports = async (api) => {
  const views = [['d-light', 1280, 900, false, false], ['d-dark', 1280, 900, false, true], ['p-light', 400, 860, true, false], ['p-dark', 400, 860, true, true]];
  for (const [name, w, h, mobile, dark] of views) {
    await api.view(w, h, mobile, dark);
    // against the width of the window itself (clientWidth): on a phone, innerWidth grows with an overflow and hides it.
    // An element past that width counts unless an ancestor clips it (a scroll box, a clip, a closed fold).
    const m = await api.ev(`(() => { const W = document.documentElement.clientWidth, wide = [];
      for (const e of document.querySelectorAll('body *')) { const r = e.getBoundingClientRect(); if (!(r.width > 0 && r.right > W + 0.5)) continue;
        let a = e.parentElement, clipped = false;
        while (a && a !== document.body) { const o = getComputedStyle(a); if (o.overflowX !== 'visible' || o.clipPath !== 'none' || o.contentVisibility === 'hidden') { clipped = true; break; } a = a.parentElement; }
        if (!clipped) wide.push(e.tagName + '.' + (e.getAttribute('class') || '') + ' ' + Math.round(r.right)); }
      return { client: W, inner: innerWidth, scroll: document.documentElement.scrollWidth, body: document.body.scrollWidth, wide: wide.slice(0, 6), height: document.documentElement.scrollHeight }; })()`);
    api.check(`${name}: no horizontal scroll`, m.scroll <= m.client && m.body <= m.client && m.inner === w && !m.wide.length, m);
    api.note(`${name} page height`, m.height);
    const small = await api.ev(`(() => { const bad = []; for (const e of document.querySelectorAll('main *, nav *')) { if (!e.childNodes.length) continue; const own = [...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()); if (!own) continue; const st = getComputedStyle(e); if (st.visibility === 'hidden' || st.display === 'none') continue; const fs = parseFloat(st.fontSize); const r = e.getBoundingClientRect(); const svg = e.ownerSVGElement; const k = svg ? svg.viewBox.baseVal.width / svg.getBoundingClientRect().width : 1; if (fs / k < 11.95 && r.width > 0 && !e.closest('mjx-container') && !e.closest('.sr')) bad.push(e.tagName + '.' + (e.getAttribute('class') || '') + ':' + (fs / k).toFixed(1) + ':' + e.textContent.trim().slice(0, 14)); } return bad.slice(0, 12); })()`);
    api.check(`${name}: no text under 12 px`, !small.length, small);
    const spill = await api.ev(`(() => { const bad = [];
      for (const e of document.querySelectorAll('main output, main button, main label, main td, main th, main .status, main summary, main .legend span, main p, main li, main h2, main h3, main dt, main dd, main figcaption')) {
        const st = getComputedStyle(e); if (st.display === 'inline' || st.display === 'none' || !e.clientWidth || e.closest('.tbl, pre')) continue;
        if (e.scrollWidth > e.clientWidth + 1 && st.overflowX === 'visible') bad.push(e.tagName + '#' + (e.id || '') + ' ' + e.scrollWidth + '>' + e.clientWidth + ' ' + e.textContent.trim().slice(0, 24)); }
      for (const w of document.querySelectorAll('.widget')) { const R = w.getBoundingClientRect();
        for (const e of w.querySelectorAll('*')) { if (e.closest('svg, .tbl, pre') && e.tagName !== 'svg') continue; const r = e.getBoundingClientRect();
          if (r.width && (r.right > R.right + 1 || r.left < R.left - 1)) bad.push('out of widget ' + w.dataset.fig + ': ' + e.tagName + '.' + (e.getAttribute('class') || '')); } }
      return bad.slice(0, 12); })()`);
    api.check(`${name}: no text sticks out of its box or widget`, !spill.length, spill);
    const figs = await api.ev(`[...document.querySelectorAll('.widget .fig')].map((f) => [f.closest('.widget').dataset.fig + '/' + f.dataset.role, f.querySelectorAll('svg').length, f.querySelector('svg') ? f.querySelector('svg').querySelectorAll('*').length : 0])`);
    api.check(`${name}: every figure holder has its drawing`, figs.every((f) => f[1] === 1 && f[2] > 20), figs);
    // the 3D view: bring it near the screen, wait until it has drawn, then read its pixels
    await api.center('.fig3d[data-fig="score3d"]');
    let gl = null;
    for (let i = 0; i < 60; i++) {
      gl = await api.ev(`(() => { const v = window.__fig3d && window.__fig3d.views.score3d; if (!v || !v.ready || !v.canvas) return null;
        const t = document.createElement('canvas'); t.width = 80; t.height = 60; const g = t.getContext('2d'); g.drawImage(v.canvas, 0, 0, 80, 60);
        const d = g.getImageData(0, 0, 80, 60).data, seen = new Set(); for (let i = 0; i < d.length; i += 4) seen.add(d[i] >> 3 << 10 | d[i + 1] >> 3 << 5 | d[i + 2] >> 3);
        return { colours: seen.size, w: v.canvas.width, h: v.canvas.height, three: window.__fig3d.three, react: window.__fig3d.react,
          fallbackHidden: document.querySelector('.fig3d-fallback').hidden, labels: [...document.querySelectorAll('.fig3d-label')].map((l) => l.textContent) }; })()`);
      if (gl && gl.colours > 12) break;
      await api.sleep(500);
    }
    api.check(`${name}: 3D view drawn`, gl && gl.colours > 12 && gl.fallbackHidden && gl.three === '182' && gl.react === '19.3.1', gl);
    const cut = await api.ev(`(() => { const S = document.querySelector('.fig3d-stage').getBoundingClientRect();
      return [...document.querySelectorAll('.fig3d-label')].filter((l) => getComputedStyle(l).visibility === 'visible').map((l) => [l.textContent, l.getBoundingClientRect()])
        .filter(([, r]) => r.left < S.left - 0.5 || r.right > S.right + 0.5 || r.top < S.top - 0.5 || r.bottom > S.bottom + 0.5).map(([t]) => t); })()`);
    api.check(`${name}: every 3D label inside its stage`, !cut.length, cut);
    await api.sleep(400);
    await api.shotOf('.fig-pair', `${name}_score_pair`);
    await api.shotOf('header.hero', `${name}_hero`);
    for (const f of ['window', 'rollout', 'discard', 'score', 'loop']) await api.shotOf(`[data-fig="${f}"]`, `${name}_w_${f}`);
    for (const id of ['fix-half', 'fix-brake', 'fix-grey']) await api.shotOf(`#${id}`, `${name}_${id}`);
    if (name.endsWith('light')) {
      for (const id of ['glance', 'window', 'rollout', 'discard', 'score', 'loop', 'fixes', 'check', 'more']) {
        await api.ev(`document.getElementById(${JSON.stringify(id)}).scrollIntoView({ block: 'start', behavior: 'instant' })`);
        await api.sleep(250);
        await api.shot(`${name}_s_${id}`);
      }
      await api.ev("window.scrollTo({ top: document.documentElement.scrollHeight, behavior: 'instant' })"); await api.sleep(250); await api.shot(`${name}_s_end`);
      await api.ev("window.scrollTo({ top: 0, behavior: 'instant' })"); await api.sleep(250); await api.shot(`${name}_s_top`);
    }
  }
  api.note('known setup warnings seen (see drive.js)', api.knownSeen());
  api.check('no console errors or warnings', !api.badLogs().length, api.badLogs());
};
