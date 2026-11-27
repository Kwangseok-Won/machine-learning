        r.widgetCheck = [...document.querySelectorAll('.widget')].map((w) => {
          const ro = w.querySelector('.readout'), inp = w.querySelector('input[type=range]');
          if (!ro || !inp) return w.dataset.widget + ': missing parts';
          const before = ro.textContent;
          const old = inp.value;
          inp.value = String(+inp.max);
          inp.dispatchEvent(new Event('input'));
          const after = ro.textContent;
          inp.value = old; inp.dispatchEvent(new Event('input'));
          const cv = w.querySelector('canvas');
          return w.dataset.widget + ': ' + (before !== after ? 'changes' : 'NO CHANGE') + ', canvas ' + (cv ? cv.width + 'x' + cv.height : 'none') +
            ', mjx in note ' + w.querySelectorAll('.w-note mjx-container').length + ', tex left ' + ((w.querySelector('.w-note') || { textContent: '' }).textContent.match(/\\\(|\\\[/g) || []).length;
        });
