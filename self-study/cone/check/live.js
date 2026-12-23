// The live bench of section 4: MuJoCo 3.17.0 (WebAssembly) in the page. It is fetched only when the reader asks, gives the
// slips of the class runs for the class values, and follows the reader's own values. Run it twice, plain and with CSP=1
// (a viewer that forbids eval: then the engine's binding layer gets its functions from inline scripts).
// usage (from the cone folder): [CSP=1] node check/drive.js cone.html <empty scratch folder> check/live.js
const fs = require('fs');
const path = require('path');
const D = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'data.json'), 'utf8'));
const near = (a, b, tol = 1e-9) => Math.abs(a - b) <= tol;

module.exports = async (api) => {
  const B = '[data-fig="bench"]';
  const text = (sel) => api.ev(`((document.querySelector(${JSON.stringify(sel)}) || {}).textContent || '').replace(/\\u00a0/g, ' ')`);
  const set = (id, v) => api.ev(`(() => { const e = document.getElementById('${id}'); e.value = ${v}; e.dispatchEvent(new Event('input', { bubbles: true })); })()`);
  const last = () => api.ev('window.__cone.lastLive ? JSON.parse(JSON.stringify(window.__cone.lastLive)) : null');
  if (!api.hasLab) { api.check('the engine files are here (LAB_DIR)', false); return; }
  await api.view(1280, 900, false, false, true);                       // motion reduced: every run shows its end at once
  // DevTools evaluates past the policy unless it is told not to
  const ask = await api.send('Runtime.evaluate', { expression: "(() => { try { return Function('return 1')() === 1 ? 'allowed' : 'odd'; } catch (e) { return 'blocked'; } })()", returnByValue: true, allowUnsafeEvalBlockedByCSP: false });
  const evalIs = ask.result.result.value;
  api.note('eval', evalIs);
  api.check(`live: this run is made with eval ${process.env.CSP === '1' ? 'blocked' : 'allowed'}`, evalIs === (process.env.CSP === '1' ? 'blocked' : 'allowed'), evalIs);
  api.check('live: nothing is fetched before the button', !api.requests.some((u) => /\/lab\//.test(u)));
  await api.click(`${B} details.live > summary`);
  api.check('live: the fold opens, the sliders wait', await api.ev(`document.querySelector('${B} details.live').open && document.querySelector('${B} [data-role=live-panel]').hidden`));
  const t0 = Date.now();
  await api.click(`${B} [data-live="begin"]`);
  for (let i = 0; i < 80; i++) { if (!(await api.ev(`document.querySelector('${B} [data-role=live-panel]').hidden`))) break; await api.sleep(250); }
  api.note('engine ready after (ms, local files)', Date.now() - t0);
  api.check('live: the engine starts', !(await api.ev(`document.querySelector('${B} [data-role=live-panel]').hidden`)), await text(`${B} [data-role="live-note"]`));
  api.check('live: exactly the two engine files were fetched', JSON.stringify([...new Set(api.requests.filter((u) => /\/lab\//.test(u)).map((u) => u.split('/lab/')[1]))].sort()) === '["mujoco.js","mujoco.wasm"]');
  for (const [cone, imp, key] of [['elliptic', 10, 'ell10'], ['pyramidal', 1, 'pyr1'], ['elliptic', 1, 'ell1'], ['pyramidal', 10, 'pyr10']]) {
    await api.click(`${B} [data-cone="${cone}"]`); await api.click(`${B} [data-imp="${imp}"]`);
    for (const [i, grip] of D.grips.entries()) {
      if (![1.1, 3, 10].includes(grip)) continue;
      await set('liv-n', grip);
      await api.click(`${B} [data-live="go"]`);
      const r = await last();
      api.check(`live: ${grip} N, ${key}, equals the Python run`, r && r.v.grip === grip && r.v.cone === cone && r.v.impratio === imp && near(r.end, D.grid[key][i], 1e-6), { r, want: D.grid[key][i] });
    }
  }
  const src = await text(`${B} [data-role="source"]`), st = await text(`${B} .status`);
  api.check('live: the page says which engine the shown numbers come from', src.includes('이 브라우저에서 돌린 MuJoCo 3.17.0') && src.includes('각뿔') && src.includes('impratio 10') && st.includes(`${D.grid.pyr10[6].toFixed(1)} mm`), { src, st });
  await set('liv-m', 0.5); await set('liv-mu', 0.2);
  api.check('live: the note gives the least grip force with the larger friction (box 0.5)', (await text(`${B} [data-role="live-note"]`)).includes(`${(0.5 * 9.81 / (2 * 0.5)).toFixed(3)} N`), await text(`${B} [data-role="live-note"]`));
  await set('liv-n', 4.8); await api.click(`${B} [data-live="go"]`);
  const drop = await last();
  await set('liv-n', 5.2); await api.click(`${B} [data-live="go"]`);
  const lift = await last();
  api.check('live: 0.5 kg with mu 0.5 stays on the table at 4.8 N and is lifted at 5.2 N (least 4.905 N)', drop.end > 64.9 && lift.end < 40, { drop: drop.end, lift: lift.end });
  // the sentence follows the run: the edge of the wedge is named only when the forces lie there, and a box that fell out is not "on the table all the time"
  for (const [grip, mass, mu, cone, imp, must, mustNot] of [
    [3, 0.5, 1, 'pyramidal', 1, ['들었다가 놓침', '34 mm까지', '쐐기 안', '5절'], ['가장자리', '탁자에 남습니다', '모자랍니다']],
    [3, 0.5, 1, 'elliptic', 10, ['미끄러지며 들림', `${D.lab2[3].slip.toFixed(1)} mm`], ['가장자리', '놓침', '모자']],
    [3.5, 1, 1.5, 'pyramidal', 1, ['못 듦', '탁자에 남습니다', '쐐기 안'], ['가장자리', '모자랍니다']],
    [4.5, 1, 1, 'pyramidal', 1, ['못 듦', '쥐는 힘이 모자랍니다'], ['가장자리', '쐐기 안']],
    [4.5, 1, 1, 'elliptic', 10, ['못 듦', '쐐기의 가장자리'], ['쐐기 안']],
    [7.4, 0.75, 0.5, 'elliptic', 10, ['들었다가 놓침', '조금 더 필요합니다'], ['가장자리', '쐐기 안', '모자랍니다']]]) {
    await set('liv-n', grip); await set('liv-m', mass); await set('liv-mu', mu);
    await api.click(`${B} [data-cone="${cone}"]`); await api.click(`${B} [data-imp="${imp}"]`); await api.click(`${B} [data-live="go"]`);
    const says = await text(`${B} .status`);
    api.check(`live: ${grip} N, ${mass} kg, mu ${mu}, ${cone} ${imp}: the sentence fits the run`, must.every((w) => says.includes(w)) && !mustNot.some((w) => says.includes(w)), says);
  }
  await api.click(`${B} [data-live="reset"]`);
  api.check('live: the class values come back', (await text('#liv-n-out')) === '1.10 N' && (await text('#liv-m-out')) === '0.20 kg' && (await text('#liv-mu-out')) === '1.00');
  await api.click(`${B} [data-grip="1.5"]`);
  api.check('live: a grip button goes back to the recorded runs', (await text(`${B} [data-role="source"]`)).includes(`Python의 MuJoCo ${D.mujoco}`));
  await api.shotOf(B, `live_${process.env.CSP === '1' ? 'csp' : 'plain'}`);
  api.check('live: no NaN on the page', !(await api.ev("/NaN|undefined|Infinity/.test(document.querySelector('main').innerText)")));
  const bad = api.badLogs().filter((l) => !(process.env.CSP === '1' && /eval|Content Security Policy/i.test(l)));   // the browser reports the attempt that the policy stops
  api.check('no console errors or warnings', !bad.length, bad);
};
