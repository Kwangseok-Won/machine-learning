/* What an adapted lesson needs from the page it stands on: a hint under figures and tables wider than the screen, and
   folds that open when a link leads into them. page.js of this kit calls the parts; a chapter page that takes lessons in
   (more/<key>.md) calls lessonTools.start(). */
const lessonTools = (function () {
  'use strict';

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

  /* Opens the folds around a place. True when one of them was closed. */
  function openFolds(target) {
    let closed = false;
    for (let d = target && target.closest('details'); d; d = d.parentElement.closest('details')) { closed = closed || !d.open; d.open = true; }
    return closed;
  }
  const hashTarget = () => (location.hash.length > 1 ? document.getElementById(decodeURIComponent(location.hash.slice(1))) : null);

  /* Calls `then` when the formulas are set; gives up after about 10 s if the formula library never loads. */
  function afterFormulas(then) {
    let tries = 0;
    const look = () => {
      if (window.MathJax && MathJax.startup && MathJax.startup.promise) MathJax.startup.promise.then(then);
      else if (++tries < 50) setTimeout(look, 200);
    };
    look();
  }

  /* On a chapter page: its own script makes the contents list and fits the formulas. */
  function start() {
    const lead = () => { const t = hashTarget(); if (t && t.closest('.rm') && openFolds(t)) t.scrollIntoView({ behavior: 'instant' }); };
    fitWide();
    lead();
    window.addEventListener('hashchange', lead);
    window.addEventListener('resize', fitWide);
    document.addEventListener('toggle', (e) => { if (e.target.open && e.target.closest('.rm')) fitWide(); }, true);
    afterFormulas(fitWide);
  }
  return { fitWide, openFolds, hashTarget, afterFormulas, start };
})();
