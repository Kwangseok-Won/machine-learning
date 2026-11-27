        // Evaluated inside the page by check_page.js (5th argument): operate each widget once and see that its readout changes.
        const slide = (w, id, v) => { const i = w.querySelector('#' + id); i.value = v; i.dispatchEvent(new Event('input')); };
        const act = {
          tree: (w) => w.querySelector('button[data-k="so101"]').click(),
          chain: (w) => w.querySelector('#ch6-chain-noaxis').click(),
          rpy: (w) => slide(w, 'ch6-rpy-step', 1),
          collision: (w) => slide(w, 'ch6-col-th', 15),
          buffer: (w) => slide(w, 'ch6-buf-t', 2.5),
          servo: (w) => w.querySelector('button[data-k="elbow_flex"]').click(),
          dh: (w) => w.querySelector('button[data-k="modified"]').click(),
          circle: (w) => slide(w, 'ch6-cir-r', 0.18),
        };
        r.widgetCheck = [...document.querySelectorAll('.widget')].filter((w) => w.children.length).map((w) => {
          const ro = w.querySelector('.readout'), cv = w.querySelectorAll('canvas'), svg = w.querySelector('svg');
          const before = ro ? ro.textContent : '';
          let err = '';
          try { act[w.dataset.widget](w); } catch (e) { err = ' ERROR ' + e.message; }
          const after = ro ? ro.textContent : '';
          return w.dataset.widget + ': ' + (before !== after ? 'changes' : 'NO CHANGE') + err + ', canvas ' + [...cv].map((c) => c.width + 'x' + c.height).join('/') +
            (svg ? ', svg ' + svg.getAttribute('viewBox') : '') + ', wider than its box ' + (w.scrollWidth > w.clientWidth + 1);
        });
        r.widgetNote = (document.getElementById('widget-note') || {}).textContent || '';
