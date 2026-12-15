// Smoke test for the guide page. Run after build.py: node smoke.js
// Each scenario loads page_script.js into a fresh context with a stub DOM and localStorage.
const fs = require('fs');
const vm = require('vm');
const path = require('path');

const src = fs.readFileSync(path.join(__dirname, 'page_script.js'), 'utf8');
const EXPORT = `
;({ get S() { return S; }, ui, ACT, dispatch, render, today, dueDate, isDue, DR, STAGES, KIT, ITEM, okIndex,
   placementScore, startStage, tapLine, askHint, confirmHint, get cloud() { return cloud; } })`;

let failed = 0;
function check(name, cond, info) {
  console.log((cond ? 'ok   ' : 'FAIL ') + name + (cond || info === undefined ? '' : '  -> ' + info));
  if (!cond) failed++;
}
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const tick = async (n = 8) => { for (let i = 0; i < n; i++) await new Promise(r => setImmediate(r)); };

function boot(opt = {}) {
  const els = {};
  const el = id => els[id] || (els[id] = { id, innerHTML: '', hidden: false, getAttribute() { return null; }, focus() {} });
  const store = opt.shared || new Map(opt.store || []);
  const ctx = { console, setTimeout, clearTimeout };
  ctx.window = ctx;
  ctx.document = { getElementById: el, addEventListener() {}, activeElement: null };
  ctx.localStorage = opt.noStorage
    ? { getItem() { throw new Error('blocked'); }, setItem() { throw new Error('blocked'); } }
    : { getItem: k => (store.has(k) ? store.get(k) : null), setItem: (k, v) => store.set(k, String(v)) };
  if (opt.claude) ctx.claude = opt.claude;
  ctx.__today = opt.today || '2026-11-13';
  vm.createContext(ctx);
  const T = vm.runInContext(src + EXPORT, ctx);
  return { T, els, store, ctx, html: id => el(id).innerHTML };
}
function rowOf(html, id) {
  const a = html.indexOf(`<li id="p-${id}">`);
  return a < 0 ? '' : html.slice(a, html.indexOf('</li>', a));
}

function fakeClaude(getResult, opts = {}) {
  const calls = { doc: [], get: 0, set: [] };
  const ref = {
    get() { calls.get++; return Promise.resolve(getResult); },
    set(b) {
      calls.set.push(JSON.parse(JSON.stringify(b)));
      return opts.fail ? Promise.reject({ code: opts.code || 'unavailable', message: 'x' }) : Promise.resolve();
    },
  };
  const db = { doc(p) { calls.doc.push(p); return ref; } };
  const user = { id: () => Promise.resolve('uid' in opts ? opts.uid : 'u123') };
  return { calls, claude: { use: n => Promise.resolve(n === 'db' ? (opts.noDb ? null : db) : n === 'user' ? user : null) } };
}

