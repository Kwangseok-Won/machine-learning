        // Evaluated inside the page by R/ch4/page/check_page.js (5th argument): operate each chapter-8 widget once and
        // see that its readout changes; also count the code blocks with a visible output and the slide references.
        const slide = (w, id, v) => { const i = w.querySelector('#' + id); i.value = v; i.dispatchEvent(new Event('input')); };
        const act = {
          gauss: (w) => slide(w, 'ch8-g-s2', 1),
          comp: (w) => slide(w, 'ch8-c-alpha', 0.995),
          kgain: (w) => slide(w, 'ch8-k-q', -6),
          cov: (w) => slide(w, 'ch8-v-dt', 1),
          banana: (w) => slide(w, 'ch8-b-sigma', 10),
          wrap: (w) => slide(w, 'ch8-w-ly', -0.03),
        };
        r.widgetCheck = [...document.querySelectorAll('.widget')].filter((w) => w.children.length).map((w) => {
          const ro = w.querySelector('.readout'), cv = w.querySelectorAll('canvas');
          const before = ro ? ro.textContent : '';
          let err = '';
          try { act[w.dataset.widget](w); } catch (e) { err = ' ERROR ' + e.message; }
          const after = ro ? ro.textContent : '';
          return w.dataset.widget + ': ' + (before !== after ? 'changes' : 'NO CHANGE') + err + ', canvas ' + [...cv].map((c) => c.width + 'x' + c.height).join('/') +
            ', wider than its box ' + (w.scrollWidth > w.clientWidth + 1);
        });
        r.widgetNote = (document.getElementById('widget-note') || {}).textContent.slice(0, 40);
        r.outputsShown = [...document.querySelectorAll('.code .run pre.out')].filter((p) => p.getBoundingClientRect().height > 0).length;
        r.slideRefs = document.querySelectorAll('span.lab-deck-ref').length;
        r.labBoxes = document.querySelectorAll('.labnote').length;
