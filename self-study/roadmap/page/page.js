/* Page behaviour: the contents list with the parts of the lesson being read, a hint on figures and tables wider than the screen,
   formulas wider than their line, folds that open when a link leads into them, and the jump to #hash after the formulas
   changed the page height. Adapted from the chapter-13 page script. */
(function () {
  'use strict';

  function buildToc() {
    const list = document.getElementById('toc-list');
    const details = document.getElementById('toc-details');
    const entries = [];                                       // {head, a, li} in page order; li is the lesson's item
    const link = (hd, parent) => {
      const a = document.createElement('a');
      a.href = '#' + hd.id; a.textContent = hd.dataset.short || hd.textContent;
      a.addEventListener('click', () => { if (window.innerWidth <= 980) details.open = false; });
      const li = document.createElement('li'); li.append(a); parent.append(li);
      return { a, li };
    };
    let lesson = null, parts = null;
    for (const hd of document.querySelectorAll('main h2[id], main h3[id]')) {
      if (hd.tagName === 'H2') {
        lesson = link(hd, list); parts = null;
        entries.push({ hd, a: lesson.a, li: lesson.li, top: hd });
      } else if (lesson) {
        if (!parts) { parts = document.createElement('ol'); lesson.li.append(parts); }
        const part = link(hd, parts);
        entries.push({ hd, a: part.a, li: lesson.li });
      }
    }
    const now = document.getElementById('toc-now');
    let pending = false;
    const mark = () => {
      pending = false;
      let cur = entries[0];
      for (const e of entries) if (e.hd.getBoundingClientRect().top < 140) cur = e;
      for (const e of entries) {
        e.a.classList.toggle('on', e === cur || Boolean(e.top && e.li === cur.li));      // the lesson and its part
        if (e === cur) e.a.setAttribute('aria-current', 'location'); else e.a.removeAttribute('aria-current');
        if (e.top) e.li.classList.toggle('open', e.li === cur.li);
      }
      now.textContent = cur.hd.dataset.short || cur.hd.textContent;
    };
    window.addEventListener('scroll', () => { if (!pending) { pending = true; requestAnimationFrame(mark); } }, { passive: true });
    mark();
    // wide screens show the list as a rail (always open); phones start with it folded
    const wide = window.matchMedia('(min-width: 981px)');
    const sync = () => { details.open = wide.matches; };
    sync();
    wide.addEventListener('change', sync);
  }

  /* A figure or a table wider than its box scrolls inside it: say so, and let the keyboard reach it. */
  function fitWide() {
    for (const box of document.querySelectorAll('figure.lf .lf-scroll, .rm .tbl')) {
      const [marked, name, words] = box.matches('.tbl') ? [box, 'tbl-hint', '표를 옆으로 밀면 나머지가 보입니다.'] : [box.closest('figure'), 'lf-hint', '그림을 옆으로 밀면 나머지가 보입니다.'];
      const wide = box.scrollWidth > box.clientWidth + 1;
      if (wide && !box.nextElementSibling?.classList.contains(name)) {
        const hint = document.createElement('p');
        hint.className = name; hint.textContent = words;
        box.after(hint);
      }
      marked.classList.toggle('wide', wide);
      if (wide) box.tabIndex = 0; else box.removeAttribute('tabindex');
    }
  }

  /* An inline formula wider than its paragraph (phones) gets a line of its own that scrolls. */
  function fitMath() {
    for (const m of document.querySelectorAll('mjx-container:not([display])')) {
      m.classList.remove('mjx-wide');
      const line = m.closest('p, li, td, th, summary, .choices span, div').clientWidth;
      if (line && m.getBoundingClientRect().width > line) m.classList.add('mjx-wide');
    }
  }

  function openFolds(target) {
    for (let d = target && target.closest('details'); d; d = d.parentElement.closest('details')) d.open = true;
  }
  const hashTarget = () => (location.hash.length > 1 ? document.getElementById(decodeURIComponent(location.hash.slice(1))) : null);

  // The reader's first wheel, touch, pointer, mouse or key, or an address that names another place: from then on
  // the page no longer jumps to #hash by itself.
  let readerMoved = false;
  const openedHash = location.hash;
  ['wheel', 'touchstart', 'pointerdown', 'mousedown', 'keydown'].forEach((type) => {
    window.addEventListener(type, () => { readerMoved = true; }, { capture: true, passive: true });
  });

  function start() {
    buildToc();
    fitWide();
    openFolds(hashTarget());
    window.addEventListener('hashchange', () => openFolds(hashTarget()));
    // a fold hides its figures, tables and formulas: they are measured when it opens
    document.addEventListener('toggle', (e) => { if (e.target.open && e.target.closest('main')) { fitMath(); fitWide(); } }, true);
    const again = () => { if (readerMoved || location.hash !== openedHash) return; const t = hashTarget(); if (t) t.scrollIntoView({ behavior: 'instant' }); };
    again();
    window.addEventListener('resize', () => { fitMath(); fitWide(); });
    let tries = 0;                                            // give up after about 10 s if the formula library never loads
    const mj = () => {
      if (window.MathJax && MathJax.startup && MathJax.startup.promise) MathJax.startup.promise.then(() => { fitMath(); fitWide(); again(); });
      else if (++tries < 50) setTimeout(mj, 200);
    };
    mj();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
