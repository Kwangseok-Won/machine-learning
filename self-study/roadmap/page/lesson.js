/* What an adapted lesson needs from the page it stands on: tables that fit, a hint under wide figures, and folds
   that open when a link leads into them. page.js of this kit calls the parts; a chapter page that takes lessons in
   (more/<key>.md) calls lessonTools.start(). */
const lessonTools = (function () {
  'use strict';

  /* Keep the original headers for assistive technology. The visible copy may include a typeset formula. */
  function copyHeading(label) {
    const cell = label.parentElement;
    const head = cell.closest('table').tHead.rows[0].cells[cell.cellIndex];
    label.replaceChildren(...Array.from(head.childNodes, (node) => node.cloneNode(true)));
  }

  function labelRows(table) {
    if (table.querySelector('.tbl-label')) return;
    // Explicit roles retain the table structure when the narrow layout changes CSS display.
    table.setAttribute('role', 'table');
    for (const group of [table.tHead, ...table.tBodies]) {
      group.setAttribute('role', 'rowgroup');
      for (const row of group.rows) {
        row.setAttribute('role', 'row');
        for (const cell of row.cells) {
          const header = cell.tagName === 'TH';
          cell.setAttribute('role', header ? 'columnheader' : 'cell');
          if (header) continue;
          const label = document.createElement('span');
          label.className = 'tbl-label tex2jax_ignore';
          label.setAttribute('aria-hidden', 'true');
          const value = document.createElement('span');
          value.append(...cell.childNodes);
          cell.append(label, value);
          copyHeading(label);
        }
      }
    }
  }

  /* Measure the natural table widths together. Short tables, including numeric comparisons, stay side by side. */
  const widths = new WeakMap();
  function fitTables(changedText = false) {
    const boxes = [...document.querySelectorAll('.rm .tbl')].filter((box) => {
      const width = box.clientWidth;
      if (!changedText && widths.get(box) === width) return false;
      widths.set(box, width);
      return width > 0;
    });
    for (const box of boxes) box.classList.remove('stacked');
    const wide = boxes.filter((box) => box.clientWidth && box.scrollWidth > box.clientWidth + 1);
    for (const box of wide) {
      labelRows(box.querySelector('table'));
      box.classList.add('stacked');
    }
  }

  /* A figure wider than its box scrolls inside it: say so, and let the keyboard reach it. */
  function fitWide() {
    fitTables();
    for (const box of document.querySelectorAll('figure.lf .lf-scroll')) {
      const wide = box.scrollWidth > box.clientWidth + 1;
      if (wide && !box.nextElementSibling?.classList.contains('lf-hint')) {
        const hint = document.createElement('p');
        hint.className = 'lf-hint'; hint.textContent = '그림을 옆으로 밀면 나머지가 보입니다.';
        box.after(hint);
      }
      box.closest('figure').classList.toggle('wide', wide);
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
    document.fonts.ready.then(() => fitTables(true));
    const look = () => {
      if (window.MathJax && MathJax.startup && MathJax.startup.promise) MathJax.startup.promise.then(() => {
        document.querySelectorAll('.rm .tbl-label').forEach(copyHeading);
        fitTables(true);
        then();
      });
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
