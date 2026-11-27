        // Evaluated inside the page by check_page.js (5th argument): operate each chapter-7 widget once and see that its readout changes.
        const slide = (w, id, v) => { const i = w.querySelector('#' + id); i.value = v; i.dispatchEvent(new Event('input')); };
        const act = {
          packet: (w) => slide(w, 'ch7-pk-ang', -90),
          power: (w) => slide(w, 'ch7-pw-load', 12),
          pwm: (w) => slide(w, 'ch7-pwm-ang', 90),
          dc: (w) => slide(w, 'ch7-dc-duty', 0.9),
          uart: (w) => w.querySelector('button[data-k="115200"]').click(),
          bytes: (w) => slide(w, 'ch7-by-v', -100),
          checksum: (w) => w.querySelector('.w7-bits button').click(),
          step: (w) => slide(w, 'ch7-st-tau', 0.1),
          calib: (w) => slide(w, 'ch7-ca-c', 900),
          loop: (w) => slide(w, 'ch7-lp-l', 10),
          retry: (w) => slide(w, 'ch7-rt-k', 3),
          imu: (w) => slide(w, 'ch7-im-r', -30),
          mycobot: (w) => slide(w, 'ch7-mc-b', 3),
          so101: (w) => w.querySelector('button[data-k="0"]').click(),
          watchdog: (w) => slide(w, 'ch7-wd-l', 0.3),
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
