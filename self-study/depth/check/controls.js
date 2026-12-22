// Move every control of depth.html at least once with real mouse, key and touch events, and record what changes.
// usage (from the depth folder): node check/drive.js depth.html <empty scratch folder> check/controls.js
// Every line starts with "ok" or "FAIL"; the run ends with "FAILURES: []" and exit code 0 when all is well.
// Screenshots (d_ = 1280 px, p_ = 400 px, dd_ and pd_ = dark) and drive.json go into the scratch folder.
const KEYS = { right: ['ArrowRight', 'ArrowRight', 39], left: ['ArrowLeft', 'ArrowLeft', 37], pageUp: ['PageUp', 'PageUp', 33], home: ['Home', 'Home', 36], end: ['End', 'End', 35] };
module.exports = async (api) => {
  const { ev, note } = api;
  const text = (id) => ev(`document.getElementById(${JSON.stringify(id)}).textContent.trim()`);
  const val = (id) => ev(`document.getElementById(${JSON.stringify(id)}).value`);
  const focus = (id) => ev(`(() => { const e = document.getElementById(${JSON.stringify(id)}); e.scrollIntoView({ block: 'center', behavior: 'instant' }); e.focus(); return document.activeElement === e; })()`);
  const press = async (id, key, times) => { await focus(id); await api.key(...KEYS[key], times); return val(id); };
  const gripAt = (fig, name) => ev(`(() => { const g = [...document.querySelectorAll('[data-fig="${fig}"] .grab[data-drag="${name}"]')].pop(); g.scrollIntoView({ block: 'center', behavior: 'instant' }); const r = g.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; })()`);
  const expect = (label, ok, detail) => { note((ok ? 'ok   ' : 'FAIL ') + label, detail); if (!ok) failures.push(label); };
  const failures = [];

  // ---------------- desktop, light ----------------
  await api.view(1280, 900, false, false);
  // focus ring: a visible outline on a focused slider and button
  const ring = () => ev('(() => { const e = document.activeElement; const c = getComputedStyle(e); return e.tagName + "#" + (e.id || e.textContent.trim()) + " outline " + c.outlineStyle + " " + c.outlineWidth + " " + c.outlineColor; })()');
  await press('ray-s', 'right', 1);
  const ringSlider = await ring();
  await press('ray-s', 'left', 1);
  await focus('cir-mark');
  await api.key('Tab', 'Tab', 9, 1);
  const ringButton = await ring();
  expect('focus ring on a slider and on a button', /solid 2px/.test(ringSlider) && /BUTTON.*solid 2px/.test(ringButton), { ringSlider, ringButton });

  // section 2: the point on the ray
  const before2 = [await text('ray-cam'), await text('ray-sh'), await text('ray-mark')];
  const v2 = await press('ray-s', 'right', 5);
  const after2 = [await text('ray-cam'), await text('ray-sh'), await text('ray-mark')];
  expect('ray slider, 5 x ArrowRight', v2 === '1.1' && after2[0] !== before2[0] && after2[1] !== before2[1] && after2[2] === before2[2], { v2, before2, after2 });
  let g = await gripAt('ray', 'probe');
  await api.drag(g, [g[0] - 150, g[1] - 10]);
  const v2b = await val('ray-s');
  expect('ray point dragged with the mouse', Number(v2b) < 0.85 && (await text('ray-mark')) === before2[2], { v2b, cam: await text('ray-cam'), sh: await text('ray-sh') });
  await api.shotOf('[data-fig="ray"]', 'd_ray_moved');

  // section 3: presets, slider, grip, hover
  for (const [set, name] of [['0', 'through'], ['tangent', 'tangent'], ['215', 'miss'], ['class', 'classlike'], ['120', 'first']]) {
    await api.click(`[data-fig="circle"] button[data-set="${set}"]`);
    note('circle preset ' + name, { status: await text('cir-status'), mark: await text('cir-mark-out'), len: await text('cir-len'), h: await text('cir-h'), s: await text('cir-s'), gap: await text('cir-gap'), arm: await text('cir-arm'), tri: await text('tri-read') });
    if (name !== 'first') await api.shotOf('[data-fig="circle"]', 'd_circle_' + name);
  }
  const v3 = await press('cir-mark', 'left', 3);
  expect('circle slider, 3 x ArrowLeft', v3 === '117', { v3, gap: await text('cir-gap') });
  await press('cir-mark', 'end', 1);
  expect('circle slider End: no crossing', (await text('cir-s')) === '없음', { mark: await text('cir-mark-out'), status: await text('cir-status') });
  await ev(`(() => { const i = document.getElementById('cir-mark'); i.value = 189; i.dispatchEvent(new Event('input')); })()`);
  expect('circle slider at 189 snaps to the touch', (await text('cir-status')).includes('닿습니다'), { mark: await text('cir-mark-out'), gap: await text('cir-gap'), arm: await text('cir-arm') });
  await api.click('[data-fig="circle"] button[data-set="120"]');
  g = await gripAt('circle', 'elbow');
  await api.drag(g, [g[0] - 10, g[1] + 60]);
  const v3b = await val('cir-mark');
  expect('circle grip dragged down', Number(v3b) < 100, { v3b, status: await text('cir-status') });
  const gc = await api.center('[data-fig="circle"] [data-role="graph"] svg');
  await api.mouse('mouseMoved', gc[0] + 40, gc[1]);
  await api.sleep(150);
  expect('graph hover shows a tip', await ev('!!document.querySelector(\'[data-fig="circle"] [data-role="graph"] .tip\')'), await ev('(document.querySelector(\'[data-fig="circle"] [data-role="graph"] .tip text\') || {}).textContent'));
  await api.shotOf('[data-fig="circle"] [data-role="graph"]', 'd_circle_graph_hover');
  await api.mouse('mouseMoved', 5, 5);
  await api.click('[data-fig="circle"] button[data-set="120"]');

  // section 4: sliders, poses, reset, grips
  const st4 = await text('arm-status');
  const v4 = await press('arm-wrist', 'right', 45);
  expect('arm wrist slider to 200: two poses left', v4 === '200' && (await text('arm-status')).includes('2개입니다'), { v4, status: await text('arm-status'), rows: await ev('document.querySelectorAll("#arm-table tr").length'), disabled: await ev('[...document.querySelectorAll("#arm-poses button[data-pose]")].filter((b) => b.disabled).map((b) => b.dataset.pose)') });
  await api.shotOf('[data-fig="arm"]', 'd_arm_two');
  await api.click('[data-fig="arm"] button[data-pose="1-2"]');
  expect('pose 1-2 chosen', (await ev('document.querySelector(\'#arm-poses button[data-pose="1-2"]\').getAttribute("aria-pressed")')) === 'true', { dim: await ev('document.querySelectorAll(\'[data-fig="arm"] [data-role="side"] .dim\').length') });
  await api.shotOf('[data-fig="arm"]', 'd_arm_pose12');
  await press('arm-wrist', 'end', 1);
  expect('arm wrist slider End: no pose', (await text('arm-status')).includes('0개'), { status: await text('arm-status'), sel: await ev('document.querySelector(\'#arm-poses button[aria-pressed="true"]\').dataset.pose') });
  await api.shotOf('[data-fig="arm"]', 'd_arm_none');
  await api.click('[data-fig="arm"] button[data-reset]');
  expect('arm reset', (await text('arm-status')) === st4, { e: await val('arm-elbow'), w: await val('arm-wrist') });
  const v4e = await press('arm-elbow', 'pageUp', 2);
  expect('arm elbow slider, 2 x PageUp', Number(v4e) > 60, { v4e, status: await text('arm-status') });
  await api.click('[data-fig="arm"] button[data-reset]');
  g = await gripAt('arm', 'wrist');
  await api.drag(g, [g[0] - 5, g[1] - 50]);
  const v4w = await val('arm-wrist');
  expect('arm wrist grip dragged up', Number(v4w) > 160, { v4w, status: await text('arm-status') });
  g = await gripAt('arm', 'elbow');
  await api.drag(g, [g[0], g[1] - 40]);
  expect('arm elbow grip dragged up', Number(await val('arm-elbow')) > 70, { e: await val('arm-elbow'), status: await text('arm-status') });
  await api.shotOf('[data-fig="arm"]', 'd_arm_dragged');
  await api.click('[data-fig="arm"] button[data-reset]');
  await api.click('[data-fig="arm"] button[data-pose="2-2"]');
  await api.shotOf('[data-fig="arm"]', 'd_arm_pose22');
  await api.click('[data-fig="arm"] button[data-pose="all"]');

  // section 5: the push graph
  for (const set of ['0', 'gap', '30']) {
    await api.click(`[data-fig="push"] button[data-push="${set}"]`);
    note('push ' + set, { out: await text('push-out'), px: await text('push-px'), cam: await text('push-cam'), sh: await text('push-sh') });
    if (set === 'gap') await api.shotOf('[data-fig="push"]', 'd_push_gap');
  }
  const v5 = await press('push', 'left', 4);
  expect('push slider, 4 x ArrowLeft', v5 === '28', { v5, sh: await text('push-sh') });
  await api.click('[data-fig="push"] button[data-push="30"]');

  // section 5: the 3D sketch
  const viewLabels = {};
  for (const name of ['front', 'top', 'second']) {
    await api.click(`[data-fig="view"] button[data-view="${name}"]`);
    viewLabels[name] = await ev('[...document.querySelectorAll(\'[data-fig="view"] [data-role="view"] text\')].map((t) => t.textContent).join(" | ")');
    note('view ' + name, { status: await text('view-status'), az: await text('view-az-out'), el: await text('view-el-out'), labels: viewLabels[name] });
    await api.shotOf('[data-fig="view"] [data-role="view"]', 'd_view_' + name);
  }
  expect('from the front camera the four poses fall on one arm', viewLabels.front.includes('팔꿈치 1과 2') && viewLabels.front.includes('손목 넷 모두'), viewLabels.front);
  expect('from the second camera every candidate has its own label', ['팔꿈치 1', '팔꿈치 2', '1-1', '1-2', '2-1', '2-2'].every((t) => viewLabels.second.split(' | ').includes(t)), viewLabels.second);
  const v6 = await press('cam2-phi', 'left', 60);
  expect('second camera slider to 30', v6 === '30', { v6, gap: await text('cam2-gap'), status: await text('view-status'), row: await ev('document.querySelector("#px-table tr:nth-child(2)").textContent') });
  await press('cam2-phi', 'home', 1);
  expect('second camera at 0: no gap, same pixels', (await text('cam2-gap')).includes('0.00픽셀'), { gap: await text('cam2-gap'), row: await ev('document.querySelector("#px-table tr:nth-child(2)").textContent'), row3: await ev('document.querySelector("#px-table tr:nth-child(3)").textContent') });
  await api.shotOf('[data-fig="view"]', 'd_view_phi0');
  await press('cam2-phi', 'end', 1);
  const azBefore = await text('view-az-out');
  const vc = await api.center('[data-fig="view"] [data-role="view"] svg');
  await api.drag(vc, [vc[0] + 120, vc[1] + 40]);
  expect('3D sketch turned with the mouse', (await text('view-az-out')) !== azBefore && (await text('view-status')).includes('직접'), { az: await text('view-az-out'), el: await text('view-el-out'), status: await text('view-status') });
  await api.shotOf('[data-fig="view"] [data-role="view"]', 'd_view_free');
  const v6a = await press('view-az', 'right', 10), v6e = await press('view-el', 'right', 10);
  note('view sliders by keys', { v6a, v6e, az: await text('view-az-out'), el: await text('view-el-out') });
  const cc = await api.center('[data-fig="view"] [data-role="gapchart"] svg');
  await api.mouse('mouseMoved', cc[0], cc[1]);
  await api.sleep(150);
  expect('gap chart hover shows a tip', await ev('!!document.querySelector(\'[data-fig="view"] [data-role="gapchart"] .tip\')'), await ev('(document.querySelector(\'[data-fig="view"] [data-role="gapchart"] .tip text\') || {}).textContent'));
  await api.mouse('mouseMoved', 5, 5);
  await api.click('[data-fig="view"] button[data-view="second"]');

  // questions and contents rail
  await api.click('details.quiz summary');
  expect('first question opens', await ev('document.querySelector("details.quiz").open'), '');
  await api.shotOf('details.quiz', 'd_quiz_open');
  await ev('document.querySelector(\'#toc-list a[href="#code"]\').click()');
  let top6 = null;                               // the scroll is smooth: wait until the heading stops moving
  for (let i = 0; i < 30; i++) { await api.sleep(200); const t = await ev('document.getElementById("code").getBoundingClientRect().top'); if (t === top6) break; top6 = t; }
  expect('contents link scrolls to section 6', Math.abs(top6) < 120, { top: top6, on: await ev('document.querySelector("#toc-list a.on").textContent') });
  await api.shot('d_section6');

  // ---------------- phone, light, touch ----------------
  await api.view(400, 860, true, false);
  g = await gripAt('circle', 'elbow');
  const y0 = await ev('scrollY');
  await api.touchDrag(g, [g[0] - 6, g[1] + 34]);
  expect('phone: circle grip dragged by touch, page did not scroll', Number(await val('cir-mark')) < 110 && Math.abs((await ev('scrollY')) - y0) < 2, { mark: await val('cir-mark'), scrolled: (await ev('scrollY')) - y0 });
  await api.shotOf('[data-fig="circle"] [data-role="side"]', 'p_circle_touch');
  g = await gripAt('arm', 'wrist');
  const y0b = await ev('scrollY');
  await api.touchDrag(g, [g[0] - 4, g[1] - 30]);
  expect('phone: wrist grip dragged by touch, page did not scroll', Number(await val('arm-wrist')) > 165 && Math.abs((await ev('scrollY')) - y0b) < 2, { w: await val('arm-wrist'), scrolled: (await ev('scrollY')) - y0b, status: await text('arm-status') });
  g = await gripAt('ray', 'probe');
  const y0c = await ev('scrollY'), s0c = await val('ray-s');
  await api.touchDrag(g, [g[0] + 60, g[1] - 12]);
  expect('phone: ray point dragged by touch, page did not scroll', (await val('ray-s')) !== s0c && Math.abs((await ev('scrollY')) - y0c) < 2, { s0c, s: await val('ray-s'), scrolled: (await ev('scrollY')) - y0c });
  await api.shotOf('[data-fig="arm"]', 'p_arm_touch');
  const pv = await api.center('[data-fig="view"] [data-role="view"] svg');
  const az0 = await text('view-az-out');
  await api.touchDrag(pv, [pv[0] + 90, pv[1]]);
  expect('phone: 3D sketch turned by a sideways touch', (await text('view-az-out')) !== az0, { az0, az: await text('view-az-out') });
  await api.shotOf('[data-fig="view"] [data-role="view"]', 'p_view_turned');
  const y1 = await ev('scrollY'), el0 = await text('view-el-out');
  const pv2 = await api.center('[data-fig="view"] [data-role="view"] svg');
  const y1b = await ev('scrollY');
  await api.touchDrag(pv2, [pv2[0], pv2[1] - 160], 10);
  await api.sleep(400);
  expect('phone: an up-and-down touch on the 3D sketch scrolls the page', (await ev('scrollY')) - y1b > 60 && (await text('view-el-out')) === el0, { scrolled: (await ev('scrollY')) - y1b, el0, el: await text('view-el-out') });
  await api.click('[data-fig="view"] button[data-view="front"]');
  await api.shotOf('[data-fig="view"]', 'p_view_front');
  await api.click('[data-fig="view"] button[data-view="top"]');
  await api.shotOf('[data-fig="view"] [data-role="view"]', 'p_view_top');
  await api.shotOf('[data-fig="push"]', 'p_push');
  await api.shotOf('[data-fig="ray"]', 'p_ray');
  note('phone: page scroll width', await ev('document.documentElement.scrollWidth + " / " + document.documentElement.clientWidth'));

  // ---------------- dark ----------------
  await api.view(1280, 900, false, true);
  await api.shotOf('[data-fig="arm"]', 'dd_arm');
  await api.shotOf('[data-fig="circle"]', 'dd_circle');
  await api.view(400, 860, true, true);
  await api.shotOf('[data-fig="still"]', 'pd_still');
  await api.shotOf('[data-fig="view"]', 'pd_view');
  await api.shotOf('[data-fig="push"]', 'pd_push');
  note('FAILURES', failures);
  if (failures.length) throw new Error(failures.length + ' expectation(s) failed');
};
