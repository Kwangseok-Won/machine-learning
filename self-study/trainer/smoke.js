const fs = require('fs');
const src = fs.readFileSync(process.argv[2], 'utf8');
const els = {};
const el = id => els[id] || (els[id] = { id, innerHTML: '', textContent: '', disabled: false, hidden: false, checked: false, addEventListener() {} });
global.document = { getElementById: el, addEventListener() {}, documentElement: { style: { setProperty() {} } } };
global.localStorage = { getItem() { return null; }, setItem() {} };
const harness = `
;(function () {
  const out = [];
  for (let c = 0; c < ST.length; c++) {
    prefs.cur = c;
    const st = ST[c];
    const views = st.views ? st.views.map(v => v[0]) : [null];
    for (const v of views) {
      if (v) st.setView(v);
      const run = runOf(st);
      const n = st.steps().length;
      prefs.predict = false; run.i = 0; run.a = {};
      for (let i = 0; i < n; i++) { run.i = i; render(); }
      prefs.predict = true; run.i = 0; run.a = {};
      let guard = 0, asked = 0, ok = 0;
      while (run.i < n - 1 && guard++ < 2000) {
        render();
        const va = askView(run, st.steps(), true);
        if (va.mode === 'open') {
          asked++;
          if (va.ask.o) {
            const good = va.ask.o.filter(o => o.ok).length;
            if (good !== 1) throw new Error(st.id + ' step ' + (run.i + 1) + ' has ' + good + ' correct options');
            pickOption(va.ask.o.findIndex(o => o.ok));
          } else pickCell(va.ask.cell[0], va.ask.cell[1]);
          if (run.a[run.i + 1].ok) ok++;
        }
        step(1);
      }
      render();
      if (run.i !== n - 1) throw new Error(st.id + ' stuck at ' + run.i);
      out.push((st.id + (v ? ':' + v : '')).padEnd(16) + ' steps ' + String(n).padStart(3) + '  asked ' + String(asked).padStart(3) + '  correct ' + String(ok).padStart(3) + '  after-notes ' + (AFTER[st.id] || []).length);
    }
  }
  prefs.cur = 1; ST[1].setView('pop'); render();
  out.push('compare panel present: ' + document.getElementById('after').innerHTML.includes('끝난 뒤의 두 지도'));
  return out;
})()`;
console.log(eval(src + harness).join('\n'));
