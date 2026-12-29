/* Page behaviour of the chapter-13 page: table of contents, colouring of the class-code snippets, formula fitting,
   and the jump to #hash after formulas changed the page height. The 3D figures are fig3d.js (a module of its own).
   Adapted from the chapter-12 page script without its code blocks and widgets. */
(function () {
  'use strict';
  const KEYWORDS = new Set(('False None True and as assert break class continue def del elif else except finally for from global if import in is ' +
    'lambda nonlocal not or pass raise return try while with yield').split(' '));
  const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  // identifiers may be Korean (the class code keeps its Korean names), so letters are matched with \p{L}
  function highlight(src) {
    const re = /(#[^\n]*)|("""[\s\S]*?"""|'''[\s\S]*?'''|[rbfRBF]{0,2}"(?:\\.|[^"\\\n])*"|[rbfRBF]{0,2}'(?:\\.|[^'\\\n])*')|(\b\d+(?:\.\d+)?(?:e[-+]?\d+)?\b)|([\p{L}_][\p{L}\p{N}_]*)/gu;
    let out = '', last = 0, m;
    while ((m = re.exec(src))) {
      out += esc(src.slice(last, m.index));
      if (m[1]) out += `<span class="tok-c">${esc(m[1])}</span>`;
      else if (m[2]) out += `<span class="tok-s">${esc(m[2])}</span>`;
      else if (m[3]) out += `<span class="tok-n">${m[3]}</span>`;
      else out += KEYWORDS.has(m[4]) ? `<span class="tok-k">${m[4]}</span>` : esc(m[4]);
      last = re.lastIndex;
    }
    return out + esc(src.slice(last));
  }
  window.highlightPython = highlight;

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
    return links.length;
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
    document.querySelectorAll('.snip pre[data-lang="python"] code').forEach((c) => { c.innerHTML = highlight(c.textContent); });
    buildToc();
    // formulas and the 3D figures change the page height after the browser jumped to #hash; jump again,
    // unless the reader has moved since the page opened (readerMoved)
    const again = () => { if (readerMoved || location.hash !== openedHash) return; const t = location.hash && location.hash.length > 1 && document.getElementById(decodeURIComponent(location.hash.slice(1))); if (t) t.scrollIntoView({ behavior: 'instant' }); };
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
