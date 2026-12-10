/* Page behaviour of the team-project page: table of contents, colours for the short Python snippets, the check
   lists (ticks are kept in this browser only), the copy buttons of the drafts' Markdown source, and opening a draft
   card that a link points to. Adapted from the chapter-5 page (R/ch5/page/page.js) without code blocks and widgets. */
(function () {
  'use strict';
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

  /* Check lists: which boxes are ticked is kept in localStorage. Storage can be blocked or empty (a private
     window, a preview), so every access sits in try and catch and the page works without it. */
  const CHECK_KEY = 'team-page-checks';
  function loadChecks() {
    try {
      const saved = JSON.parse(localStorage.getItem(CHECK_KEY) || '{}');
      return saved && typeof saved === 'object' ? saved : {};
    } catch (e) { return {}; }
  }
  function saveChecks(state) {
    try { localStorage.setItem(CHECK_KEY, JSON.stringify(state)); } catch (e) { /* ticks then last until the page is closed */ }
  }
  function startChecks() {
    const state = loadChecks();
    for (const box of document.querySelectorAll('input[data-check]')) {
      box.checked = state[box.dataset.check] === true;
      box.addEventListener('change', () => {
        if (box.checked) state[box.dataset.check] = true; else delete state[box.dataset.check];
        saveChecks(state);
      });
    }
  }

  /* Copy buttons: the Markdown source of a draft. Without clipboard access the text is selected instead. */
  function startCopy() {
    document.addEventListener('click', (e) => {
      const button = e.target.closest && e.target.closest('button.copy-md');
      if (!button) return;
      const pre = document.getElementById(button.dataset.copyFrom);
      const say = button.parentElement.querySelector('.copy-say');
      if (!pre) return;
      const select = () => {
        const range = document.createRange(); range.selectNodeContents(pre);
        const sel = window.getSelection(); sel.removeAllRanges(); sel.addRange(range);
        if (say) say.textContent = '원문을 골라 두었습니다. Ctrl+C로 복사합니다.';
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(pre.textContent).then(() => { if (say) say.textContent = '복사했습니다.'; }, select);
      } else select();
    });
  }

  /* A link to a draft card (#draft-<name>) or a code card (#code-<name>) opens its reading part. */
  function openDraft(id) {
    const el = id && document.getElementById(id);
    if (!el || !el.classList.contains('draft')) return;
    const d = el.querySelector('details.draft-body');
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
    document.querySelectorAll('.snip pre[data-lang="python"] code').forEach((c) => { c.innerHTML = highlight(c.textContent); });
    buildToc();
    startChecks();
    startCopy();
    const hashId = () => { try { return location.hash.length > 1 ? decodeURIComponent(location.hash.slice(1)) : ''; } catch (e) { return ''; } };
    openDraft(hashId());
    window.addEventListener('hashchange', () => openDraft(hashId()));
    document.addEventListener('click', (e) => {
      const a = e.target.closest && e.target.closest('a[href^="#draft-"], a[href^="#code-"]');
      if (a) openDraft(decodeURIComponent(a.getAttribute('href').slice(1)));
    });
    // opening a card changes the page height after the browser jumped to #hash; jump again, unless the
    // reader has moved since the page opened (readerMoved)
    const t = !readerMoved && location.hash === openedHash && hashId() && document.getElementById(hashId());
    if (t) t.scrollIntoView({ behavior: 'instant' });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
