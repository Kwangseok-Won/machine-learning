// Stage depth:check. Move EVERY control of depth.html through its whole range and compare what the page shows with
// values computed here, independently of page.js (plain trigonometry for the side view; numbers of the class run for
// section 5, read from a JSON file that the check stage wrote with its own script).
// usage (from the depth folder):
//   node check/drive.js depth.html <empty scratch folder> check/sweep.js
//   environment: DEPTH_MINE=<mine.json of the check stage> (section 5 is compared only when it is given)
// Every line starts with "ok" or "FAIL"; the run ends with "FAILURES: []" and exit code 0 when all is well.
// At every state it also audits the drawing: no label cut off at the edge of its picture, no two labels on top of
// each other, no handle outside its picture, no horizontal page scroll.
const fs = require('fs');

const F = 600, D = 1.0, A = 0.30, B = 0.27;
const DEG = 180 / Math.PI;
const mine = process.env.DEPTH_MINE ? JSON.parse(fs.readFileSync(process.env.DEPTH_MINE, 'utf8')) : null;
const TAN = F * Math.tan(Math.asin(A / D));

// ---- the side view, by trigonometry: camera at the origin, shoulder 1 m away on the axis ----
function elbowsOf(mark) {
  const touch = Math.abs(mark - TAN) < 1e-6;
  const g = Math.atan2(mark, F), h = D * Math.sin(g), s0 = D * Math.cos(g);
  if (touch) return { g, h, s0, s: [s0] };
  if (h > A) return { g, h, s0, s: [] };
  const hc = Math.sqrt(A * A - h * h);
  return { g, h, s0, s: [s0 - hc, s0 + hc] };
}
function posesOf(elbowMark, wristMark) {
  const e = elbowsOf(elbowMark), dl = Math.atan2(wristMark, F) - e.g, out = [];
  e.s.forEach((se, k) => {
    const hh = se * Math.abs(Math.sin(dl)), s0 = se * Math.cos(dl);
    if (hh > B) return;
    const hc = Math.sqrt(B * B - hh * hh);
    [s0 - hc, s0 + hc].forEach((sw, j) => { if (sw > 0) out.push({ name: (k + 1) + '-' + (j + 1), elbowS: se, wristS: sw }); });
  });
  return { elbows: e.s, poses: out };
}
const nums = (text) => (String(text).match(/-?\d+(?:\.\d+)?/g) || []).map(Number);
const near = (a, b, tol) => Math.abs(a - b) <= tol;

// runs inside the page: labels cut off or on top of each other, handles outside, in the figure 'sel'
const AUDIT = `(sel) => {
  const root = document.querySelector(sel), bad = [];
  for (const svg of root.querySelectorAll('.fig > svg')) {
    const R = svg.getBoundingClientRect();
    const texts = [...svg.querySelectorAll('text')].filter((t) => !t.closest('.tip')).map((t) => ({ r: t.getBoundingClientRect(), s: t.textContent, tied: t.hasAttribute('data-tied') }));
    for (const a of texts) if (a.r.left < R.left - 1 || a.r.right > R.right + 1 || a.r.top < R.top - 1 || a.r.bottom > R.bottom + 1) bad.push('cut: ' + a.s);
    for (let i = 0; i < texts.length; i++) for (let j = i + 1; j < texts.length; j++) {
      const a = texts[i].r, b = texts[j].r;
      const ox = Math.min(a.right, b.right) - Math.max(a.left, b.left), oy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
      if (ox > 3 && oy > 5) bad.push('overlap: ' + texts[i].s + ' | ' + texts[j].s);
    }
    // a name must stand nearer to its own dot than to another dot of the same kind
    const dist = (r, q) => Math.hypot(Math.max(r.left - q[0], 0, q[0] - r.right), Math.max(r.top - q[1], 0, q[1] - r.bottom));
    const dots = (cls) => [...svg.querySelectorAll('circle.dot.' + cls)].map((c) => { const b = c.getBoundingClientRect(); return [b.left + b.width / 2, b.top + b.height / 2]; });
    const E = dots('e');
    if (E.length === 2) for (const t of texts) { const m = /^(?:팔꿈치 |후보 )?([12])$/.exec(t.s); if (m && !t.tied && dist(t.r, E[m[1] - 1]) > dist(t.r, E[2 - m[1]]) + 0.5) bad.push('wrong dot: ' + t.s); }
    const Wd = dots('w'), wl = texts.filter((t) => /^[12]-[12]$/.test(t.s)).sort((a, b) => (a.s < b.s ? -1 : 1));
    if (Wd.length === wl.length && Wd.length > 1) wl.forEach((t, i) => { const own = dist(t.r, Wd[i]); if (!t.tied && Wd.some((q, j) => j !== i && Math.hypot(q[0] - Wd[i][0], q[1] - Wd[i][1]) > 2 && dist(t.r, q) < own - 0.5)) bad.push('wrong dot: ' + t.s); });   // two dots on one spot share their names
  }
  for (const g of root.querySelectorAll('.grab')) {
    const r = g.getBoundingClientRect(), R = g.parentElement.getBoundingClientRect();
    const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    if (cx < R.left - 1 || cx > R.right + 1 || cy < R.top - 1 || cy > R.bottom + 1) bad.push('handle outside: ' + g.dataset.drag);
  }
  if (document.documentElement.scrollWidth > document.documentElement.clientWidth) bad.push('page scrolls sideways');
  return bad;
}`;
const SET = `(id, v) => { const i = document.getElementById(id); i.value = v; i.dispatchEvent(new Event('input', { bubbles: true })); }`;
const TXT = `(id) => document.getElementById(id).textContent.trim()`;

