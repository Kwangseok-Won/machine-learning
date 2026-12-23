// Every control of the seven figures and of the two 3D views, by mouse and keyboard at 1280 px (light), then by touch at a
// true 400 px phone (dark, reduced motion): buttons, sliders, drags and arrow keys on the drawings, the replay, the camera
// buttons, keys and drags of the 3D views, the slope experiment in Rapier, and the contents links. Expected numbers come
// from data.json (the class code's runs), not from the page.
// usage (from the cone folder): node check/drive.js cone.html <empty scratch folder> check/controls.js
const fs = require('fs');
const path = require('path');
const D = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'data.json'), 'utf8'));
const near = (a, b, tol = 1e-9) => Math.abs(a - b) <= tol;
const gk = (grip) => (Number.isInteger(grip) ? grip.toFixed(1) : String(grip));

module.exports = async (api) => {
  const fig = (name) => api.ev(`JSON.parse(JSON.stringify(window.__cone.figs.${name}))`);
  const text = (sel) => api.ev(`((document.querySelector(${JSON.stringify(sel)}) || {}).textContent || '').replace(/\\u00a0/g, ' ')`);
  const attr = (sel, a) => api.ev(`(document.querySelector(${JSON.stringify(sel)}) || { getAttribute: () => null }).getAttribute(${JSON.stringify(a)})`);
  const count = (sel) => api.ev(`document.querySelectorAll(${JSON.stringify(sel)}).length`);
  const words = (f, role) => api.ev(`[...document.querySelectorAll('[data-fig="${f}"] [data-role="${role}"] svg text')].map((t) => t.textContent)`);
  const box = (sel) => api.ev(`(() => { const e = document.querySelector(${JSON.stringify(sel)}); e.scrollIntoView({ block: 'center', behavior: 'instant' }); const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()`);
  const cam = (name) => api.ev(`JSON.parse(JSON.stringify(window.__fig3d.views.${name}.api.state()))`);
  const wait3d = async (name) => { for (let i = 0; i < 60; i++) { if (await api.ev(`!!(window.__fig3d && window.__fig3d.views.${name} && window.__fig3d.views.${name}.ready && window.__fig3d.views.${name}.api.state)`)) return true; await api.sleep(300); } return false; };
  const still = async (name) => { for (let i = 0; i < 40; i++) { if (!(await cam(name)).moving) break; await api.sleep(100); } await api.sleep(150); };
  const keyOn = async (id, key, code, vk, times = 1) => { await api.focus('#' + id); await api.key(key, code, vk, times); };
  const btn3d = (n) => `.fig3d[data-fig="cone3d"] .fig3d-buttons button:nth-child(${n})`;

  /* ================= desktop, mouse and keyboard ================= */
  await api.view(1280, 900, false, false);

  // ---- section 1: page 33's figure
  const C = '[data-fig="contact"]';
  let c = await fig('contact');
  api.check('contact: starts with page 33 left, the finger on the box', c.state.phi === 30 && c.state.show === 'box' && c.state.lay === 'p33' && c.judge.state === 'hold', c);
  const names = await words('contact', 'pic');
  api.check('contact: names of the first picture', ['손가락', '상자', '손가락이 상자를 미는 힘', '33쪽이 그린 선', '수직력(누르는 몫)', '접선력(마찰이 버티는 몫)', '상자를 끄는 힘', '닿은 점', '30°'].every((t) => names.includes(t)), names);
  await api.click(`${C} [data-phi="62"]`);
  c = await fig('contact');
  let w = await words('contact', 'pic');
  api.check('contact: page 33 right lies outside, the real force stays at 45 degrees', c.judge.state === 'slip' && near(c.judge.half, 45) && near(c.judge.actual, Math.cos(62 * Math.PI / 180), 1e-12) && w.includes('필요한 힘') && w.includes('실제 힘') && w.includes('모자란 몫') && (await attr(`${C} .status`, 'data-state')) === 'slip', { c, w });
  await api.click(`${C} [data-show="finger"]`);
  w = await words('contact', 'pic');
  api.check('contact: the other force of the pair', (await fig('contact')).state.show === 'finger' && !w.includes('33쪽이 그린 선') && !w.includes('상자를 끄는 힘') && (await attr(`${C} [data-show="finger"]`, 'aria-pressed')) === 'true', w);
  await api.click(`${C} [data-phi="30"]`); await api.click(`${C} [data-show="both"]`);
  w = await words('contact', 'pic');
  api.check('contact: both forces are named', w.includes('손가락이 상자를 미는 힘') && w.includes('상자가 손가락을 되미는 힘') && (await count(`${C} .ar.force`)) === 2, w);
  await api.click(`${C} [data-lay="p34"]`); await api.click(`${C} [data-show="box"]`);
  w = await words('contact', 'pic');
  api.check('contact: the finger at the left, the weight pulls', w.includes('무게가 끄는 힘') && (await attr(`${C} [data-lay="p34"]`, 'aria-pressed')) === 'true', w);
  await api.click(`${C} [data-lay="p33"]`);
  await keyOn('con-phi', 'ArrowRight', 'ArrowRight', 39, 15);
  c = await fig('contact');
  api.check('contact: the slider by keys reaches the edge at 45 degrees', c.state.phi === 45 && c.judge.state === 'edge' && (await text('#con-phi-out')) === '45°' && (await text(`${C} .status`)).startsWith('가장자리'), c);
  let b = await box(`${C} [data-role="pic"]`);
  await api.drag([b[0] + b[2] * 0.5, b[1] + b[3] * 0.85], [b[0] + b[2] * 0.42, b[1] + b[3] * 0.85], 6);
  c = await fig('contact');
  api.check('contact: a drag on the drawing tilts the force', c.state.phi > 5 && c.state.phi < 40, c.state);

  // ---- section 2: page 34's wedge and the 3D cone
  const W = '[data-fig="wedge"]';
  api.check('wedge: the 3D cone is ready', (await api.center('.fig3d[data-fig="cone3d"]')) && await wait3d('cone3d'));
  for (const a of D.arrows) {
    await api.click(`${W} [data-grip="${a.grip}"]`);
    const g = await fig('wedge');
    api.check(`wedge: button ${a.grip} N gives the arrow of b05`, near(g.judge.ratio, a.ratio, 1e-6) && near(g.judge.tilt, a.angle, 1e-5) && g.judge.state === 'hold' && (await text(`${W} .readout`)).includes(`= ${a.angle.toFixed(1)}°`)
      && (await words('wedge', 'wedge')).includes(`${a.angle.toFixed(1)}°`), g);
  }
  await api.click(`${W} [data-grip="0.95"]`);
  let g = await fig('wedge');
  api.check('wedge: 0.95 N slips, said in words, by the cross and by the state', g.judge.state === 'slip' && near(g.judge.lack, D.half - 0.95, 1e-12) && (await count(`${W} [data-role="wedge"] .st-slip`)) === 1 && (await attr(`${W} .status`, 'data-state')) === 'slip' && (await text(`${W} .status`)).startsWith('미끄러짐'), g);
  await api.sleep(300);
  api.check('wedge: the 3D view says the same', (await cam('cone3d')).snap.state === 'slip' && (await api.ev(`[...document.querySelectorAll('.fig3d-label')].some((l) => l.textContent.includes('미끄러짐') && getComputedStyle(l).visibility === 'visible')`)));
  await keyOn('wed-n', 'End', 'End', 35);
  api.check('wedge: grip slider End gives 3.5 N', (await fig('wedge')).state.grip === 3.5 && (await text('#wed-n-out')) === '3.50 N');
  await keyOn('wed-m', 'Home', 'Home', 36);
  g = await fig('wedge');
  api.check('wedge: the mass sets the height of the arrow', near(g.need, 0.05 * 9.81 / 2, 1e-12) && (await text('#wed-m-out')).startsWith('0.05 kg'), g);
  await keyOn('wed-mu', 'Home', 'Home', 36);
  g = await fig('wedge');
  api.check('wedge: friction slider Home gives mu 0.1, half angle 5.7', near(g.judge.half, D.slope.rapier.rows[0].arctan, 1e-9), g.judge);
  await api.click(`${W} [data-grip="1.1"]`);
  b = await box(`${W} [data-role="wedge"]`);
  const perN = (b[2] - 58 - 14) / 3.5;
  await api.drag([b[0] + 58 + 1.1 * perN, b[1] + b[3] * 0.4], [b[0] + 58 + 2 * perN, b[1] + b[3] * 0.4], 8);
  api.check('wedge: a drag along the drawing changes the grip force', near((await fig('wedge')).state.grip, 2, 0.051), (await fig('wedge')).state);
  await api.click(`${W} [data-grip="1.1"]`);
  await api.click(`${W} [data-toggle="pyr"]`);
  await keyOn('wed-d', 'ArrowRight', 'ArrowRight', 39, 9);
  g = await fig('wedge');
  api.check('wedge: at 45 degrees the pyramid gives 0.707 of mu N and lets go at 1.1 N', g.state.dir === 45 && near(g.share, D.derived.diag_share, 1e-12) && (await text(`${W} .readout`)).includes('놓침') && (await count(`${W} .pyr-edge`)) === 2, g);
  await api.click(`${W} [data-toggle="pyr"]`);
  api.check('wedge: the pyramid goes off again', (await count(`${W} .pyr-edge`)) === 0 && (await api.ev(`document.querySelector('${W} [data-legend=pyr]').hidden`)));
  await api.click(`${W} [data-grip="1.1"]`);
  // the camera
  await api.center('.fig3d[data-fig="cone3d"]');
  await api.sleep(300);
  const home = (await cam('cone3d')).camera;
  await api.click(btn3d(2)); await still('cone3d');
  let k = await cam('cone3d');
  api.check('3D: "옆에서 보기" looks along the face, as the plane figure', k.view === 'side' && near(k.camera[0], k.target[0], 0.01) && near(k.camera[1], 0, 0.01) && k.camera[2] > 4 && (await attr(btn3d(2), 'aria-pressed')) === 'true', k);
  await api.click(btn3d(3)); await still('cone3d');
  k = await cam('cone3d');
  api.check('3D: "축 방향에서 보기" looks along the normal', k.view === 'axis' && k.camera[0] > 5 && Math.hypot(k.camera[1], k.camera[2]) < 0.05, k);
  await api.click(btn3d(1)); await still('cone3d');
  k = await cam('cone3d');
  api.check('3D: "처음 시점" brings the first view back', k.view === 'home' && k.camera.every((x, i) => near(x, home[i], 0.02)), { k, home });
  await api.focus('.fig3d[data-fig="cone3d"] .fig3d-stage');
  await api.key('ArrowLeft', 'ArrowLeft', 37, 2); await api.sleep(300);
  const turned = await cam('cone3d');
  await api.key('+', 'Equal', 187, 2, '+'); await api.sleep(300);
  const closer = await cam('cone3d');
  const dist = (s) => Math.hypot(...s.camera.map((x, i) => x - s.target[i]));
  api.check('3D: arrow keys turn the view, + brings it nearer', turned.view === null && Math.hypot(turned.camera[0] - home[0], turned.camera[2] - home[2]) > 0.5 && dist(closer) < dist(turned) - 0.5, { turned: turned.camera, closer: closer.camera });
  b = await box('.fig3d[data-fig="cone3d"] .fig3d-stage');
  await api.drag([b[0] + b[2] * 0.3, b[1] + b[3] * 0.85], [b[0] + b[2] * 0.6, b[1] + b[3] * 0.85], 10); await api.sleep(400);
  const dragged = await cam('cone3d');
  api.check('3D: a drag turns the view', Math.hypot(dragged.camera[0] - closer.camera[0], dragged.camera[2] - closer.camera[2]) > 0.3, { closer: closer.camera, dragged: dragged.camera });
  const before = await cam('cone3d');
  await api.click(`${W} [data-grip="3"]`); await api.sleep(300);
  const after = await cam('cone3d');
  api.check('3D: with a larger force the camera steps back, the direction of view stays', dist(after) > dist(before) * 1.5 && near((after.camera[1] - after.target[1]) / dist(after), (before.camera[1] - before.target[1]) / dist(before), 0.02), { before: dist(before), after: dist(after) });
  const forceNames = async () => [await text(`${W} .readout dt`), await text('.fig3d[data-fig="cone3d"] .fig3d-label[data-id="t"]')];
  await api.click(`${W} [data-grip="0.95"]`); await api.sleep(300);
  const slips = await forceNames();
  await api.click(`${W} [data-grip="1.5"]`); await api.sleep(300);
  const holds = await forceNames();
  api.check('wedge and 3D: the tangential force is called needed only while friction cannot give it', slips[0].startsWith('필요한 접선력') && slips[1].startsWith('필요한 접선력') && holds[0].startsWith('접선력') && holds[1].startsWith('접선력'), { slips, holds });
  await api.click(`${W} [data-grip="1.1"]`); await api.click(btn3d(1)); await still('cone3d');
  await api.click(btn3d(4)); await api.sleep(1500);
  const mid = await fig('wedge'), pressed = await attr(btn3d(4), 'aria-pressed');
  await api.sleep(6000);
  api.check('3D: one turn of the wedge sweeps the directions and comes back to the start', mid.state.dir > 20 && mid.state.dir < 340 && pressed === 'true' && (await fig('wedge')).state.dir === 0 && (await attr(btn3d(4), 'aria-pressed')) === 'false', { mid: mid.state, pressed, end: (await fig('wedge')).state });

  // ---- section 3: the slope and the experiment in Rapier
  const S = '[data-fig="slope"]';
  await api.click(`${S} [data-jump="below"]`);
  let s = await fig('slope');
  api.check('slope: the last whole degree that holds for mu 0.5 is 26', s.state.deg === D.derived.mu05_below && s.slope.state === 'hold', s);
  await api.click(`${S} [data-jump="above"]`);
  s = await fig('slope');
  api.check('slope: the first that slides is 27', s.state.deg === D.derived.mu05_above && s.slope.state === 'slip' && s.slope.accel > 0, s);
  await keyOn('slo-mu', 'End', 'End', 35);
  api.check('slope: friction slider End gives mu 1.2, and the box holds', near((await fig('slope')).slope.half, D.slope.rapier.rows[11].arctan, 1e-9) && (await fig('slope')).slope.state === 'hold');
  await api.click('.fig3d[data-fig="slope3d"] .fig3d-start button');
  api.check('slope: Rapier starts on request', await wait3d('slope3d'));
  const settled = async () => { for (let i = 0; i < 90; i++) { const v = await cam('slope3d'); if (!v.playing && v.t > 0) return v; await api.sleep(200); } return cam('slope3d'); };
  let r = await settled();
  api.check('Rapier: the box holds (27 degrees, mu 1.2)', r.t >= 2.99 && r.slid < 0.02 && (await text('.fig3d[data-fig="slope3d"] .fig3d-readout')).includes('버팀'), r);
  await keyOn('slo-mu', 'Home', 'Home', 36);
  await api.sleep(500);
  r = await settled();
  const t = '.fig3d[data-fig="slope3d"] .fig3d-readout';
  api.check('Rapier: with mu 0.1 it slides down to the stop', r.mu === 0.1 && r.slid > r.end - 0.06 && (await text(t)).includes('아래 턱에 닿았습니다'), { r, t: await text(t) });
  for (const [mu, deg] of [[0.5, 26], [0.5, 27]]) {
    await api.ev(`(() => { for (const [id, v] of [['slo-mu', ${mu}], ['slo-d', ${deg}]]) { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })); } })()`);
    await api.sleep(500);
    r = await settled();
    api.check(`Rapier: mu ${mu} at ${deg} degrees ${deg === 26 ? 'holds' : 'slides'}`, r.deg === deg && (deg === 26 ? r.slid < 0.02 : r.slid > 0.1), r);
  }
  await api.click('.fig3d[data-fig="slope3d"] .fig3d-buttons button:nth-child(1)');
  await api.sleep(300);
  api.check('Rapier: "상자 다시 놓기" starts a new trial', (await cam('slope3d')).playing && (await cam('slope3d')).t < 1.5);

  // ---- section 4: the bench
  const B = '[data-fig="bench"]';
  let q = await fig('bench');
  api.check('bench: starts with the end of the class run at 1.1 N', q.state.k === 100 && near(q.end, D.sweep[3].elliptic, 1e-5) && near(q.t, D.half, 2e-3), q);
  await api.click(`${B} [data-grip="1"]`);
  api.check('bench: a grip button starts the replay', (await fig('bench')).state.playing && (await fig('bench')).state.k < 30 && (await text(`${B} [data-step="play"]`)) === '멈춤');
  await api.click(`${B} [data-step="play"]`);
  const kStop = (await fig('bench')).state.k; await api.sleep(400);
  api.check('bench: "멈춤" stops it', (await fig('bench')).state.k === kStop && !(await fig('bench')).state.playing);
  await api.ev(`window.__said = 0; new MutationObserver((l) => { window.__said += l.length; }).observe(document.querySelector('${B} .status'), { childList: true, characterData: true, subtree: true })`);
  await api.click(`${B} [data-step="play"]`); await api.sleep(900);
  api.check('bench: a replay does not write its sentence again at every frame (it is a live region)', (await fig('bench')).state.k > kStop + 5 && (await api.ev('window.__said')) <= 1, [await api.ev('window.__said'), kStop, (await fig('bench')).state.k]);
  await api.click(`${B} [data-step="play"]`);
  for (const key of ['pyr1', 'ell10']) for (const row of D.sweep.slice(0, 6)) {
    await api.click(`${B} [data-grip="${row.grip}"]`); await api.click(`${B} [data-key="${key}"]`);
    await keyOn('ben-t', 'End', 'End', 35);
    q = await fig('bench');
    const want = key === 'pyr1' ? row.default : row.elliptic;
    api.check(`bench: ${row.grip} N, ${key}: slip of b04`, q.state.k === 100 && near(q.slip, want, 1e-3) && (await text(`${B} .status`)).includes(`${want.toFixed(1)} mm`)
      && q.status === (want > 60 ? 'slip' : want > 0.95 ? 'edge' : 'hold'), { q, want });
  }
  await api.click(`${B} [data-grip="1.5"]`); await api.click(`${B} [data-key="ell10"]`); await keyOn('ben-t', 'End', 'End', 35);
  api.check('bench: a slip too small to draw is not called a dotted line', /0\.6\s?mm$/.test((await text(`${B} .readout`)).trim()), await text(`${B} .readout`));
  await api.click(`${B} [data-grip="0.95"]`); await api.click(`${B} [data-key="ell10"]`);
  const weak = D.replay.runs['ell10/0.95'], off = weak.n.findIndex((v, i) => i > 30 && v <= 0.02);           // the finger rattles: a moment without contact
  await keyOn('ben-t', 'Home', 'Home', 36); await keyOn('ben-t', 'ArrowRight', 'ArrowRight', 39, off - 1);
  q = await fig('bench');
  api.check('bench: 0.95 N slips with the force on the edge of the wedge', q.state.k === off - 1 && near(q.t / q.n, 1, 1e-3) && q.slip > 10 && (await text(`${B} .readout`)).includes('접선력 ÷ 수직력1.000') && (await text(`${B} .status`)).includes('닿을 때마다 화살표 끝은 쐐기의 가장자리에 있습니다'), { q, readout: await text(`${B} .readout`) });
  await keyOn('ben-t', 'ArrowRight', 'ArrowRight', 39);
  api.check('bench: a moment without contact is called that', (await text(`${B} .readout`)).includes('지금은 닿지 않음'), await text(`${B} .readout`));
  await api.click(`${B} [data-step="first"]`);
  api.check('bench: "처음으로" goes to the open gripper', (await fig('bench')).state.k === 0 && (await text(`${B} .readout`)).includes('아직 닿지 않음'));
  await keyOn('ben-t', 'ArrowRight', 'ArrowRight', 39, 3);
  api.check('bench: the time slider moves by keys', (await fig('bench')).state.k === 3 && (await text('#ben-t-out')) === '0.06초');
  await api.click(`${B} [data-key="pyr1"]`); await api.click(`${B} [data-grip="3"]`);
  await api.ev("(() => { const e = document.getElementById('ben-t'); e.value = 5; e.dispatchEvent(new Event('input', { bubbles: true })); })()");
  const shut = await fig('bench'), dl = await text(`${B} .readout`);
  api.check('bench: while the pads close, the ratio is the quotient of the two forces shown', shut.t < 0 && dl.includes(`접선력 −${Math.abs(shut.t).toFixed(3)} N`) && dl.includes(`÷ 수직력${(Math.abs(shut.t) / shut.n).toFixed(3)}`), { shut, dl });

  // ---- section 5: the pyramid and the creep
  const L = '[data-fig="limit"]';
  api.check('limit: starts at 45 degrees with the measured values', near((await fig('limit')).share, D.derived.diag_share, 1e-12) && (await text(`${L} .readout`)).includes(`원뿔 ${D.limit.cone[6].toFixed(2)}, 각뿔 ${D.limit.pyramid[6].toFixed(2)}`));
  await keyOn('lim-d', 'Home', 'Home', 36);
  api.check('limit: along an edge both give mu N', near((await fig('limit')).share, 1, 1e-12));
  const R = '[data-fig="creep"]';
  const cells = () => api.ev(`[...document.querySelectorAll('${R} tbody tr')].map((tr) => [...tr.children].slice(1).map((td) => td.textContent.replace(/\\u00a0/g, ' ')))`);
  const wantCells = (grip, i) => ['pyr1', 'ell1', 'pyr10', 'ell10'].map((key) => { const v = D.creep.runs[`${key}/${gk(grip)}`][i], rate = D.creep.rate[`${key}/${gk(grip)}`]; return [`${v.toFixed(1).replace(/^-0\.0$/, '0.0').replace('-', '−')} mm`, rate === undefined ? '떨어짐' : `${rate.toFixed(2)} mm/s`]; });
  for (const grip of [1.5, 3, 10]) {
    await api.click(`${R} [data-grip="${grip}"]`);
    api.check(`creep: ${grip} N, the table at 1.50 s`, JSON.stringify(await cells()) === JSON.stringify(wantCells(grip, 30)), { got: await cells(), want: wantCells(grip, 30) });
    const named = await words('creep', 'creep');
    api.check(`creep: ${grip} N, every line has its name in the picture`, ['각뿔, impratio 1(기본)', '원뿔, impratio 1', '각뿔, impratio 10', '원뿔, impratio 10(수업)'].every((t) => named.includes(t)), named);
  }
  await api.focus(`${R} [data-role="creep"]`); await api.key('Home', 'Home', 36); await api.key('ArrowRight', 'ArrowRight', 39, 4);
  api.check('creep: the small negative slips on the way up are written as 0.0', D.creep.runs['ell10/10.0'][8] < -0.3 && (await text(`${R} [data-role="when"]`)) === '0.40초까지' && (await cells())[3][0] === '0.0 mm', await cells());
  await api.key('End', 'End', 35);
  api.check('creep: the End key reads the last moment', JSON.stringify(await cells()) === JSON.stringify(wantCells(10, 90)) && (await text(`${R} [data-role="when"]`)) === '4.50초까지', await cells());
  b = await box(`${R} [data-role="creep"]`);
  await api.mouse('mouseMoved', b[0] + b[2] * 0.4, b[1] + b[3] * 0.5); await api.sleep(150);
  const at = (await fig('creep')).state.at;
  await api.mouse('mouseMoved', b[0] + b[2] * 0.4, b[1] - 60); await api.sleep(150);
  api.check('creep: pointing at the chart reads that moment, leaving it goes back', at > 10 && at < 60 && (await fig('creep')).state.at === null, at);

  // ---- section 6: the calculator
  const K = '[data-fig="calc"]';
  const cases = [...D.need.examples.map((e) => e.force), D.need.accel2, D.need.quiz40, D.need.lab39];
  for (const [i, want] of cases.entries()) {
    await api.click(`${K} button[data-case]:nth-of-type(${i + 1})`);
    const v = await fig('calc');
    api.check(`calculator: example ${i + 1} of the slides`, v.least === want && near(v.grip, 2 * want, 1e-9) && (await text(`${K} .readout`)).includes(`= ${want.toFixed(2)} N`), { v, want });
  }
  await keyOn('cal-s', 'Home', 'Home', 36);
  api.check('calculator: safety factor 1 is the edge of the cone', (await attr(`${K} .status`, 'data-state')) === 'edge' && (await fig('calc')).state.safe === 1);
  await keyOn('cal-a', 'End', 'End', 35);
  api.check('calculator: the acceleration slider', (await fig('calc')).state.accel === 5 && near((await fig('calc')).least, 0.5 * (9.81 + 5) / 2, 1e-12));

  // ---- the contents rail: a click lands the heading under the top margin
  await api.ev("window.scrollTo({ top: 0, behavior: 'instant' })");
  await api.click('.toc a[href="#bench"]'); await api.sleep(2400);
  const top1 = await api.ev("document.getElementById('bench').getBoundingClientRect().top");
  api.check('contents: a click on "4. 수업의 시험대" lands its heading near the top', top1 > 40 && top1 < 100 && (await api.ev(`document.querySelector('.toc a[href="#bench"]').classList.contains('on')`)), top1);
  await api.ev("document.querySelector('details.short').open = true");
  await api.click('details.short a[href="#creep"]'); await api.sleep(2400);
  const top3 = await api.ev("document.getElementById('creep').getBoundingClientRect().top");
  api.check('head: a short answer leads to its place', top3 > 40 && top3 < 100, top3);
  api.check('desktop: no horizontal scroll after all of it', await api.ev('document.documentElement.scrollWidth <= innerWidth'));

  /* ================= phone, touch (dark, reduced motion) ================= */
  await api.view(400, 860, true, true, true);
  b = await box(`${C} [data-role="pic"]`);
  const y0 = await api.ev('scrollY');
  await api.touchDrag([b[0] + b[2] * 0.5, b[1] + b[3] * 0.8], [b[0] + b[2] * 0.2, b[1] + b[3] * 0.8], 8);
  c = await fig('contact');
  api.check('phone: a sideways drag tilts the force, the page stays', c.state.phi > 35 && Math.abs((await api.ev('scrollY')) - y0) < 2, c.state);
  await api.tapOn(`${C} [data-phi="62"]`);
  api.check('phone: a tap on a button', (await fig('contact')).state.phi === 62);
  await api.center('.fig3d[data-fig="cone3d"]');
  api.check('phone: the 3D cone is ready', await wait3d('cone3d'));
  await api.sleep(500);
  await api.tapOn(btn3d(2)); await api.sleep(100);
  k = await cam('cone3d');
  api.check('phone, reduced motion: the camera moves at once', k.view === 'side' && !k.moving && near(k.camera[1], 0, 0.01), k);
  await api.tapOn(btn3d(4)); await api.sleep(150);
  api.check('phone, reduced motion: the wedge turns by 45 degrees a tap', (await fig('wedge')).state.dir === 45 && (await text(btn3d(4))) === '쐐기 45° 돌리기', (await fig('wedge')).state);
  await api.tapOn(btn3d(1)); await api.sleep(150);
  const h2 = (await cam('cone3d')).camera;
  b = await box('.fig3d[data-fig="cone3d"] .fig3d-stage');
  await api.touchDrag([b[0] + b[2] * 0.25, b[1] + b[3] * 0.85], [b[0] + b[2] * 0.7, b[1] + b[3] * 0.85], 10); await api.sleep(300);
  const t2 = (await cam('cone3d')).camera;
  api.check('phone: a sideways drag turns the 3D cone', Math.hypot(t2[0] - h2[0], t2[2] - h2[2]) > 0.3, { h2, t2 });
  await api.tapOn('.fig3d[data-fig="slope3d"] .fig3d-start button');
  api.check('phone: Rapier starts on request', await wait3d('slope3d'));
  await api.sleep(1200);
  r = await cam('slope3d');
  api.check('phone, reduced motion: the trial is computed at once and only its end is shown (20 degrees, mu 0.5: holds)', r.t >= 2.99 && r.slid < 0.02 && (await text('.fig3d[data-fig="slope3d"] .fig3d-readout')).includes('버팀'), r);
  await api.tapOn(`${S} [data-jump="above"]`); await api.sleep(1200);
  r = await cam('slope3d');
  api.check('phone, reduced motion: 27 degrees slides', r.deg === 27 && r.slid > 0.1 && (await text('.fig3d[data-fig="slope3d"] .fig3d-readout')).includes('미끄러짐'), r);
  for (const grip of [1.5, 3, 10]) {
    await api.tapOn(`${R} [data-grip="${grip}"]`);
    const named = await words('creep', 'creep');
    api.check(`phone: creep at ${grip} N, every line has its short name in the picture`, ['각뿔, 1', '원뿔, 1', '각뿔, 10', '원뿔, 10'].every((t) => named.includes(t)), named);
  }
  await api.tapOn(`${B} [data-grip="1.5"]`); await api.sleep(200);
  q = await fig('bench');
  api.check('phone, reduced motion: a grip button shows the end of the run at once', q.state.k === 100 && !q.state.playing && near(q.slip, D.sweep[4].elliptic, 1e-3), q);
  await api.ev("window.scrollTo({ top: 0, behavior: 'instant' })");
  const sum = await api.ev(`(() => { const r = document.querySelector('#toc-details > summary').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; })()`);
  api.check('phone: the contents bar starts closed', !(await api.ev("document.getElementById('toc-details').open")));
  await api.tap(sum[0], sum[1]);
  api.check('phone: a tap opens the contents', await api.ev("document.getElementById('toc-details').open"));
  const ln = await api.ev(`(() => { const r = document.querySelector('.toc a[href="#grip"]').getBoundingClientRect(); return [r.left + 20, r.top + r.height / 2]; })()`);
  await api.tap(ln[0], ln[1]); await api.sleep(700);
  const top2 = await api.ev("document.getElementById('grip').getBoundingClientRect().top");
  api.check('phone: a contents link closes the list and lands its heading below the bar', !(await api.ev("document.getElementById('toc-details').open")) && top2 > 40 && top2 < 100, top2);
  api.check('phone: no horizontal scroll after all of it', await api.ev('document.documentElement.scrollWidth <= innerWidth'));

  api.note('known setup warnings seen (see drive.js)', api.knownSeen());
  api.check('no console errors or warnings', !api.badLogs().length, api.badLogs());
};
