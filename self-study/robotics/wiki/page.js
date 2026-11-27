/* Contents rail: highlight the article in view, show its name in the phone bar, close the phone menu on pick. */
(function () {
  'use strict';
  const links = Array.from(document.querySelectorAll('#toc-list a'));
  const now = document.getElementById('toc-now');
  const det = document.getElementById('toc-details');
  const targets = links.map((a) => document.getElementById(a.getAttribute('href').slice(1))).filter(Boolean);
  function mark() {
    const y = window.scrollY + 120;
    let cur = targets[0];
    for (const t of targets) if (t.offsetTop <= y) cur = t;
    links.forEach((a) => a.classList.toggle('on', cur && a.getAttribute('href') === '#' + cur.id));
    const on = links.find((a) => a.classList.contains('on'));
    if (now && on) now.textContent = on.firstChild.textContent;
  }
  window.addEventListener('scroll', mark, { passive: true });
  mark();
  const narrow = window.matchMedia('(max-width: 980px)');
  function fitMenu() { if (det) det.open = !narrow.matches; }
  fitMenu();
  narrow.addEventListener('change', fitMenu);
  links.forEach((a) => a.addEventListener('click', () => { if (narrow.matches && det) det.open = false; }));
})();
