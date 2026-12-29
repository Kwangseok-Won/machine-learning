/* Page behaviour: code blocks from the embedded R/en files, table of contents, widgets start-up. */
(function () {
  'use strict';
  const CODE = JSON.parse(document.getElementById('code-data').textContent);
  // source and verified output travel as plain-text script blocks so the page source stays readable
  const textOf = (s) => s.textContent.replace(/^\n/, '').replace(/\n$/, '');
  for (const s of document.querySelectorAll('script[data-code-src]')) if (CODE[s.dataset.codeSrc]) CODE[s.dataset.codeSrc].source = textOf(s);
  for (const s of document.querySelectorAll('script[data-code-out]')) if (CODE[s.dataset.codeOut]) CODE[s.dataset.codeOut].output = textOf(s);

  const KEYWORDS = new Set(('False None True and as assert break class continue def del elif else except finally for from global if import in is ' +
    'lambda nonlocal not or pass raise return try while with yield').split(' '));
  const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  function highlight(src) {
    const re = /(#[^\n]*)|("""[\s\S]*?"""|'''[\s\S]*?'''|[rbfRBF]{0,2}"(?:\\.|[^"\\\n])*"|[rbfRBF]{0,2}'(?:\\.|[^'\\\n])*')|(\b\d+(?:\.\d+)?(?:e[-+]?\d+)?\b)|([A-Za-z_]\w*)/g;
    let out = '', last = 0, m;
    while ((m = re.exec(src))) {
      out += esc(src.slice(last, m.index));
      if (m[1]) out += `<span class="tok-c">${esc(m[1])}</span>`;
      else if (m[2]) out += `<span class="tok-s">${esc(m[2])}</span>`;
      else if (m[3]) out += `<span class="tok-n">${m[3]}</span>`;
      else out += KEYWORDS.has(m[4]) ? `<span class="tok-k">${m[4]}</span>` : m[4];
      last = re.lastIndex;
    }
    return out + esc(src.slice(last));
  }

  /* The one function that renders a code block. el carries data-file = path relative to R/en.
     The verified output sits in its own <pre data-output-for="..."> so a runner can replace it. */
  function renderCodeBlock(el) {
    const file = el.dataset.file, item = CODE[file];
    if (!item) { el.textContent = '코드 파일을 찾지 못했습니다: ' + file; return; }
    const name = file.split('/').pop();
    const details = document.createElement('details');
    const gloss = item.glossary.length
      ? `<div class="tbl"><table class="gloss"><caption>이 파일의 이름 대응 (슬라이드의 한국어 이름 → 여기의 영어 이름)</caption>
          <thead><tr><th>슬라이드 (한국어)</th><th>여기 (영어)</th></tr></thead><tbody>${item.glossary.map(([ko, en]) =>
            `<tr><td>${esc(ko)}</td><td>${en.map((n) => `<code>${esc(n)}</code>`).join(', ')}</td></tr>`).join('')}</tbody></table></div>`
      : '';
    const output = item.helper
      ? '출력 없음. 다른 예제가 불러 쓰는 도우미 모듈입니다.'
      : esc(item.output || '(출력 없음)');
    // @if runner
    const id = 'code-' + file.replace(/[^\w]+/g, '-');
    const lines = item.source.split('\n').length;
    let codeArea, runArea = '';
    if (item.helper) {
      codeArea = `<pre class="src"><code>${highlight(item.source)}</code></pre>
         <p class="run-note">예제를 실행할 때는 이 모듈의 원본을 불러옵니다. 편집한 사본은 복사해서 사용할 수 있습니다.</p>`;
    } else if (item.blocker) {
      codeArea = `<pre class="src"><code>${highlight(item.source)}</code></pre>
         <p class="run-note">${esc(item.blocker)}</p>`;
    } else {
      codeArea = `<label class="edit-label" for="${id}">영문 코드 (고쳐서 실행해 볼 수 있습니다)</label>
         <textarea class="src-edit" id="${id}" rows="${Math.min(lines + 1, 60)}" wrap="off" spellcheck="false" autocapitalize="off" autocomplete="off">${esc(item.source)}</textarea>
         <div class="run-bar">
           <button type="button" class="b main run-btn">실행</button>
           <button type="button" class="b reset-btn">원래대로</button>
           <span class="run-status" role="status" aria-live="polite"></span>
         </div>`;
      runArea = `<div class="live" hidden>
           <div class="out-label">지금 이 화면에서 실행한 결과 <span class="match"></span></div>
           <pre class="out live-out"></pre>
           <div class="figs"></div>
         </div>`;
    }
    // @end
    // @if web
    // the web build has no Python runner: every block shows its code read-only
    const codeArea = `<pre class="src"><code>${highlight(item.source)}</code></pre>`, runArea = '';
    // @end
    // the figures that the verified run saved (img/ next to the page); the lazy load waits until the block opens
    const figs = (item.figures || []).length
      ? `<div class="vfigs">${item.figures.map(([src, w, h]) => {
        const fig = src.split('/').pop();
        return `<figure><img src="${esc(src)}" width="${w}" height="${h}" loading="lazy" alt="${esc(name)}가 저장한 그림 ${esc(fig)} (영문판 실행)">
          <figcaption>${esc(fig)} · 영문판 실행으로 저장한 그림</figcaption></figure>`;
      }).join('')}</div>`
      : '';
    details.innerHTML =
      `<summary><span class="fname">${esc(name)}</span><span class="hint">${esc(item.role)} · 영문 코드 펼치기</span></summary>
       <div class="body">
         <div class="meta"><a href="${esc(item.upstream)}" target="_blank" rel="noopener">교재 원본 (GitHub)</a><span>영문판 R/en/${esc(file)}</span>${item.saves ? `<span>그림 저장: ${esc(item.saves)}</span>` : ''}</div>
         ${codeArea}
         <div class="out-label">검증된 실행 결과 (${esc(item.verified)}, 학습자 PC의 Python 3.14에서 원본 영문판을 그대로 실행)</div>
         <pre class="out" data-output-for="${esc(file)}">${output}</pre>
         ${figs}
         ${runArea}
         ${gloss}
       </div>`;
    el.replaceChildren(details);
    // @if runner
    if (!item.helper && !item.blocker) wireRunner(details, file, item);
    // @end
  }
  // @if runner

  /* 실행 / 원래대로 for one example. Python itself lives in runner.js (window.PyRunner). */
  const HELPERS = {};
  for (const s of document.querySelectorAll('script[data-helper-src]')) HELPERS[s.dataset.helperSrc] = textOf(s);
  for (const [rel, it] of Object.entries(CODE)) if (it.helper) HELPERS[rel] = it.source;
  const norm = (s) => s.replace(/[ \t]+$/gm, '').replace(/\s+$/, '');
  const NUM = /[-+]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?/gi;
  /* 'same' | 'roundoff' (only numbers below 1e-9 differ, e.g. a check error of 3.5e-16 vs 4.0e-16) | 'diff' */
  function compareOutputs(live, verified) {
    const a = norm(live), b = norm(verified);
    if (a === b) return 'same';
    if (a.replace(NUM, '#') !== b.replace(NUM, '#')) return 'diff';
    const na = a.match(NUM) || [], nb = b.match(NUM) || [];
    if (na.length !== nb.length) return 'diff';
    for (let i = 0; i < na.length; i++) {
      if (na[i] === nb[i]) continue;
      if (!(Math.abs(+na[i]) < 1e-9 && Math.abs(+nb[i]) < 1e-9)) return 'diff';
    }
    return 'roundoff';
  }
  const blocks = [];

  function setUnavailable(b) {
    b.run.disabled = true;
    b.status.className = 'run-status off';
    b.status.textContent = '이 화면에서는 파이썬을 실행할 수 없습니다. ' + window.PyRunner.failText + ' 아래의 검증된 결과를 참고해 주십시오.';
  }

  function wireRunner(details, file, item) {
    const b = {
      area: details.querySelector('.src-edit'),
      run: details.querySelector('.run-btn'),
      reset: details.querySelector('.reset-btn'),
      status: details.querySelector('.run-status'),
      live: details.querySelector('.live'),
      out: details.querySelector('.live-out'),
      match: details.querySelector('.match'),
      figs: details.querySelector('.figs'),
    };
    blocks.push(b);
    const R = window.PyRunner;
    if (!R) { b.run.disabled = true; b.status.textContent = '실행 기능을 불러오지 못했습니다.'; return; }
    if (R.state === 'failed') setUnavailable(b);
    function publishNames(names) {
      b.area.dispatchEvent(new CustomEvent('study-python-names', { bubbles: true, detail: names }));
    }
    // A reset can happen while Pyodide is loading or this example is queued.
    let revision = 0;
    b.reset.addEventListener('click', () => {
      revision++;
      publishNames(null);
      b.area.value = item.source;
      b.live.hidden = true;
      b.figs.replaceChildren();
      if (R.state !== 'failed') { b.status.className = 'run-status'; b.status.textContent = ''; }
    });
    b.run.addEventListener('click', async () => {
      const run = ++revision;
      publishNames(null);
      const code = b.area.value;
      b.run.disabled = true;
      b.status.className = 'run-status busy';
      b.status.textContent = R.state === 'ready' ? '실행하는 중입니다.' : '파이썬을 준비하는 중입니다. 처음 한 번은 시간이 걸립니다.';
      const onStatus = (t) => { if (run === revision) b.status.textContent = t; };
      let res;
      try {
        res = await R.run(file, code, HELPERS, onStatus);
      } catch (e) {
        if (run === revision) publishNames(null);
        if (R.state === 'failed') { blocks.forEach(setUnavailable); return; }
        b.run.disabled = false;
        if (run !== revision) return;
        b.status.className = 'run-status off';
        b.status.textContent = '실행하지 못했습니다: ' + (e && e.message ? e.message.split('\n')[0] : String(e));
        return;
      }
      b.run.disabled = false;
      if (run !== revision) return;
      publishNames(res.ok ? res.names : null);
      b.out.textContent = res.out || '(출력 없음)';
      b.out.classList.toggle('err', !res.ok);
      const edited = norm(code) !== norm(item.source);
      const cmp = compareOutputs(res.out, item.output);
      b.match.className = 'match ' + (cmp === 'diff' ? 'diff' : 'same');
      b.match.textContent = cmp === 'same' ? '검증된 결과와 같습니다'
        : cmp === 'roundoff' ? '같습니다. 1e-9보다 작은 반올림 오차 숫자만 다릅니다'
          : edited ? '코드를 고쳐서 결과가 달라졌습니다' : '검증된 결과와 다릅니다';
      b.match.title = cmp === 'roundoff' ? '컴퓨터마다 부동소수점 계산의 마지막 자리가 조금씩 다를 수 있습니다.' : '';
      b.figs.replaceChildren(...res.images.map(([name, data]) => {
        const fig = document.createElement('figure');
        const img = document.createElement('img');
        img.src = 'data:image/png;base64,' + data;
        img.alt = name + ' (이 화면에서 그린 그림)';
        const cap = document.createElement('figcaption');
        cap.textContent = name;
        fig.append(img, cap);
        return fig;
      }));
      b.live.hidden = false;
      b.status.className = 'run-status' + (res.ok ? '' : ' off');
      b.status.textContent = res.ok ? '실행을 마쳤습니다.' : '오류로 멈췄습니다. 아래 메시지를 확인해 주십시오.';
    });
  }

  if (window.PyRunner) {
    window.PyRunner.onChange((st, msg) => {
      if (st === 'loading') blocks.forEach((b) => { if (b.status.classList.contains('busy')) b.status.textContent = msg; });
    });
    // no WebAssembly means no Python here; say so at load, before anyone presses 실행
    if (!window.PyRunner.wasmAllowed()) window.PyRunner.run('', '', {}, () => {}).catch(() => blocks.forEach(setUnavailable));
  }
  // @end
  window.renderCodeBlock = renderCodeBlock;

  function buildToc() {
    const list = document.getElementById('toc-list');
    const heads = [...document.querySelectorAll('main h2[id]')];
    const links = heads.map((hd) => {
      const a = document.createElement('a');
      a.href = '#' + hd.id; a.textContent = hd.dataset.short || hd.textContent;
      const li = document.createElement('li'); li.append(a); list.append(li);
      a.addEventListener('click', () => { const d = document.getElementById('toc-details'); if (window.innerWidth <= 980) d.open = false; });
      return a;
    });
    const now = document.getElementById('toc-now');
    let pending = false;
    const mark = () => {
      pending = false;
      let cur = heads[0];
      for (const hd of heads) if (hd.getBoundingClientRect().top < 140) cur = hd;
      links.forEach((a) => a.classList.toggle('on', a.hash === '#' + cur.id));
      now.textContent = cur.dataset.short || cur.textContent;
    };
    window.addEventListener('scroll', () => { if (!pending) { pending = true; requestAnimationFrame(mark); } }, { passive: true });
    mark();
    // wide screens show the list as a rail (always open); phones start with it folded
    const d = document.getElementById('toc-details');
    const wide = window.matchMedia('(min-width: 981px)');
    const sync = () => { d.open = wide.matches; };
    sync();
    wide.addEventListener('change', sync);
  }

  /* A link to a code block (#code-<file>, from the lab blocks) opens the folded block it lands on. */
  function target() {
    if (!location.hash || location.hash.length < 2) return null;
    let id = location.hash.slice(1);
    try { id = decodeURIComponent(id); } catch (e) { /* keep the raw hash */ }
    return document.getElementById(id);
  }
  function openTarget() {
    const t = target();
    const d = t && t.classList.contains('code') && t.querySelector('details');
    if (d) d.open = true;
  }

  // The reader's first wheel, touch, pointer, mouse or key, or an address that names another place: from then on
  // the page no longer jumps to #hash by itself. A jump made later (after the formulas are typeset, say) would pull
  // the reader away from where they went, or cut short the scroll to a section they clicked in the contents.
  let readerMoved = false;
  const openedHash = location.hash;
  ['wheel', 'touchstart', 'pointerdown', 'mousedown', 'keydown'].forEach((type) => {
    window.addEventListener(type, () => { readerMoved = true; }, { capture: true, passive: true });
  });

  function start() {
    document.querySelectorAll('.code[data-file]').forEach(renderCodeBlock);
    buildToc();
    if (window.initWidgets) window.initWidgets();
    openTarget();
    window.addEventListener('hashchange', openTarget);
    // code blocks, widgets and formulas change the page height after the browser jumped to #hash; jump again,
    // unless the reader has moved since the page opened (readerMoved)
    const again = () => { if (readerMoved || location.hash !== openedHash) return; const t = target(); if (t) t.scrollIntoView({ behavior: 'instant' }); };
    again();
    let tries = 0;                    // give up after about 10 s if the formula library never loads
    // an inline formula wider than its paragraph (phones) gets its own scrolling line
    const fitMath = () => {
      for (const m of document.querySelectorAll('mjx-container:not([display])')) {
        m.classList.remove('mjx-wide');
        // the block around it: a formula inside <strong> or <a> has an inline parent, whose clientWidth is 0
        const line = m.closest('p, li, td, th, dt, dd, summary, figcaption, h2, h3, h4, div').clientWidth;
        if (line && m.getBoundingClientRect().width > line) m.classList.add('mjx-wide');
      }
    };
    const mj = () => {
      if (window.MathJax && MathJax.startup && MathJax.startup.promise) {
        MathJax.startup.promise.then(() => { fitMath(); again(); });
        window.addEventListener('resize', fitMath);
      } else if (++tries < 50) setTimeout(mj, 200);
    };
    mj();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
