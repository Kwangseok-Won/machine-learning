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

  const OUT_LABEL = {
    run: '검증된 실행 결과 (2026-11-26, 이 컴퓨터의 Python 3.14에서 영문판을 그대로 실행)',
    standin: 'ROS 없이 재현 (2026-11-26). 이 컴퓨터에는 ROS 2가 없어 rclpy, tf2, robot_state_publisher, check_urdf를 흉내 낸 작은 대역(stand-in) 위에서 영문판을 돌렸습니다. 숫자는 원고나 강사가 적은 기대 출력과 같고, 1e-16 자리의 반올림 오차만 다를 수 있습니다. ROS 실행 결과는 아닙니다. check_urdf 줄과 경고·오류 문구는 대역이 만든 글입니다. 실제 ROS 출력은 본문의 원고 출력을 보세요.',
  };
  const NO_OUT = {
    helper: '다른 예제가 불러 쓰는 도우미 모듈이라 따로 출력이 없습니다.',
    data: '로봇 설명 파일이라 출력이 없습니다. 이 파일을 읽는 예제의 출력을 보세요.',
    noros: '이 컴퓨터에는 ROS 2와 Docker가 없어 실행하지 못했습니다. 원고나 슬라이드에서 옮긴 출력은 본문에 있습니다.',
  };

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
    const out = item.output
      ? `<div class="out-label${item.kind === 'standin' ? ' standin' : ''}">${esc(OUT_LABEL[item.kind] || '')}</div>${note}
         <pre class="out">${esc(item.output)}</pre>`
      : `<div class="out-label">${esc(NO_OUT[item.kind] || '(출력 없음)')}</div>`;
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
    // code blocks, widgets and formulas change the page height after the browser jumped to #hash; jump again
    const again = () => { const t = location.hash && location.hash.length > 1 && document.getElementById(location.hash.slice(1)); if (t) t.scrollIntoView({ behavior: 'instant' }); };
    again();
    let tries = 0;                    // give up after about 10 s if the formula library never loads
    // an inline formula wider than its paragraph (phones) gets its own scrolling line
    const fitMath = () => {
      for (const m of document.querySelectorAll('mjx-container:not([display])')) {
        m.classList.remove('mjx-wide');
        if (m.getBoundingClientRect().width > m.parentElement.clientWidth) m.classList.add('mjx-wide');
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
