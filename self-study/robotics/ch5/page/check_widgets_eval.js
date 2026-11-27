        // Evaluated inside the page by check_page.js (5th argument): operate each widget once and see that its readout changes.
        const act = {
          loop: (w) => { const i = w.querySelector('input[type=range]'); i.value = i.max; i.dispatchEvent(new Event('input')); },
          float32: (w) => w.querySelector('button[data-k="12.1"]').click(),
          qos: (w) => w.querySelector('button[data-k="b11"]').click(),
          channels: (w) => { const i = w.querySelector('input[type=range]'); i.value = 3; i.dispatchEvent(new Event('input')); },
          executor: (w) => w.querySelector('button[data-k="2,1"]').click(),
          simtime: (w) => { const i = w.querySelector('input[type=range]'); i.value = 34; i.dispatchEvent(new Event('input')); },
          action: (w) => w.querySelector('button[data-k="send"]').click(),
          lockstep: (w) => w.querySelector('button[data-k="next"]').click(),
          gain: (w) => { const i = w.querySelector('input[type=range]'); i.value = i.max; i.dispatchEvent(new Event('input')); },
          throttle: (w) => { const s = w.querySelector('select'); s.value = 'DEBUG'; s.dispatchEvent(new Event('change')); },
        };
        r.widgetCheck = [...document.querySelectorAll('.widget')].map((w) => {
          const ro = w.querySelector('.readout'), cv = w.querySelector('canvas');
          const before = ro ? ro.textContent : '';
          let err = '';
          try { act[w.dataset.widget](w); } catch (e) { err = ' ERROR ' + e.message; }
          const after = ro ? ro.textContent : '';
          return w.dataset.widget + ': ' + (before !== after ? 'changes' : 'NO CHANGE') + err + ', canvas ' + (cv ? cv.width + 'x' + cv.height : 'none') +
            ', mjx ' + w.querySelectorAll('mjx-container').length + ', tex left ' + (w.textContent.match(/\\\(|\\\[/g) || []).length;
        });
        r.upstreamLinks = document.querySelectorAll('.code a[href^="https://github.com/playideas"]').length;
