        // Evaluated inside the page by R/ch4/page/check_page.js (5th argument): operate each chapter-10 widget once and see that its readout changes.
        const slide = (w, id, v) => { const i = w.querySelector('#' + id); i.value = v; i.dispatchEvent(new Event('input')); };
        const act = {
          arm: (w) => slide(w, 'ch10-arm-cam', -45),
          heatmap: (w) => slide(w, 'ch10-hm-h2', 8),
          baseline: (w) => slide(w, 'ch10-bl-g', 90),
          smoothing: (w) => slide(w, 'ch10-sm-a', 0.15),
          retarget: (w) => slide(w, 'ch10-rt-e', 95),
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
        r.widgetNote = (document.getElementById('widget-note') || {}).textContent || '';
        r.slideRefs = document.querySelectorAll('span.lab-deck-ref').length;