(async () => {
  const allItems = STAGES_OF(boot().T);
  function STAGES_OF(T) { return T.STAGES.flatMap(s => s.items.map(it => Object.assign({ stage: s.n }, it))); }
  const unseen = allItems.filter(it => !it.seen);
  const seen = allItems.filter(it => it.seen);

  // 1. every tab renders
  {
    const { T, els, html } = boot();
    const tabs = ['today', 'start', 'ladder', 'drills', 'method', 'robot', 'map'];
    for (const t of tabs) {
      let err = null;
      try { T.dispatch('tab', t, ''); } catch (e) { err = e; }
      const vis = tabs.filter(x => !els['panel-' + x].hidden);
      const dyn = ['method', 'robot'].indexOf(t) < 0;
      check(`tab ${t} renders`, !err && vis.length === 1 && vis[0] === t && (!dyn || html('panel-' + t).length > 200), err ? err.message : vis.join(','));
    }
    const map = html('panel-map');
    const K = JSON.parse(fs.readFileSync(path.join(__dirname, 'kakao.json'), 'utf8'));
    check('map has kakao section with every group', map.includes('카카오톡으로 받은 자료') && K.groups.every(g => map.includes(esc(g.title))));
    check('map renders every kakao item', (map.match(/<div class="card panel">/g) || []).length === K.items.length, (map.match(/<div class="card panel">/g) || []).length);
    check('map has plan review, course map, links', ['공부 계획 검토', '수업 자료 지도', '링크 정리', '여기서 시작', '자료에서 확인한 오류'].every(s => map.includes(s)));
    const RBJ = JSON.parse(fs.readFileSync(path.join(__dirname, 'robotics.json'), 'utf8'));
    const lecDirs = RBJ.lecture.groups.flatMap(g => g.items.map(it => it.dir));
    check('map opens with the robotics section', map.indexOf('id="robotics"') >= 0 && map.indexOf('id="robotics"') < map.indexOf('공부 계획 검토'));
    check('robotics: three course chapters (days 1 and 2) with their practices',
      RBJ.course.chapters.length === 3 && RBJ.course.chapters.every(c => map.includes(esc(c.title)) && map.includes(esc(c.check)) && c.must.every(m => map.includes(`<code>${esc(m.file)}</code>`))));
    const taughtRows = RBJ.book.rows.filter(r => r.taught);
    check('robotics: 21 book rows, chapters 1 to 11 marked with their first class date',
      RBJ.book.rows.length === 21 && RBJ.book.rows.every(r => map.includes(`<td class="num">${r.n}</td><td>${esc(r.title)}`)) && (map.match(/<\/td><td>[^<]*<\/td><\/tr>/g) || []).length >= 21
      && taughtRows.map(r => r.n).join() === '1,2,3,4,5,6,7,8,9,10,11'
      && (map.match(/ <span class="chip now">수업 \d\d?\/\d\d?<\/span><\/td>/g) || []).length === 11
      && taughtRows.every(r => map.includes(`${esc(r.title)} <span class="chip now">수업 ${esc(r.first_day)}</span></td>`)));
    const ST = RBJ.study, site = ST.site.url;
    const studyLinks = ST.rows.flatMap(r => r.links).concat(ST.pages);
    const now = html('robot-now');
    check('robotics: study links go to the site in a new tab and the English folder is named without a link',
      ST.pages.length === 17 && studyLinks.every(l => (l.url === site || l.url.startsWith(site + '#'))
        && map.includes(`href="${esc(l.url)}" target="_blank" rel="noopener noreferrer"`))
      && map.includes(`<code>${esc(ST.en)}</code>`) && map.includes(esc(ST.lab)) && !map.includes('solutions'));
    check('robot tab: chapters 1 to 12 with class dates, site links and lab blocks, then the site and a button to the map',
      ST.rows.length === 12 && ST.rows.every(r => now.includes(`<td>${r.n}장 ${esc(r.title)}</td><td>${esc(r.dates)}</td>`)
        && r.links.every(l => now.includes(`href="${esc(l.url)}" target="_blank" rel="noopener noreferrer">${esc(l.label)}</a>`))
        && (!r.blocks || now.includes(`실험실 블록 ${r.blocks}개, 예제 ${r.examples}개`)))
      && (now.match(/실험실 블록 \d+개/g) || []).length === 5 && !now.includes('<span class="quiet">아직 없습니다</span>')
      && (now.match(/자료 지도 탭의 카드/g) || []).length === 1
      && now.includes(`href="${esc(site)}" target="_blank" rel="noopener noreferrer">${esc(ST.site.title)} 열기</a>`)
      && now.includes(esc(ST.note)) && !now.includes('solutions') && !now.includes('2일차 복습'));
    check('robotics: Modern Robotics rows of the taught chapters 2 and 3 are marked',
      (map.match(/<span class="chip now">수업에서 배움<\/span>/g) || []).length === 2 && !map.includes('<span class="chip now">지금</span>'));
    check('robotics: every lecture folder is listed or under 나중', lecDirs.length === 12 && lecDirs.concat(RBJ.lecture.later.dirs).every(d => map.includes(`<code>${esc(d)}</code>`)));
    check('robotics: lecture links open in a new tab', RBJ.lecture.links.length === 2 && RBJ.lecture.links.every(l => map.includes(`href="${esc(l.url)}" target="_blank" rel="noopener noreferrer"`)));
    check('robotics: setup, plan and coverage are shown', RBJ.lecture.setup.concat(RBJ.plan, [RBJ.coverage, RBJ.book.note]).every(s => map.includes(esc(s))));
    check('robot tab shows the class start and a button to the map', html('robot-now').includes(esc(RBJ.start)) && html('robot-now').includes('data-act="tab" data-a="map"'));
    check('robotics: Modern Robotics card with its links, chapter rows and note',
      RBJ.companion.links.length === 3 && RBJ.companion.links.every(l => map.includes(`href="${esc(l.url)}" target="_blank" rel="noopener noreferrer"`))
      && RBJ.companion.rows.every(r => map.includes(`<td>${esc(r.mr)}</td>`)) && map.includes(esc(RBJ.companion.check)) && map.includes(esc(RBJ.companion.tip)));
    {
      T.dispatch('tab', 'ladder', '');
      const lad = html('panel-ladder');
      const inPage = lad.includes('data-act="openDrill" data-a="parsons"') && !lad.includes('href="#');
      T.dispatch('openDrill', 'parsons', '');
      check('ladder: the link to the line-ordering drill is an in-page button that opens the drill',
        inPage && T.ui.tab === 'drills' && T.ui.drill === 'parsons' && !els['panel-drills'].hidden && els['panel-ladder'].hidden);
      const named = T.STAGES.flatMap(s => s.prep || []).filter(p => p.url.charAt(0) === '#');
      const opens = named.map(p => {
        const pz = T.DR.parsons.find(x => p.label.endsWith(': ' + x.title));
        T.dispatch('pz',T.DR.parsons[T.DR.parsons.length - 1].id, '');
        T.dispatch('openDrill', 'parsons', pz ? pz.id : '');
        return !!pz && lad.includes(`data-a="parsons" data-b="${pz.id}"`) && T.ui.pz === pz.id;
      });
      check('ladder: each line-ordering button opens the puzzle its label names', named.length === 2 && opens.every(Boolean), opens.join(','));
    }
    const first = boot();
    check('first load opens 오늘 with content', !first.els['panel-today'].hidden && first.html('panel-today').includes('다음 문제') && first.els['panel-ladder'].hidden);
  }

  // 2. placement
  {
    const { T, html } = boot();
    T.DR.placement.forEach((q, i) => { T.dispatch('pick', String(i), String(T.okIndex(q))); T.dispatch('pnext', '', ''); });
    check('placement all correct -> 12 and stage 1', T.placementScore() === 12 && T.startStage() === 1 && html('panel-start').includes('<b>1단계</b>'), T.placementScore() + '/' + T.startStage());
  }
  {
    const { T, html } = boot();
    let whyShown = true;
    T.DR.placement.forEach((q, i) => {
      const wrong = q.options.findIndex(o => !o.ok);
      T.dispatch('pick', String(i), String(wrong));
      if (!html('panel-start').includes(esc(q.options[wrong].why))) whyShown = false;
      T.dispatch('pnext', '', '');
    });
    const h = html('panel-start');
    check('placement wrong answers show the why', whyShown);
    check('placement all wrong -> 0 and stage 0 after review', T.placementScore() === 0 && T.startStage() === 0 && h.includes('<b>0단계</b>') && h.includes('6개 이하이면'));
    check('placement result lists missed chapter links', T.DR.placement.every(q => h.includes(esc(q.link))));
    T.dispatch('setStart', '4', '');
    check('start stage set by hand', T.startStage() === 4 && html('panel-ladder').includes('stage here" id="stage-4"'));
    T.dispatch('retake', '', '');
    check('retake clears answers', T.S.placement.ans.length === 0 && T.ui.pview === 0);
  }

  // 3. tools
  {
    const { T, html } = boot();
    T.dispatch('drill', 'tools', '');
    const q0 = T.DR.tools[0], q1 = T.DR.tools[1];
    T.dispatch('tpick', '0', String(T.okIndex(q0)));
    const w = q1.options.findIndex(o => !o.ok);
    T.dispatch('tnav', '1', '');
    T.dispatch('tpick', '1', String(w));
    check('tools item right then wrong with why', T.S.drills.tools[q0.id].ok === true && T.S.drills.tools[q1.id].ok === false && html('panel-drills').includes(esc(q1.options[w].why)));
  }

  // 4. parsons
  {
    const { T, html } = boot();
    T.dispatch('drill', 'parsons', '');
    check('parsons anchor id present', html('panel-drills').includes('id="drill-parsons"'));
    for (const p of T.DR.parsons) {
      T.dispatch('pz', p.id, ''); T.dispatch('preset', p.id, '');
      const bad = p.lines.map((_, i) => i).find(i => p.groups[0].indexOf(i) < 0);
      const rejected = T.tapLine(p.id, bad) === false && T.ui.placed[p.id].length === 0 && T.ui.flash && T.ui.flash.idx === bad;
      T.render();
      const flashed = html('panel-drills').includes(' flash"');
      let ok = true;
      for (const g of p.groups) for (const i of g.slice().reverse()) if (!T.tapLine(p.id, i)) ok = false;
      T.render();
      const h = html('panel-drills');
      check(`parsons ${p.id} rejects wrong first tap, completes`, rejected && flashed && ok && T.S.drills.parsons[p.id].done === true && h.includes('완성했습니다') && h.includes(esc(p.note)));
    }
  }

  // 5. breakit
  {
    const { T, html } = boot();
    T.dispatch('drill', 'breakit', '');
    T.DR.breakit.forEach((b, i) => {
      T.ui.bi = i;
      const k = b.candidates.findIndex(c => c.breaks);
      T.dispatch('bpick', String(i), String(k));
      const h = html('panel-drills');
      check(`breakit ${b.id} shows every result and lesson`, T.S.drills.breakit[b.id].ok === true && b.candidates.every(c => h.includes(esc(c.result)) && h.includes(esc(c.got))) && h.includes(esc(b.lesson)));
    });
  }

  // 6. hints in order
  {
    const { T, html } = boot();
    const it = unseen[0], id = String(it.id);
    const row = () => rowOf(html('panel-ladder'), id);
    T.dispatch('hint', id, '2');
    const a = T.ui.confirm === null;
    T.dispatch('hint', id, '1');
    const b = T.ui.confirm && T.ui.confirm.k === 1 && row().includes('15분 이상 직접 해 봤습니다') && row().includes('더 해 보겠습니다') && !row().includes(esc(it.hints[0]));
    T.dispatch('hintNo', id, '1');
    const c = T.ui.confirm === null && !T.S.prob[id];
    T.dispatch('hint', id, '1'); T.dispatch('hintYes', id, '1');
    const d = T.S.prob[id].h === 1 && row().includes(esc(it.hints[0])) && !row().includes(esc(it.hints[1]));
    const e = T.confirmHint(id, 3) === false && T.askHint(id, 3) === false && T.S.prob[id].h === 1;
    T.dispatch('hint', id, '2'); T.dispatch('hintYes', id, '2');
    T.dispatch('hint', id, '3'); T.dispatch('hintYes', id, '3');
    const f = T.S.prob[id].h === 3 && it.hints.every(x => row().includes(esc(x)));
    check('hint 2 locked before hint 1', a);
    check('hint 1 asks inline confirmation first', b && c);
    check('hint 1 opens, hint 2 stays closed', d);
    check('hint 3 refused while only hint 1 open', e);
    check('hints 2 and 3 open in order and stay open', f);
  }

  // 7. status buttons
  {
    const { T, html } = boot();
    const it = unseen[1], id = String(it.id);
    const r0 = rowOf(html('panel-ladder'), id);
    check('unseen row has 혼자 풀었다', r0.includes('>혼자 풀었다<') && r0.includes('>힌트 보고 풀었다<') && r0.includes('>풀이를 봤다<'));
    T.dispatch('mark', id, 'alone'); const s1 = T.S.prob[id].s, d1 = T.S.prob[id].d;
    T.dispatch('mark', id, 'hint'); const s2 = T.S.prob[id].s;
    T.dispatch('mark', id, 'answer'); const s3 = T.S.prob[id].s;
    check('status alone, hint, answer recorded', s1 === 'alone' && s2 === 'hint' && s3 === 'answer' && T.S.prob[id].d === d1);
    T.dispatch('clear', id, '');
    check('clear removes the status', !T.S.prob[id].s && !rowOf(html('panel-ladder'), id).includes('chip q'));
    const sid = String(seen[0].id);
    const rs = rowOf(html('panel-ladder'), sid);
    check('seen row replaces 혼자 풀었다 with 빈 화면에서 풀었다', rs.includes('>빈 화면에서 풀었다<') && !rs.includes('>혼자 풀었다<'));
    T.dispatch('mark', sid, 'blank');
    check('빈 화면에서 풀었다 records hint', T.S.prob[sid].s === 'hint' && T.dueDate(T.S.prob[sid]) === '2026-11-14');
  }

  // 8. seen chips
  {
    const { T, html } = boot();
    T.dispatch('tab', 'ladder', '');
    const n = (html('panel-ladder').match(/class="chip seen"/g) || []).length;
    const want = seen.length + T.KIT.filter(k => k.seen).length;
    check(`seen chips rendered = seen items (${want})`, n === want, n);
  }

  // 9. review schedule
  {
    const { T, html, ctx } = boot({ today: '2026-11-13' });
    const h = unseen[2], hid = String(h.id), a = unseen[3], aid = String(a.id), s = unseen[4], sid = String(s.id);
    T.dispatch('mark', hid, 'hint'); T.dispatch('mark', aid, 'alone'); T.dispatch('mark', sid, 'alone');
    const steps = [];
    steps.push(T.dueDate(T.S.prob[hid]) === '2026-11-14' && !T.isDue(T.S.prob[hid]));
    ctx.__today = '2026-11-14'; T.render();
    steps.push(T.isDue(T.S.prob[hid]) && html('panel-today').includes(esc(h.title)) && html('panel-today').includes('빈 화면에서 다시 풀었다'));
    T.dispatch('again', hid, '');
    steps.push(T.S.prob[hid].n === 1 && T.dueDate(T.S.prob[hid]) === '2026-11-17');
    ctx.__today = '2026-11-16'; steps.push(!T.isDue(T.S.prob[hid]));
    ctx.__today = '2026-11-17'; steps.push(T.isDue(T.S.prob[hid]));
    T.dispatch('again', hid, '');
    steps.push(T.dueDate(T.S.prob[hid]) === '2026-11-24');
    ctx.__today = '2026-11-24'; steps.push(T.isDue(T.S.prob[hid]));
    T.dispatch('again', hid, '');
    steps.push(T.S.prob[hid].n === 3 && T.dueDate(T.S.prob[hid]) === null && rowOf(html('panel-ladder'), hid).includes('다시 풀기 끝'));
    check('hint problem due at +1, +3, +7 days then finished', steps.every(Boolean), steps.join(','));
    ctx.__today = '2026-11-19';
    const a1 = T.dueDate(T.S.prob[aid]) === '2026-11-20' && !T.isDue(T.S.prob[aid]);
    ctx.__today = '2026-11-20'; T.render();
    const a2 = T.isDue(T.S.prob[aid]) && html('panel-today').includes(esc(a.title));
    T.dispatch('again', aid, '');
    const a3 = T.dueDate(T.S.prob[aid]) === null;
    check('alone problem due once at +7 days then finished', a1 && a2 && a3, [a1, a2, a3].join(','));
    T.dispatch('stuck', sid, '');
    check('다시 막혔다 resets to hint with n = 0', T.S.prob[sid].s === 'hint' && T.S.prob[sid].n === 0 && T.dueDate(T.S.prob[sid]) === '2026-11-21');
  }

  // 10. saving without window.claude
  {
    const { T, html, store } = boot();
    const id = String(unseen[0].id);
    T.dispatch('mark', id, 'alone');
    const saved = JSON.parse(store.get('honja.v1') || '{}');
    check('local save without cloud, local chip', saved.v === 1 && saved.prob[id].s === 'alone' && html('panel-today').includes('이 기기에 저장 중') && T.cloud === 'local');
    const again = boot({ store: [['honja.v1', store.get('honja.v1')]] });
    check('reload restores from localStorage', again.T.S.prob[id] && again.T.S.prob[id].s === 'alone');
    const blocked = boot({ noStorage: true });
    let err = null;
    try { blocked.T.dispatch('mark', id, 'hint'); } catch (e) { err = e; }
    check('page works when localStorage throws', !err && blocked.T.S.prob[id].s === 'hint' && blocked.html('panel-today').length > 0);
    const shared = new Map();
    const tabA = boot({ shared }), tabB = boot({ shared });
    const id2 = String(unseen[1].id);
    tabA.T.dispatch('mark', id, 'alone');
    tabB.T.dispatch('mark', id2, 'hint');
    const both = JSON.parse(shared.get('honja.v1') || '{"prob":{}}');
    check('two tabs on one device: the second tab keeps the first tab\'s newer entry', both.prob[id] && both.prob[id].s === 'alone' && both.prob[id2] && both.prob[id2].s === 'hint' && tabB.T.S.prob[id].s === 'alone');
  }

  // 11. cloud save
  {
    const fk = fakeClaude({ exists: false, data: () => undefined });
    const { T, html, ctx } = boot({ claude: fk.claude });
    await tick();
    check('cloud: doc path is data/users/<uid>/ladder, one get, no set yet', fk.calls.doc[0] === 'data/users/u123/ladder' && fk.calls.get === 1 && fk.calls.set.length === 0 && T.cloud === 'ok');
    const id = String(unseen[0].id);
    T.dispatch('mark', id, 'hint'); T.dispatch('hint', id, '1'); T.dispatch('hintYes', id, '1');
    const before = fk.calls.set.length;
    await ctx.__flush(); await tick();
    const b = fk.calls.set[0] || {};
    check('cloud: exactly one set() after __flush', before === 0 && fk.calls.set.length === 1 && ['v', 't', 'start', 'prob', 'placement', 'drills'].every(k => k in b) && b.prob[id].s === 'hint' && b.prob[id].h === 1, fk.calls.set.length);
    check('cloud: chip says saved to account', html('panel-today').includes('계정에 저장됨. 다른 기기에서도 이어집니다.'));
    await ctx.__flush();
    check('cloud: no write when nothing changed', fk.calls.set.length === 1);
    T.dispatch('setStart', '2', '');
    await ctx.__flush();
    const n1 = fk.calls.set.length, t0 = T.S.t;
    T.dispatch('mark', id, 'hint'); T.dispatch('setStart', '2', ''); T.dispatch('breset', '0', ''); T.dispatch('retake', '', '');
    await ctx.__flush();
    check('cloud: pressing an already chosen button changes nothing and writes nothing', n1 === 2 && fk.calls.set.length === n1 && T.S.t === t0, [n1, fk.calls.set.length]);
  }
  {
    const fk = fakeClaude({ exists: false, data: () => undefined }, { fail: true });
    const { T, html, ctx } = boot({ claude: fk.claude });
    await tick();
    T.dispatch('mark', String(unseen[0].id), 'alone');
    await ctx.__flush(); await tick();
    check('cloud: unavailable set is retried once, chip switches, page keeps working', fk.calls.set.length === 2 && T.cloud === 'err' && html('panel-today').includes('계정 저장에 실패했습니다. 이 기기에는 저장됩니다.') && T.S.prob[String(unseen[0].id)].s === 'alone');
  }
  {
    const fk = fakeClaude({ exists: false, data: () => undefined }, { fail: true, code: 'invalid_argument' });
    const { T, html, ctx, store } = boot({ claude: fk.claude });
    await tick();
    T.dispatch('mark', String(unseen[0].id), 'alone');
    await ctx.__flush(); await tick();
    T.dispatch('mark', String(unseen[1].id), 'hint');
    await ctx.__flush(); await tick();
    check('cloud: invalid_argument stops cloud writes for the visit, local save goes on', fk.calls.set.length === 1 && T.cloud === 'off' && html('panel-today').includes('계정에 저장할 수 없어 이 기기에만 저장합니다.') && JSON.parse(store.get('honja.v1')).prob[String(unseen[1].id)].s === 'hint');
  }
  for (const [name, opts] of [['null uid', { uid: null }], ['null db namespace', { noDb: true }]]) {
    const fk = fakeClaude({ exists: false, data: () => undefined }, opts);
    let err = null, T = null, html = null;
    try { ({ T, html } = boot({ claude: fk.claude })); await tick(); T.dispatch('mark', String(unseen[0].id), 'alone'); } catch (e) { err = e; }
    check(`cloud: ${name} falls back to local storage without errors`, !err && T.cloud === 'local' && fk.calls.doc.length === 0 && html('panel-today').includes('이 기기에 저장 중'), err && err.message);
  }

  // 12. merge
  {
    const A = String(unseen[0].id), Bid = String(unseen[1].id), C = String(unseen[2].id);
    const local = { v: 1, t: 100, start: { n: 0, t: 100 }, prob: { [A]: { s: 'answer', d: '2026-11-01', n: 0, t: 100 }, [Bid]: { s: 'hint', d: '2026-11-02', n: 0, t: 100 }, [C]: { s: 'hint', d: '2026-11-03', n: 1, t: 300 } }, placement: { ans: [], t: 0 }, drills: { tools: {}, parsons: {}, breakit: {} } };
    const remote = { v: 1, t: 400, start: { n: 2, t: 400 }, prob: { [A]: { s: 'alone', d: '2026-11-05', n: 0, t: 200 }, [C]: { s: 'answer', d: '2026-11-03', n: 0, t: 250 } }, placement: { ans: [1, 2], t: 400 }, drills: { tools: { t1: { pick: 3, ok: true, t: 400 } }, parsons: {}, breakit: {} } };
    const fk = fakeClaude({ exists: true, data: () => remote });
    const { T, ctx, store, html } = boot({ store: [['honja.v1', JSON.stringify(local)]], claude: fk.claude });
    const firstPaint = html('panel-today').length > 0 && T.S.prob[A].s === 'answer';
    await tick();
    const m = T.S;
    check('merge: local renders first, then newer remote entry wins', firstPaint && m.prob[A].s === 'alone' && m.prob[Bid].s === 'hint' && m.prob[C].s === 'hint' && m.start.n === 2 && m.drills.tools.t1.ok === true && m.placement.ans.length === 2);
    check('merge: merged result written to localStorage', JSON.parse(store.get('honja.v1')).prob[A].s === 'alone');
    await ctx.__flush(); await tick();
    const w = fk.calls.set[0] || { prob: {} };
    check('merge: merged result saved to cloud once', fk.calls.set.length === 1 && w.prob[Bid] && w.prob[A].s === 'alone' && w.prob[C].s === 'hint');
  }

  console.log(failed ? `${failed} check(s) failed` : 'all checks passed');
  process.exitCode = failed ? 1 : 0;
})().catch(e => { console.log('FAIL crashed: ' + (e && e.stack || e)); process.exitCode = 1; });
