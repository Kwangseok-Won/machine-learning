// The words of the drawings, in every state that the controls can reach on a fine grid: no word over another word, no word
// outside its drawing, no NaN. Three widths: 1280 px, a 400 px phone and a narrow 340 px phone (7,905 states). With the
// engine files (LAB_DIR) also twelve of the reader's own runs, light and heavy boxes, at every 0.08 s (936 states more).
// usage (from the cone folder): node check/drive.js cone.html <empty scratch folder> check/words.js
module.exports = async (api) => {
  const HELP = `
    window.__scan = (fig) => {
      const out = [];
      for (const svg of document.querySelectorAll('[data-fig=' + fig + '] .fig > svg')) {
        const s = svg.getBoundingClientRect(), t = [...svg.querySelectorAll('text')].map((e) => [e.textContent, e.getBoundingClientRect()]).filter((x) => x[1].width > 0);
        t.forEach(([a, r], i) => {
          if (/NaN|undefined|Infinity/.test(a)) out.push('not a number: ' + a);
          if (r.left < s.left - 1 || r.right > s.right + 1 || r.top < s.top - 1 || r.bottom > s.bottom + 1.5) out.push('outside: ' + a);
          for (const [b, q] of t.slice(i + 1)) {
            const w = Math.min(r.right, q.right) - Math.max(r.left, q.left), h = Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top);
            if (w > 3 && h > 6) out.push(a + ' over ' + b);
          }
        });
      }
      return out;
    };
    window.__set = (id, v) => { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })); };
    window.__press = (sel) => document.querySelector(sel).click();
    window.__all = (fig, states) => { let n = 0; const bad = []; for (const [name, go] of states) { go(); n++; const o = __scan(fig); if (o.length) bad.push(name + ': ' + o.join('; ')); } return [n, bad]; };`;
  const RUNS = {
    contact: `function* () { for (const lay of ['p33', 'p34']) for (const show of ['box', 'finger', 'both']) { __press('[data-fig=contact] [data-lay=' + lay + ']'); __press('[data-fig=contact] [data-show=' + show + ']'); for (let d = 0; d <= 80; d++) yield [[lay, show, d].join('/'), () => __set('con-phi', d)]; } }`,
    wedge: `function* () { for (const mu of [0.1, 0.2, 0.3, 0.5, 0.75, 1, 1.2]) for (const m of [0.05, 0.12, 0.2, 0.3, 0.4]) for (let g = 0.5; g <= 3.51; g += 0.15) yield [[g.toFixed(2), m, mu].join('/'), () => { __set('wed-mu', mu); __set('wed-m', m); __set('wed-n', g.toFixed(2)); }]; }`,
    slope: `function* () { for (const mu of [0.1, 0.3, 0.5, 0.75, 1, 1.2]) for (let d = 0; d <= 55; d++) yield [d + '/' + mu, () => { __set('slo-mu', mu); __set('slo-d', d); }]; }`,
    bench: `function* () { for (const k of ['pyr1', 'ell10']) for (const g of ['0.8', '0.95', '1', '1.1', '1.5', '3']) { __press('[data-fig=bench] [data-key=' + k + ']'); __press('[data-fig=bench] [data-grip="' + g + '"]'); for (let t = 0; t <= 100; t += 2) yield [k + '/' + g + ' at ' + t, () => __set('ben-t', t)]; } }`,
    limit: `function* () { for (let d = 0; d <= 90; d += 7.5) yield [String(d), () => __set('lim-d', d)]; }`,
    creep: `function* () { for (const g of ['1.5', '3', '10']) yield [g, () => __press('[data-fig=creep] [data-grip="' + g + '"]')]; }`,
    calc: `function* () { for (const mu of [0.1, 0.3, 0.5, 1, 1.5]) for (const m of [0.05, 0.2, 0.5, 1, 2]) for (const a of [0, 2, 5]) for (const s of [1, 1.2, 1.5, 2, 3, 4]) yield [[m, mu, a, s].join('/'), () => { __set('cal-mu', mu); __set('cal-m', m); __set('cal-a', a); __set('cal-s', s); }]; }`,
  };
  // the reader's own runs: grip, mass, pad friction, cone, impratio
  const OWN = [[12, 1, 1.5, 'elliptic', 10], [7.4, 1, 1, 'pyramidal', 1], [3, 0.5, 1, 'pyramidal', 1], [12, 0.05, 1.5, 'elliptic', 100], [0.5, 0.05, 0.2, 'elliptic', 10], [0.5, 1, 1, 'elliptic', 10],
    [5, 1, 0.2, 'pyramidal', 1], [1.8, 0.5, 1.5, 'pyramidal', 1], [9.8, 1, 0.2, 'elliptic', 10], [2.6, 0.5, 1, 'elliptic', 10], [6, 0.3, 0.7, 'pyramidal', 10], [1, 0.1, 1, 'elliptic', 1]];
  const own = `function* () { for (const v of ${JSON.stringify(OWN)}) { __set('liv-n', v[0]); __set('liv-m', v[1]); __set('liv-mu', v[2]); __press('[data-cone=' + v[3] + ']'); __press('[data-imp="' + v[4] + '"]'); __press('[data-live=go]'); for (let t = 0; t <= 100; t += 4) yield [v.join('/') + ' at ' + t, () => { __set('ben-t', t); if (!document.querySelector('[data-role=source]').textContent.includes('이 브라우저')) throw new Error('not a run of the reader'); }]; } }`;
  let states = 0;
  for (const width of [1280, 400, 340]) {
    await api.view(width, 900, width < 900, false);
    await api.ev(HELP);                                                  // api.view loads the page anew, so the engine is started at every width
    if (api.hasLab) {
      await api.ev("document.querySelector('[data-fig=bench] details.live').open = true; document.querySelector('[data-live=begin]').click()");
      for (let i = 0; i < 80 && (await api.ev("document.querySelector('[data-role=live-panel]').hidden")); i++) await api.sleep(250);
      RUNS['bench '] = own;
    } else if (width === 1280) api.note('the reader\'s own runs are left out', 'no engine files (LAB_DIR)');
    for (const [fig, gen] of Object.entries(RUNS)) {
      const [n, bad] = await api.ev(`__all('${fig.trim()}', (${gen.replace('function*', 'function* states')})())`);
      states += n;
      api.check(`${width} px, ${fig.trim()}${fig.endsWith(' ') ? ', own runs' : ''}: the words of ${n} states stay apart and inside`, n > 2 && bad.length === 0, bad.slice(0, 3));
    }
  }
  api.note('states looked at', states);
  api.check('no error in the console', api.badLogs().length === 0, api.badLogs().slice(0, 3));
};
