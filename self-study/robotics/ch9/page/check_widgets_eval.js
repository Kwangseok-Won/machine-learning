        // Evaluated inside the page by check_page.js (5th argument): move the first slider of each chapter-9 widget once
        // and see that its readout changes; report the canvas sizes and whether a widget is wider than its box.
        r.widgetCheck = [...document.querySelectorAll('.widget')].filter((w) => w.children.length).map((w) => {
          const ro = w.querySelector('.readout'), cv = w.querySelectorAll('canvas'), input = w.querySelector('input[type=range]');
          const before = ro ? ro.textContent : '';
          let err = '';
          try {
            input.value = Number(input.value) === Number(input.max) ? input.min : input.max;
            input.dispatchEvent(new Event('input'));
          } catch (e) { err = ' ERROR ' + e.message; }
          const after = ro ? ro.textContent : '';
          return w.dataset.widget + (w.dataset.mode ? ':' + w.dataset.mode : '') + ': ' + (before !== after ? 'changes' : 'NO CHANGE') + err +
            ', canvas ' + [...cv].map((c) => c.width + 'x' + c.height).join('/') + ', wider than its box ' + (w.scrollWidth > w.clientWidth + 1);
        });
        r.widgetNote = (document.getElementById('widget-note') || {}).textContent || '';
        r.slideRefs = document.querySelectorAll('span.lab-deck-ref').length;
        r.outsOpen = document.querySelectorAll('.code > .out-box pre.out').length;
