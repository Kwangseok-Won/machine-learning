/* Page behaviour: code blocks from the embedded R/en files, table of contents, widgets start-up.
   Adapted from the chapter-5 page (R/ch5/page/page.js), itself from the day-2 page, without the Python runner:
   code is read-only here. Chapter 6 adds URDF/xacro (XML) and shell colouring and four kinds of output labels. */
(function () {
  'use strict';
  const CODE = JSON.parse(document.getElementById('code-data').textContent);
  const GLOSSARY = CODE['@glossary'] || [];   // [korean, [english names]] pairs; each file lists indices into it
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
  // URDF and xacro: comments, quoted attribute values and tag names
  function highlightXml(src) {
    const re = /(<!--[\s\S]*?-->)|("[^"\n]*")|(<\/?[\w:.-]+|\/?>)/g;
    let out = '', last = 0, m;
    while ((m = re.exec(src))) {
      out += esc(src.slice(last, m.index));
      if (m[1]) out += `<span class="tok-c">${esc(m[1])}</span>`;
      else if (m[2]) out += `<span class="tok-s">${esc(m[2])}</span>`;
      else out += `<span class="tok-k">${esc(m[3])}</span>`;
      last = re.lastIndex;
    }
    return out + esc(src.slice(last));
  }
  // shell and PowerShell: comments and quoted strings only
  function highlightShell(src) {
    const re = /(^[ \t]*#[^\n]*|[ \t]#[^\n]*)|("(?:\\.|[^"\\\n])*"|'[^'\n]*')/gm;
    let out = '', last = 0, m;
    while ((m = re.exec(src))) {
      out += esc(src.slice(last, m.index));
      out += m[1] ? `<span class="tok-c">${esc(m[1])}</span>` : `<span class="tok-s">${esc(m[2])}</span>`;
      last = re.lastIndex;
    }
    return out + esc(src.slice(last));
  }
  const colour = (lang, src) => (lang === 'xml' ? highlightXml(src) : lang === 'python' ? highlight(src) : highlightShell(src));

  // The build gives every file its output label (item.label: a container run of 2026-12-02, a Windows run, or why
  // there is no output) and a note (item.note) that compares a run with the output quoted in the notes; a file that
  // an example script runs names that script (item.runby, links to its code block).

  /* The one function that renders a code block. el carries data-file = path relative to R/en. */
  function renderCodeBlock(el) {
    const file = el.dataset.file, item = CODE[file];
    if (!item) { el.textContent = '코드 파일을 찾지 못했습니다: ' + file; return; }
    const name = file.split('/').slice(1).join('/');
    const details = document.createElement('details');
    const gloss = item.glossary.length
      ? `<div class="tbl"><table class="gloss"><caption>이 파일의 이름 대응 (슬라이드의 한국어 이름 → 여기의 영어 이름)</caption>
          <thead><tr><th>슬라이드 (한국어)</th><th>여기 (영어)</th></tr></thead><tbody>${item.glossary.map((i) => GLOSSARY[i]).map(([ko, en]) =>
            `<tr><td>${esc(ko)}</td><td>${en.map((n) => `<code>${esc(n)}</code>`).join(', ')}</td></tr>`).join('')}</tbody></table></div>`
      : '';
    const origin = `<span>${esc(item.origin)}</span>` +
      (item.upstream ? `<a href="${esc(item.upstream)}" target="_blank" rel="noopener">교재 원본 (GitHub)</a>` : '<span>교재 저장소에는 없는 수업용 파일</span>');
    const note = item.note ? `<div class="out-note">${esc(item.note)}</div>` : '';
    const runby = item.runby.length
      ? `<div class="out-note">${item.runby.map((s) => `<a href="#code-${esc(s)}">${esc(s)}</a>`).join(', ')}</div>`
      : '';
    const out = item.output
      ? `<div class="out-label">${esc(item.label)}</div>${note}
         <pre class="out">${esc(item.output)}</pre>`
      : `<div class="out-label">${esc(item.label || '(출력 없음)')}</div>${runby}${note}`;
    details.innerHTML =
      `<summary><span class="fname">${esc(name)}</span><span class="hint">${esc(item.role)} · 영문 코드 펼치기</span></summary>
       <div class="body">
         <div class="meta">${origin}<span>self-study/robotics/en/${esc(file)}</span>${item.saves ? `<span>저장하는 파일: ${esc(item.saves)}</span>` : ''}</div>
         <pre class="src"><code>${colour(item.lang, item.source)}</code></pre>
         ${out}
         ${gloss}
       </div>`;
    el.replaceChildren(details);
  }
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
    // short snippets from the notes get the same colouring as the code blocks
    document.querySelectorAll('.snip pre[data-lang="python"] code').forEach((c) => { c.innerHTML = highlight(c.textContent); });
    document.querySelectorAll('.snip pre[data-lang="xml"] code').forEach((c) => { c.innerHTML = highlightXml(c.textContent); });
    buildToc();
    // the lab blocks link each example's file name to its code block (#code-<file>): open that block
    const openCode = (id) => {
      const el = id && document.getElementById(id);
      const d = el && el.classList.contains('code') && el.querySelector('details');
      if (d) d.open = true;
    };
    const hashId = () => (location.hash.length > 1 ? decodeURIComponent(location.hash.slice(1)) : '');
    openCode(hashId());
    window.addEventListener('hashchange', () => openCode(hashId()));
    document.addEventListener('click', (e) => {
      const a = e.target.closest && e.target.closest('a[href^="#code-"]');
      if (a) openCode(decodeURIComponent(a.getAttribute('href').slice(1)));
    });
    // widgets.js is a separate file published next to the page; without it the widget places stay empty and hidden
    if (window.initWidgets) { try { window.initWidgets(); } catch (e) { console.error(e); } }
    // code blocks, widgets and formulas change the page height after the browser jumped to #hash; jump again,
    // unless the reader has moved since the page opened (readerMoved)
    const again = () => { if (readerMoved || location.hash !== openedHash) return; const t = location.hash && location.hash.length > 1 && document.getElementById(location.hash.slice(1)); if (t) t.scrollIntoView({ behavior: 'instant' }); };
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