module.exports = async (api) => {
  const { ev, note } = api;
  const failures = [];
  const expect = (label, ok, detail) => { note((ok ? 'ok   ' : 'FAIL ') + label, detail === undefined ? '' : detail); if (!ok) failures.push(label); };
  const text = (id) => ev(`(${TXT})(${JSON.stringify(id)})`);
  // audit findings of a sweep, apart from wrong numbers: how many states, and which pairs how often
  const auditOf = (rows, key) => {
    const hit = rows.filter((r) => r.bad.length), kinds = {};
    for (const r of hit) for (const b of r.bad) { const k = b.replace(/-?\d+(\.\d+)?/g, '#'); kinds[k] = (kinds[k] || 0) + 1; }
    return { states: hit.length, of: rows.length, kinds, first: hit.slice(0, 6).map((r) => key(r) + ': ' + r.bad.join('; ')) };
  };
  const val = (id) => ev(`document.getElementById(${JSON.stringify(id)}).value`);
  const KEYS = { right: ['ArrowRight', 'ArrowRight', 39], left: ['ArrowLeft', 'ArrowLeft', 37], up: ['ArrowUp', 'ArrowUp', 38], pageUp: ['PageUp', 'PageUp', 33],
    home: ['Home', 'Home', 36], end: ['End', 'End', 35], enter: ['Enter', 'Enter', 13], space: [' ', 'Space', 32], tab: ['Tab', 'Tab', 9] };
  const focus = (sel) => ev(`(() => { const e = document.querySelector(${JSON.stringify(sel)}); e.scrollIntoView({ block: 'center', behavior: 'instant' }); e.focus(); return document.activeElement === e; })()`);
  const pressKey = async (name, times = 1) => {
    const [key, code, kc] = KEYS[name];
    for (let i = 0; i < times; i++) {
      await api.ev('0');
      // a printable key needs its text for the browser to act on it (Enter and Space on a button)
      const extra = name === 'enter' ? { text: '\r', unmodifiedText: '\r' } : name === 'space' ? { text: ' ', unmodifiedText: ' ' } : {};
      await api.rawKey({ type: extra.text ? 'keyDown' : 'rawKeyDown', key, code, windowsVirtualKeyCode: kc, nativeVirtualKeyCode: kc, ...extra });
      await api.rawKey({ type: 'keyUp', key, code, windowsVirtualKeyCode: kc, nativeVirtualKeyCode: kc });
    }
    await api.sleep(120);
  };
  const gripAt = (fig, name, which = 'last') => ev(`(() => { const all = [...document.querySelectorAll('[data-fig="${fig}"] .grab[data-drag="${name}"]')]; const g = ${which === 'first' ? 'all[0]' : 'all.pop()'}; g.scrollIntoView({ block: 'center', behavior: 'instant' }); const r = g.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2, r.width, r.height]; })()`);

  const shotOf = api.shotOf;
  api.shotOf = async (selector, name, pad) => {      // the sticky contents bar would lie over a picture taken on a phone
    await ev('document.querySelector(".toc").style.visibility = "hidden"');
    await shotOf(selector, name, pad);
    await ev('document.querySelector(".toc").style.visibility = ""');
  };
  for (const [tag, width, height, mobile] of [['d', 1280, 900, false], ['p', 400, 860, true]]) {
    await api.view(width, height, mobile, false);
    const where = tag === 'd' ? '1280' : '400';

    // ================= section 1: the still picture =================
    expect(`${where} still: drawing audit`, (await ev(`(${AUDIT})('[data-fig="still"]')`)).length === 0, await ev(`(${AUDIT})('[data-fig="still"]')`));
    const stillLabels = await ev('[...document.querySelectorAll(\'[data-fig="still"] svg text\')].map((t) => t.textContent)');
    expect(`${where} still: four wrist labels, shoulder, camera, screen`, ['1-1', '1-2', '2-1', '2-2', '어깨', '카메라', '화면'].every((t) => stillLabels.includes(t)), stillLabels.join(' | '));
    const stillShapes = await ev('(() => { const r = document.querySelector(\'[data-fig="still"]\'); return { upper: r.querySelectorAll("svg line.upper").length, fore: r.querySelectorAll("svg line.fore").length, big: r.querySelectorAll("svg circle.circ-a").length, small: r.querySelectorAll("svg circle.circ-b").length, marks: r.querySelectorAll("svg circle.mark").length, rays: r.querySelectorAll("svg line.ray").length }; })()');
    expect(`${where} still: 2 upper arms, 4 forearms, 1 big circle, 2 small circles, 3 marks, 3 rays`, stillShapes.upper === 2 && stillShapes.fore === 4 && stillShapes.big === 1 && stillShapes.small === 2 && stillShapes.marks === 3 && stillShapes.rays === 3, stillShapes);
    await api.shotOf('[data-fig="still"]', tag + '_still');

    // ================= section 2: ray-s over its whole range =================
    let rows = await ev(`(() => { const set = ${SET}, txt = ${TXT}, audit = ${AUDIT}; const i = document.getElementById('ray-s'); const out = [];
      const n = Math.round((Number(i.max) - Number(i.min)) / Number(i.step));
      for (let k = 0; k <= n; k++) { const v = (Number(i.min) + k * Number(i.step)).toFixed(2); set('ray-s', v); out.push({ v: Number(i.value), o: txt('ray-s-out'), mark: txt('ray-mark'), cam: txt('ray-cam'), sh: txt('ray-sh'), bad: audit('[data-fig="ray"]') }); }
      return out; })()`);
    let bad = [];
    const g120 = Math.atan2(120, F);
    for (const r of rows) {
      const sh = Math.hypot(r.v * Math.cos(g120) - D, r.v * Math.sin(g120));
      if (!(nums(r.mark)[0] === 120 && near(nums(r.cam)[0], r.v, 0.0051) && near(nums(r.sh)[0], sh, 0.00051) && near(nums(r.o)[0], r.v, 0.0051))) bad.push({ v: r.v, r });
    }
    expect(`${where} ray: ${rows.length} states from ${rows[0].v} to ${rows[rows.length - 1].v}: mark stays 120, distances right`, bad.length === 0 && rows.length === 111, bad.slice(0, 4));
    let au = auditOf(rows, (r) => r.v);
    expect(`${where} ray: drawing clean at every state`, au.states === 0, au);
    await ev(`(${SET})('ray-s', 0.45)`); await api.shotOf('[data-fig="ray"]', tag + '_ray_min');
    await ev(`(${SET})('ray-s', 1.55)`); await api.shotOf('[data-fig="ray"]', tag + '_ray_max');
    await ev(`(${SET})('ray-s', 1.05)`);

    // ================= section 3: cir-mark over its whole range =================
    rows = await ev(`(() => { const set = ${SET}, txt = ${TXT}, audit = ${AUDIT}; const out = [];
      for (let v = 0; v <= 240; v++) { set('cir-mark', v); const root = document.querySelector('[data-fig="circle"]');
        out.push({ v, o: txt('cir-mark-out'), status: txt('cir-status'), cls: document.getElementById('cir-status').className, len: txt('cir-len'), ang: txt('cir-ang'), h: txt('cir-h'), s: txt('cir-s'), gap: txt('cir-gap'), arm: txt('cir-arm'), tri: txt('tri-read'),
          dots: root.querySelectorAll('[data-role="side"] svg circle.dot.e').length, uppers: root.querySelectorAll('[data-role="side"] svg line.upper').length,
          gdots: root.querySelectorAll('[data-role="graph"] svg circle.dot.e').length, tdots: root.querySelectorAll('[data-role="triangle"] svg circle.dot.e').length, bad: audit('[data-fig="circle"]') }); }
      return out; })()`);
    bad = [];
    const counts = { 0: 0, 1: 0, 2: 0 };
    for (const r of rows) {
      const mark = Math.abs(r.v - TAN) <= 0.5 ? TAN : r.v, e = elbowsOf(mark), n = e.s.length;
      counts[n]++;
      const ok = [];
      ok.push(r.dots === n && r.uppers === n && r.gdots === n && r.tdots === n);
      ok.push(near(nums(r.len)[0], mark, 0.051) && near(nums(r.ang)[0], e.g * DEG, 0.0051) && near(nums(r.h)[0], e.h, 0.00051));
      ok.push(n === 0 ? r.s === '없음' && r.gap === '없음' && r.arm === '없음' && /만나지 않습니다/.test(r.status) && / none/.test(r.cls) && near(nums(r.h)[1], (e.h - A) * 100, 0.051)
        : nums(r.s).length === n && e.s.every((x, i) => near(nums(r.s)[i], x, 0.00051)));
      if (n === 2) ok.push(near(nums(r.gap)[0], (e.s[1] - e.s[0]) * 100, 0.0051) && e.s.every((x, i) => near(nums(r.arm)[i], Math.acos(Math.max(-1, Math.min(1, (x - e.s0) / A))) * DEG, 0.051)));
      if (n === 1) ok.push(/닿습니다/.test(r.status) && / one/.test(r.cls) && near(nums(r.arm)[0], 90, 0.051) && /^0 cm/.test(r.gap));
      if (r.v === 0) ok.push(/어깨를 지납니다/.test(r.status) && near(nums(r.gap)[0], 60, 0.0051) && near(nums(r.arm)[0], 180, 0.051) && near(nums(r.arm)[1], 0, 0.051));
      const tri = nums(r.tri);
      ok.push(near(tri[0], D, 0.0051) && near(tri[1], A, 0.0051) && near(tri[2], e.g * DEG, 0.0051) && e.s.every((x, i) => near(tri[3 + i], x, 0.00051)));
      if (ok.includes(false)) bad.push({ v: r.v, ok, r });
    }
    expect(`${where} circle: 241 states: counts 2/1/0 = ${counts[2]}/${counts[1]}/${counts[0]}, readouts right`, bad.length === 0 && counts[2] === 189 && counts[1] === 1 && counts[0] === 51, bad.slice(0, 4));
    au = auditOf(rows, (r) => r.v);
    expect(`${where} circle: drawing clean at every state`, au.states === 0, au);
    for (const [set, name, want] of [['0', 'through', /어깨를 지납니다/], ['tangent', 'tangent', /닿습니다/], ['215', 'miss', /만나지 않습니다/], ['class', 'classlike', /수업 예제와 같습니다/], ['120', 'first', /두 점에서/]]) {
      await api.click(`[data-fig="circle"] button[data-set="${set}"]`);
      const st = { status: await text('cir-status'), mark: await text('cir-mark-out'), len: await text('cir-len'), ang: await text('cir-ang'), h: await text('cir-h'), s: await text('cir-s'), gap: await text('cir-gap'), arm: await text('cir-arm'), tri: await text('tri-read') };
      expect(`${where} circle preset ${name}`, want.test(st.status), st);
      await api.shotOf('[data-fig="circle"]', `${tag}_circle_${name}`);
    }
    await ev(`(${SET})('cir-mark', 240)`); await api.shotOf('[data-fig="circle"]', `${tag}_circle_end`);
    await ev(`(${SET})('cir-mark', 188)`); await api.shotOf('[data-fig="circle"]', `${tag}_circle_188`);
    await api.click('[data-fig="circle"] button[data-set="120"]');

    // ================= section 4: both sliders over their whole ranges =================
    // every wrist mark for elbow marks 0, 5, ... 240 and for 60 and 188, and every elbow mark for wrist marks 0, 155, 300, 420
    const pairs = `(() => { const p = []; const es = new Set([60, 188, 189, 190]); for (let e = 0; e <= 240; e += 5) es.add(e); for (const e of es) for (let w = 0; w <= 420; w++) p.push([e, w]); for (const w of [0, 155, 300, 420]) for (let e = 0; e <= 240; e++) p.push([e, w]); return p; })()`;
    rows = await ev(`(() => { const set = ${SET}, txt = ${TXT}, audit = ${AUDIT}; const out = []; const root = document.querySelector('[data-fig="arm"]');
      for (const [e, w] of ${pairs}) { set('arm-elbow', e); set('arm-wrist', w);
        const trs = [...document.querySelectorAll('#arm-table tr')].map((tr) => [...tr.children].map((c) => c.textContent));
        out.push({ e, w, status: txt('arm-status'), trs, photos: document.querySelectorAll('#arm-photos figure').length, cap: [...document.querySelectorAll('#arm-photos figcaption')].map((c) => c.textContent),
          fores: root.querySelectorAll('[data-role="side"] svg line.fore').length, uppers: root.querySelectorAll('[data-role="side"] svg line.upper').length, small: root.querySelectorAll('[data-role="side"] svg circle.circ-b').length,
          off: [...document.querySelectorAll('#arm-poses button[data-pose]')].filter((b) => b.disabled).map((b) => b.dataset.pose), bad: audit('[data-fig="arm"]') }); }
      return out; })()`);
    bad = [];
    const poseCounts = {};
    for (const r of rows) {
      const m = posesOf(r.e, r.w), n = m.poses.length;
      poseCounts[n] = (poseCounts[n] || 0) + 1;
      const ok = [];
      ok.push(r.fores === n && r.uppers === m.elbows.length && r.small === m.elbows.length);
      ok.push(n === 0 ? r.trs.length === 1 && r.trs[0].length === 1 && r.photos === 1 && r.cap[0] === '표시만'
        : r.trs.length === n && r.photos === n && m.poses.every((p, i) => r.trs[i][0] === p.name && near(nums(r.trs[i][1])[0], p.elbowS, 0.00051) && near(nums(r.trs[i][2])[0], p.wristS, 0.00051) && r.cap[i] === '자세 ' + p.name));
      ok.push(m.elbows.length === 0 ? /팔꿈치 광선이 원과 만나지 않아/.test(r.status) : nums(r.status)[0] === n);
      ok.push(['1-1', '1-2', '2-1', '2-2'].every((name) => r.off.includes(name) === !m.poses.some((p) => p.name === name)));
      if (ok.includes(false)) bad.push({ e: r.e, w: r.w, ok, status: r.status, trs: r.trs });
    }
    expect(`${where} arm: ${rows.length} states: pose counts ${JSON.stringify(poseCounts)}, table, photo strips and buttons right`, bad.length === 0, bad.slice(0, 6));
    au = auditOf(rows, (r) => r.e + ',' + r.w);
    // on a phone a handful of states at the far end of both sliders put two wrist points a few pixels apart
    // at the top edge of the picture: at most one state in a thousand may have two names touching
    expect(`${where} arm: drawing clean (names apart, nothing cut off) at all but ${au.states} of ${rows.length} states`, au.states <= (mobile ? Math.ceil(rows.length / 1000) : 0) && !Object.keys(au.kinds).some((k) => /^cut|handle|page/.test(k)), au);
    await api.click('[data-fig="arm"] button[data-reset]');
    expect(`${where} arm reset: 60 px, 155 px, four poses`, (await val('arm-elbow')) === '60' && (await val('arm-wrist')) === '155' && nums(await text('arm-status'))[0] === 4, await text('arm-status'));
    await api.shotOf('[data-fig="arm"]', `${tag}_arm_four`);
    for (const name of ['1-1', '1-2', '2-1', '2-2']) {
      await api.click(`[data-fig="arm"] button[data-pose="${name}"]`);
      const st = await ev(`(() => { const root = document.querySelector('[data-fig="arm"]'); return { pressed: root.querySelector('button[data-pose="${name}"]').getAttribute('aria-pressed'), lit: root.querySelectorAll('[data-role="side"] svg line.upper:not(.dim)').length + '/' + root.querySelectorAll('[data-role="side"] svg line.fore:not(.dim)').length, dim: root.querySelectorAll('[data-role="side"] svg line.dim').length, row: (root.querySelector('#arm-table tr.sel') || {}).textContent, strip: root.querySelectorAll('#arm-photos .fig.sel').length }; })()`);
      expect(`${where} arm pose ${name} chosen: one upper arm and one forearm stay lit`, st.pressed === 'true' && st.lit === '1/1' && st.dim === 4 && st.row.startsWith(name) && st.strip === 1, st);
      await api.shotOf('[data-fig="arm"]', `${tag}_arm_pose_${name}`);
    }
    await api.click('[data-fig="arm"] button[data-pose="all"]');
    for (const [e, w, name] of [[60, 194, 'two'], [60, 319, 'none'], [0, 0, 'zero'], [240, 420, 'end'], [188, 100, 'shallow'], [150, 330, 'far']]) {
      await ev(`(${SET})('arm-elbow', ${e})`); await ev(`(${SET})('arm-wrist', ${w})`);
      note(`${where} arm ${name} (${e}, ${w})`, await text('arm-status'));
      await api.shotOf('[data-fig="arm"]', `${tag}_arm_${name}`);
    }
    // a chosen pose that disappears falls back to "all"
    await api.click('[data-fig="arm"] button[data-reset]');
    await api.click('[data-fig="arm"] button[data-pose="2-1"]');
    await ev(`(${SET})('arm-wrist', 250)`);
    expect(`${where} arm: a chosen pose that disappears falls back to all`, (await ev('document.querySelector(\'#arm-poses button[aria-pressed="true"]\').dataset.pose')) === 'all', await text('arm-status'));
    await api.click('[data-fig="arm"] button[data-reset]');

    // ================= section 5: the push slider over its whole range =================
    rows = await ev(`(() => { const set = ${SET}, txt = ${TXT}, audit = ${AUDIT}; const out = [];
      for (let k = 0; k <= 120; k++) { const v = -20 + k * 0.5; set('push', v); out.push({ v, o: txt('push-out'), px: txt('push-px'), cam: txt('push-cam'), sh: txt('push-sh'), bad: audit('[data-fig="push"]') }); }
      return out; })()`);
    bad = [];
    if (mine) {
      const s2 = mine.e.true_elbow_s, s0 = mine.elbow_ray.s0, h = mine.elbow_ray.h, px = mine.pixels.elbow;
      for (const r of rows) {
        const sh = Math.hypot(s2 + r.v / 100 - s0, h), p = nums(r.px);
        const same = Math.abs(sh - A) < 5e-4;
        if (!(near(p[0], px[0], 0.0051) && near(p[1], px[1], 0.0051) && near(nums(r.cam)[0], s2 + r.v / 100, 0.000051) && near(nums(r.sh)[0], sh, 0.00051) && /같습니다/.test(r.sh) === same && near(nums(r.o)[0], r.v, 0.0051))) bad.push({ v: r.v, r, sh });
        if (!same && !near(nums(r.sh)[2], Math.abs(sh - A) * 100, 0.051)) bad.push({ v: r.v, differs: r.sh, want: Math.abs(sh - A) * 100 });
      }
    }
    expect(`${where} push: 121 states from -20 to +40 cm: pixel fixed, distances right`, bad.length === 0, bad.slice(0, 4));
    au = auditOf(rows, (r) => r.v);
    expect(`${where} push: drawing clean at every state`, au.states === 0, au);
    for (const [set, name] of [['30', 'code'], ['0', 'true'], ['gap', 'gap']]) {
      await api.click(`[data-fig="push"] button[data-push="${set}"]`);
      const st = { out: await text('push-out'), px: await text('push-px'), cam: await text('push-cam'), sh: await text('push-sh') };
      const want = mine ? { '30': [mine.e.pushed_s, mine.e.pushed_from_shoulder], '0': [mine.e.cand_s[1], 0.3], gap: [mine.e.cand_s[0], 0.3] }[set] : null;
      expect(`${where} push preset ${name}`, !want || (near(nums(st.cam)[0], want[0], 0.000051) && near(nums(st.sh)[0], want[1], 0.00051) && (set === '30' ? /다릅니다/ : /같습니다/).test(st.sh)), st);
      await api.shotOf('[data-fig="push"]', `${tag}_push_${name}`);
    }
    await ev(`(${SET})('push', -20)`); await api.shotOf('[data-fig="push"]', `${tag}_push_min`);
    await ev(`(${SET})('push', 40)`); await api.shotOf('[data-fig="push"]', `${tag}_push_max`);
    await api.click('[data-fig="push"] button[data-push="30"]');

    // ================= section 5: the second camera over its whole range, the three viewpoints, both view sliders =================
    await api.click('[data-fig="view"] button[data-view="second"]');
    rows = await ev(`(() => { const set = ${SET}, txt = ${TXT}, audit = ${AUDIT}; const out = [];
      for (let v = 0; v <= 90; v++) { set('cam2-phi', v); out.push({ v, o: txt('cam2-phi-out'), gap: txt('cam2-gap'), status: txt('view-status'), table: [...document.querySelectorAll('#px-table tr')].map((tr) => [...tr.children].map((c) => c.textContent)), bad: audit('[data-fig="view"]') }); }
      return out; })()`);
    bad = [];
    for (const r of rows) {
      const g = nums(r.gap);
      const t = r.table.map((row) => [row[0], nums(row[1]), nums(row[2])]);
      const tableGap = Math.hypot(t[2][2][0] - t[1][2][0], t[2][2][1] - t[1][2][1]);
      const ok = [g[0] === r.v, r.table.length === 7, near(tableGap, g[1], 0.015), nums(r.status)[0] === r.v && near(nums(r.status)[1], g[1], 0.0051)];
      if (mine) {
        ok.push(near(g[1], mine.orbit_integer[String(r.v)], 0.0051));
        ok.push(near(t[0][1][0], mine.pixels.shoulder[0], 0.0051) && near(t[1][1][0], mine.pixels.elbow[0], 0.0051) && near(t[2][1][1], mine.pixels.elbow[1], 0.0051) && [3, 4, 5, 6].every((i) => near(t[i][1][0], mine.pixels.wrist[0], 0.0051) && near(t[i][1][1], mine.pixels.wrist[1], 0.0051)));
        if (r.v === 90) ok.push(near(t[0][2][0], mine.second_camera.shoulder[0], 0.0051) && [0, 1].every((k) => [0, 1].every((c) => near(t[1 + k][2][c], mine.second_camera.elbow[k][c], 0.0051))) && [0, 1, 2, 3].every((k) => [0, 1].every((c) => near(t[3 + k][2][c], mine.second_camera.wrist[k][c], 0.0051))));
        if (r.v === 0) ok.push(t.every((row) => near(row[1][0], row[2][0], 0.0051) && near(row[1][1], row[2][1], 0.0051)));
      }
      if (ok.includes(false)) bad.push({ v: r.v, ok, gap: r.gap, table: r.table });
    }
    expect(`${where} second camera: 91 states from 0 to 90 degrees: gap and pixel table right`, bad.length === 0, bad.slice(0, 4));
    au = auditOf(rows, (r) => r.v);
    expect(`${where} second camera: drawing clean at every state`, au.states === 0, au);
    await ev(`(${SET})('cam2-phi', 0)`); await api.shotOf('[data-fig="view"]', `${tag}_view_phi0`);
    await ev(`(${SET})('cam2-phi', 45)`); await api.shotOf('[data-fig="view"]', `${tag}_view_phi45`);
    await ev(`(${SET})('cam2-phi', 90)`);
    const labelsOf = () => ev('[...document.querySelectorAll(\'[data-fig="view"] [data-role="view"] svg text\')].map((t) => t.textContent)');
    for (const [name, want, labels] of [['front', /정면 카메라 자리에서 본/, ['팔꿈치 1과 2', '손목 넷 모두', '어깨']], ['second', /둘째 카메라 자리\(90도\)/, ['팔꿈치 1', '팔꿈치 2', '1-1', '1-2', '2-1', '2-2', '어깨']], ['top', /위에서 내려다본/, ['어깨']]]) {
      await api.click(`[data-fig="view"] button[data-view="${name}"]`);
      const st = { status: await text('view-status'), az: await text('view-az-out'), el: await text('view-el-out'), labels: (await labelsOf()).join(' | '), pressed: await ev(`document.querySelector('[data-fig="view"] button[data-view="${name}"]').getAttribute('aria-pressed')`), bad: await ev(`(${AUDIT})('[data-fig="view"]')`) };
      expect(`${where} view ${name}`, want.test(st.status) && st.pressed === 'true' && labels.every((l) => st.labels.split(' | ').includes(l)) && st.bad.length === 0, st);
      await api.shotOf('[data-fig="view"]', `${tag}_view_${name}`);
    }
    rows = await ev(`(() => { const set = ${SET}, txt = ${TXT}, audit = ${AUDIT}; const out = [];
      const lines = () => document.querySelectorAll('[data-fig="view"] [data-role="view"] svg line').length;
      for (const el of [0, 30, 90]) { set('view-el', el);
        for (let v = -180; v <= 180; v++) { set('view-az', v); const b = audit('[data-fig="view"]'); out.push({ k: 'el ' + el + ' az', v, o: txt('view-az-out'), status: txt('view-status'), lines: lines(), bad: b }); } }
      for (const az of [40, 92]) { set('view-az', az);
        for (let v = -20; v <= 90; v++) { set('view-el', v); const b = audit('[data-fig="view"]'); out.push({ k: 'az ' + az + ' el', v, o: txt('view-el-out'), status: txt('view-status'), lines: lines(), bad: b }); } }
      return out; })()`);
    bad = rows.filter((r) => nums(r.o)[0] !== r.v || !/직접 돌린/.test(r.status) || r.lines < 8);
    expect(`${where} view sliders: ${rows.length} states (every direction at three heights, every height at two directions), the sketch is drawn at every one`, bad.length === 0 && rows.length === 3 * 361 + 2 * 111, bad.slice(0, 3));
    au = auditOf(rows, (r) => r.k + ' ' + r.v);
    expect(`${where} view sliders: labels neither cut off nor on top of each other at any state`, au.states === 0, au);
    for (const [az, el, name] of [[-180, 0, 'az_min'], [180, 0, 'az_max'], [45, 0, 'az_45'], [40, -20, 'el_min'], [40, 90, 'el_max'], [140, 30, 'behind']]) { await ev(`(${SET})('view-az', ${az})`); await ev(`(${SET})('view-el', ${el})`); await api.shotOf('[data-fig="view"] [data-role="view"]', `${tag}_view_${name}`); }
    await api.click('[data-fig="view"] button[data-view="second"]');

    // ================= keyboard: every slider and a button of every group =================
    const sliders = await ev('[...document.querySelectorAll("main input[type=range]")].map((i) => ({ id: i.id, min: Number(i.min), max: Number(i.max), step: Number(i.step) }))');
    const keyed = [];
    for (const s of sliders) {
      await focus('#' + s.id);
      await pressKey('home'); const a = Number(await val(s.id));
      await pressKey('right'); const b = Number(await val(s.id));
      await pressKey('end'); const c = Number(await val(s.id));
      await pressKey('left'); const d = Number(await val(s.id));
      const ring = await ev('(() => { const c = getComputedStyle(document.activeElement); return c.outlineStyle + " " + c.outlineWidth; })()');
      keyed.push({ id: s.id, home: a, right: b, end: c, left: d, ring, ok: a === s.min && near(b, s.min + s.step, 1e-9) && c === s.max && near(d, s.max - s.step, 1e-9) && /solid/.test(ring) });
    }
    expect(`${where} keyboard: Home, ArrowRight, End, ArrowLeft move each of the ${sliders.length} sliders, with a focus ring`, sliders.length === 8 && keyed.every((k) => k.ok), keyed.filter((k) => !k.ok));
    await api.click('[data-fig="circle"] button[data-set="120"]'); await api.click('[data-fig="arm"] button[data-reset]'); await api.click('[data-fig="push"] button[data-push="30"]');
    await ev(`(${SET})('ray-s', 1.05)`); await ev(`(${SET})('cam2-phi', 90)`); await api.click('[data-fig="view"] button[data-view="second"]');
    await focus('[data-fig="circle"] button[data-set="tangent"]'); await pressKey('enter');
    const byEnter = await text('cir-status');
    await focus('[data-fig="circle"] button[data-set="0"]'); await pressKey('space');
    const bySpace = await text('cir-status');
    expect(`${where} keyboard: Enter and Space press a button`, /닿습니다/.test(byEnter) && /어깨를 지납니다/.test(bySpace), { byEnter, bySpace });
    await focus('[data-fig="arm"] button[data-pose="1-2"]'); await pressKey('enter');
    await focus('[data-fig="push"] button[data-push="gap"]'); await pressKey('space');
    await focus('[data-fig="view"] button[data-view="top"]'); await pressKey('enter');
    expect(`${where} keyboard: pose, push and view buttons`, (await ev('document.querySelector(\'#arm-poses button[data-pose="1-2"]\').getAttribute("aria-pressed")')) === 'true' && /같습니다/.test(await text('push-sh')) && /위에서/.test(await text('view-status')), { push: await text('push-sh'), view: await text('view-status') });
    await focus('details.quiz summary'); await pressKey('enter');
    expect(`${where} keyboard: Enter opens a question`, await ev('document.querySelector("details.quiz").open'), '');
    await ev('document.querySelector("details.quiz").open = false');
    // Tab order: from the top of the page, every control is reached
    // a smooth scroll to the top that was still running undid the scroll that follows the focus: go there at once
    await ev('document.documentElement.style.scrollBehavior = "auto"; window.scrollTo({ top: 0, behavior: "instant" }); document.activeElement && document.activeElement.blur()');
    await api.sleep(300);
    // the walk starts on the first thing that can take the focus, then goes on with Tab
    await ev('[...document.querySelectorAll("a[href], button, input, summary, [tabindex]")].find((e) => e.offsetParent !== null && !e.disabled && e.tabIndex >= 0).focus()');
    const reached = [];
    const active = '(() => { const e = document.activeElement; if (!e || e === document.body) return null; const r = e.getBoundingClientRect(); return { n: [...document.querySelectorAll("*")].indexOf(e), scrolls: e.scrollWidth > e.clientWidth + 1, tag: e.tagName, id: e.id || e.dataset.set || e.dataset.pose || e.dataset.push || e.dataset.view || e.getAttribute("href") || e.textContent.trim().slice(0, 14), top: Math.round(r.top), sy: Math.round(scrollY), ih: innerHeight, seen: r.bottom > 0 && r.top < innerHeight, ring: getComputedStyle(e).outlineStyle }; })()';
    reached.push(await ev(active));
    for (let i = 0, idle = 0; i < 160 && idle < 4; i++) {
      await pressKey('tab');
      let e = await ev(active);
      if (!e) { idle++; continue; }                      // focus left the page for a moment (the end of the document)
      idle = 0;
      for (let k = 0; k < 10 && !e.seen; k++) { await api.sleep(150); e = await ev(active); }   // the scroll that follows the focus
      if (reached.some((x) => x.n === e.n)) break;       // once round
      reached.push(e);
    }
    await ev('document.documentElement.style.scrollBehavior = ""');
    const ids = reached.map((e) => e.id);
    const formulas = await ev('document.querySelectorAll("mjx-container[tabindex]:not([tabindex^=\\"-\\"])").length');
    expect(`${where} keyboard: Tab reaches the ${sliders.length} sliders, the buttons, the questions and the links in ${reached.length} stops, none of them a formula, each on the screen with a focus ring`,
      sliders.every((s) => ids.includes(s.id)) && ['0', 'tangent', '215', 'class', '120', 'all', '1-1', '1-2', '2-1', '2-2', '30', 'gap', 'front', 'second', 'top'].every((b) => ids.includes(b)) && reached.filter((e) => e.tag === 'SUMMARY').length >= 5 &&
      reached.every((e) => e.seen && e.ring !== 'none') && !reached.some((e) => /^MJX/.test(e.tag) && !e.scrolls) && formulas === 0 && reached.length < 70,
      { stops: reached.map((e) => e.tag.slice(0, 3) + ':' + e.id).join(' > '), unseen: reached.filter((e) => !e.seen || e.ring === 'none'), formulas });
    await api.click('[data-fig="circle"] button[data-set="120"]'); await api.click('[data-fig="arm"] button[data-reset]'); await api.click('[data-fig="push"] button[data-push="30"]'); await api.click('[data-fig="view"] button[data-view="second"]');

    // ================= pointer: grips, hover, the 3D sketch =================
    const sizes = await ev('[...document.querySelectorAll("main .grab")].map((g) => { const r = g.getBoundingClientRect(); return Math.min(r.width, r.height); })');
    const targets = await ev('[...document.querySelectorAll("main button, main input[type=range], main summary, .toc a, .toc summary")].filter((e) => e.offsetParent).map((e) => { const r = e.getBoundingClientRect(); return { t: e.tagName + ":" + (e.id || e.textContent.trim().slice(0, 10)), w: Math.round(r.width), h: Math.round(r.height) }; })');
    const smallTargets = targets.filter((t) => t.h < (mobile ? 40 : 24));
    expect(`${where} targets: handles at least 30 px, ${targets.length} controls at least ${mobile ? 40 : 24} px high`, sizes.every((s) => s >= 30) && smallTargets.length === 0, { handles: sizes, small: smallTargets });
    if (!mobile) {
      let g = await gripAt('ray', 'probe'); await api.drag(g, [g[0] - 150, g[1] - 10]);
      expect('1280 mouse: the point on the ray follows the pointer', Number(await val('ray-s')) < 0.9 && nums(await text('ray-mark'))[0] === 120, await val('ray-s'));
      g = await gripAt('circle', 'elbow'); await api.drag(g, [g[0] - 10, g[1] + 60]);
      const c1 = Number(await val('cir-mark'));
      g = await gripAt('circle', 'elbow', 'first'); await api.drag(g, [g[0], g[1] - 40]);
      const c2 = Number(await val('cir-mark'));
      expect('1280 mouse: the elbow ray follows its end handle and the mark on the screen', c1 < 100 && c2 > c1 + 30, { c1, c2 });
      g = await gripAt('arm', 'wrist'); await api.drag(g, [g[0] - 5, g[1] - 50]);
      const w1 = Number(await val('arm-wrist'));
      g = await gripAt('arm', 'elbow'); await api.drag(g, [g[0], g[1] - 40]);
      const e1 = Number(await val('arm-elbow'));
      g = await gripAt('arm', 'wrist', 'first'); await api.drag(g, [g[0], g[1] + 30]);
      const w2 = Number(await val('arm-wrist'));
      expect('1280 mouse: both rays of section 4 follow their handles', w1 > 160 && e1 > 70 && w2 < w1, { w1, e1, w2 });
      await api.click('[data-fig="arm"] button[data-reset]'); await api.click('[data-fig="circle"] button[data-set="120"]'); await ev(`(${SET})('ray-s', 1.05)`);
      // a drag that leaves the picture: the value stays inside the range of its slider
      g = await gripAt('circle', 'elbow'); await api.drag(g, [g[0], g[1] - 600]);
      const top = Number(await val('cir-mark'));
      g = await gripAt('circle', 'elbow'); await api.drag(g, [g[0], g[1] + 900]);
      const low = Number(await val('cir-mark'));
      expect('1280 mouse: a drag far outside the picture stops at the ends of the range', top === 240 && low === 0, { top, low });
      await api.click('[data-fig="circle"] button[data-set="120"]');
      for (const [fig, role] of [['circle', 'graph'], ['push', 'graph'], ['view', 'gapchart']]) {
        const c = await api.center(`[data-fig="${fig}"] [data-role="${role}"] svg`);
        await api.mouse('mouseMoved', c[0] + 30, c[1]); await api.sleep(150);
        const tip = await ev(`(() => { const t = document.querySelector('[data-fig="${fig}"] [data-role="${role}"] .tip'); if (!t) return null; const r = t.querySelector('rect').getBoundingClientRect(), R = t.ownerSVGElement.getBoundingClientRect(); return { text: t.querySelector('text').textContent, inside: r.left >= R.left - 1 && r.right <= R.right + 1 && r.top >= R.top - 1 && r.bottom <= R.bottom + 1 }; })()`);
        expect(`1280 hover: ${fig} ${role} shows a tip inside the picture`, !!tip && tip.inside, tip);
        await api.shotOf(`[data-fig="${fig}"] [data-role="${role}"]`, `d_hover_${fig}`);
        await api.mouse('mouseMoved', 5, 5);
      }
      const vc = await api.center('[data-fig="view"] [data-role="view"] svg');
      const az0 = await text('view-az-out'), el0 = await text('view-el-out');
      await api.drag(vc, [vc[0] + 120, vc[1] + 40]);
      expect('1280 mouse: the 3D sketch turns both ways', (await text('view-az-out')) !== az0 && (await text('view-el-out')) !== el0 && /직접/.test(await text('view-status')), { az: await text('view-az-out'), el: await text('view-el-out') });
      await api.click('[data-fig="view"] button[data-view="second"]');
    } else {
      for (const [fig, name, id, move] of [['ray', 'probe', 'ray-s', [60, -12]], ['circle', 'elbow', 'cir-mark', [-6, 34]], ['arm', 'elbow', 'arm-elbow', [0, -30]], ['arm', 'wrist', 'arm-wrist', [-4, -30]]]) {
        const g = await gripAt(fig, name), y0 = await ev('scrollY'), v0 = await val(id);
        await api.touchDrag(g, [g[0] + move[0], g[1] + move[1]]);
        expect(`400 touch: ${fig} ${name} handle moves ${id} and the page stays put`, (await val(id)) !== v0 && Math.abs((await ev('scrollY')) - y0) < 2, { before: v0, after: await val(id), scrolled: (await ev('scrollY')) - y0, size: g.slice(2) });
      }
      // the mark on the screen is a handle too
      const gm = await gripAt('circle', 'elbow', 'first'), ym = await ev('scrollY'), vm = await val('cir-mark');
      await api.touchDrag(gm, [gm[0], gm[1] - 25]);
      expect('400 touch: the mark on the screen is a handle too', (await val('cir-mark')) !== vm && Math.abs((await ev('scrollY')) - ym) < 2, { before: vm, after: await val('cir-mark') });
      const pv = await api.center('[data-fig="view"] [data-role="view"] svg'), az0 = await text('view-az-out');
      await api.touchDrag(pv, [pv[0] + 90, pv[1]]);
      expect('400 touch: a sideways touch turns the 3D sketch', (await text('view-az-out')) !== az0, { az0, az: await text('view-az-out') });
      const pv2 = await api.center('[data-fig="view"] [data-role="view"] svg'), y1 = await ev('scrollY'), el0 = await text('view-el-out');
      await api.touchDrag(pv2, [pv2[0], pv2[1] - 160], 10); await api.sleep(400);
      expect('400 touch: an up-and-down touch on the 3D sketch scrolls the page', (await ev('scrollY')) - y1 > 60 && (await text('view-el-out')) === el0, { scrolled: (await ev('scrollY')) - y1 });
      // a touch that starts on the picture beside a handle scrolls the page (the picture is no scroll trap)
      const side = await api.center('[data-fig="circle"] [data-role="side"] svg'), y2 = await ev('scrollY');
      await api.touchDrag([side[0] + 150, side[1] + 60], [side[0] + 150, side[1] - 100], 10); await api.sleep(400);
      expect('400 touch: a touch beside the handles scrolls the page', (await ev('scrollY')) - y2 > 60, { scrolled: (await ev('scrollY')) - y2 });
      // sliders by touch: a tap on the track moves the slider
      const tr = await ev('(() => { const i = document.getElementById("cam2-phi"); i.scrollIntoView({ block: "center", behavior: "instant" }); const r = i.getBoundingClientRect(); return [r.left + r.width * 0.25, r.top + r.height / 2]; })()');
      await api.tap(tr[0], tr[1]);
      expect('400 touch: a tap on a slider track moves it', Number(await val('cam2-phi')) < 60, await val('cam2-phi'));
      await api.click('[data-fig="circle"] button[data-set="120"]'); await api.click('[data-fig="arm"] button[data-reset]'); await ev(`(${SET})('ray-s', 1.05)`); await ev(`(${SET})('cam2-phi', 90)`); await api.click('[data-fig="view"] button[data-view="second"]');
    }

    // ================= questions, contents, links, formulas, text sizes =================
    const quiz = await ev('(() => { const out = []; for (const d of document.querySelectorAll("details.quiz")) { d.querySelector("summary").click(); const a = d.querySelector(".ans"); out.push({ open: d.open, h: a.getBoundingClientRect().height, wide: a.scrollWidth > a.clientWidth + 1 }); } return out; })()');
    expect(`${where} questions: all ${quiz.length} open and show their answers`, quiz.length === 5 && quiz.every((q) => q.open && q.h > 30 && !q.wide), quiz);
    await api.shotOf('#check', `${tag}_quiz_head`);
    await ev('document.querySelectorAll("details.quiz").forEach((d) => { d.open = false; })');
    const toc = await ev('[...document.querySelectorAll("#toc-list a")].map((a) => a.getAttribute("href") + " " + a.textContent)');
    const tocOk = [];
    for (const href of toc.map((t) => t.split(' ')[0])) {
      if (mobile) await ev('document.getElementById("toc-details").open = true');
      await ev(`document.querySelector('#toc-list a[href="${href}"]').click()`);
      let top = null;
      for (let i = 0; i < 30; i++) { await api.sleep(150); const t = await ev(`document.querySelector(${JSON.stringify(href)}).getBoundingClientRect().top`); if (t === top) break; top = t; }
      tocOk.push({ href, top: Math.round(top), on: await ev('(document.querySelector("#toc-list a.on") || {}).textContent'), closed: mobile ? !(await ev('document.getElementById("toc-details").open')) : null });
    }
    // the last sections can stop short of the top when the page ends; the heading must at least be on the screen
    expect(`${where} contents: ${toc.length} links, each brings its section into view`, toc.length === 8 && tocOk.every((t) => t.top > -5 && t.top < height - 100 && (mobile ? t.closed : true)), tocOk);
    const links = await ev('[...document.querySelectorAll("main a")].map((a) => ({ href: a.getAttribute("href"), target: a.target, text: a.textContent, ok: a.getAttribute("href").startsWith("#") ? !!document.querySelector(a.getAttribute("href")) : /^https:\\/\\/github\\.com\\/playideas\\/python-book\\//.test(a.href) && a.target === "_blank" }))');
    expect(`${where} links: ${links.length} links, every in-page target exists, one outside link (GitHub, new tab)`, links.every((l) => l.ok) && links.filter((l) => !l.href.startsWith('#')).length === 1, links.filter((l) => !l.ok));
    const math = await ev('({ n: document.querySelectorAll("mjx-container").length, err: document.querySelectorAll("mjx-merror, [data-mjx-error]").length, left: [...document.querySelectorAll("main p, main li, main td, main dd, main summary, main figcaption")].filter((e) => /\\\\\\(|\\\\\\[|\\$\\$/.test([...e.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent).join(""))).length, wide: [...document.querySelectorAll("mjx-container")].filter((m) => { const r = m.getBoundingClientRect(); return r.right > document.documentElement.clientWidth + 1; }).length })');
    expect(`${where} formulas: ${math.n} drawn, no error, no leftover TeX, none wider than the page`, math.n > 80 && math.err === 0 && math.left === 0 && math.wide === 0, math);
    const small = await ev(`(() => { const bad = []; for (const e of document.querySelectorAll('main *, .toc *')) { const own = [...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()); if (!own) continue; const r = e.getBoundingClientRect(); if (!r.width) continue; const fs = parseFloat(getComputedStyle(e).fontSize); const k = e.ownerSVGElement ? e.ownerSVGElement.getBoundingClientRect().width / e.ownerSVGElement.viewBox.baseVal.width : 1; if (fs * k < 11.95 && !e.closest('mjx-container')) bad.push(e.tagName + ':' + (fs * k).toFixed(1) + ':' + e.textContent.trim().slice(0, 14)); } return bad; })()`);
    expect(`${where} text: nothing drawn under 12 px`, small.length === 0, small.slice(0, 8));
    // wide things: tables and code blocks scroll inside their own box, the page does not
    const boxes = await ev('(() => { const de = document.documentElement; const out = { page: de.scrollWidth + "/" + de.clientWidth, over: [] }; for (const e of document.querySelectorAll("main *")) { const r = e.getBoundingClientRect(); if (r.width && (r.right > de.clientWidth + 1 || r.left < -1)) { let p = e.parentElement, clipped = false; while (p && p !== document.body) { const c = getComputedStyle(p); if (/auto|scroll|hidden/.test(c.overflowX)) { clipped = true; break; } p = p.parentElement; } if (!clipped) out.over.push(e.tagName + "." + e.className); } } return out; })()');
    expect(`${where} layout: no horizontal page scroll, nothing sticks out of the page`, boxes.page === `${width}/${width}` && boxes.over.length === 0, boxes);
    const scrollers = await ev('[...document.querySelectorAll("main .tbl, main pre")].filter((e) => e.scrollWidth > e.clientWidth + 1).map((e) => ({ what: e.tagName + "." + e.className + " " + e.textContent.trim().slice(0, 24), scroll: e.scrollWidth + "/" + e.clientWidth, focusable: e.tabIndex >= 0 }))');
    expect(`${where} boxes that scroll sideways inside themselves (${scrollers.length}) can be reached by keyboard`, scrollers.every((b) => b.focusable), scrollers);
  }

  // ================= dark: the same figures, looked at =================
  for (const [tag, width, height, mobile] of [['dd', 1280, 900, false], ['pd', 400, 860, true]]) {
    await api.view(width, height, mobile, true);
    for (const f of ['still', 'ray', 'circle', 'arm', 'push', 'view']) {
      const b = await ev(`(${AUDIT})('[data-fig="${f}"]')`);
      expect(`${tag} ${f}: drawing audit in dark`, b.length === 0, b);
      await api.shotOf(`[data-fig="${f}"]`, `${tag}_${f}`);
    }
    // contrast of drawn text against the figure background, in dark
    const contrast = await ev(`(() => { const lum = (c) => { const v = c.match(/[\\d.]+/g).slice(0, 3).map((x) => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); }); return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
      const out = []; for (const t of document.querySelectorAll('.fig svg text')) { const fg = getComputedStyle(t).fill; let p = t.closest('.fig'), bg = 'rgba(0, 0, 0, 0)'; while (p && /rgba\\(0, 0, 0, 0\\)|transparent/.test(bg)) { bg = getComputedStyle(p).backgroundColor; p = p.parentElement; } const a = lum(fg), b = lum(bg); const r = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05); if (r < 4.5) out.push(t.textContent + ' ' + r.toFixed(2) + ' ' + fg + ' on ' + bg); } return [...new Set(out)]; })()`);
    expect(`${tag} drawn text has a contrast of 4.5 or more`, contrast.length === 0, contrast.slice(0, 8));
  }
  await api.view(1280, 900, false, false);
  const contrastLight = await ev(`(() => { const lum = (c) => { const v = c.match(/[\\d.]+/g).slice(0, 3).map((x) => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); }); return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
    const out = []; for (const t of document.querySelectorAll('.fig svg text')) { const fg = getComputedStyle(t).fill; let p = t.closest('.fig'), bg = 'rgba(0, 0, 0, 0)'; while (p && /rgba\\(0, 0, 0, 0\\)|transparent/.test(bg)) { bg = getComputedStyle(p).backgroundColor; p = p.parentElement; } const a = lum(fg), b = lum(bg); const r = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05); if (r < 4.5) out.push(t.textContent + ' ' + r.toFixed(2) + ' ' + fg + ' on ' + bg); } return [...new Set(out)]; })()`);
  expect('light: drawn text has a contrast of 4.5 or more', contrastLight.length === 0, contrastLight.slice(0, 8));

  note('FAILURES', failures);
  if (failures.length) throw new Error(failures.length + ' expectation(s) failed');
};
