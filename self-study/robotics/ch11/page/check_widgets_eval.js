        // Evaluated inside the page by R/ch4/page/check_page.js (5th argument).
        // This page has about 1,300 formulas: wait until MathJax has typeset all of them, then count again.
        await MathJax.startup.promise;
        await new Promise((res) => setTimeout(res, 300));
        r.mjx = document.querySelectorAll('mjx-container').length;
        r.mjxErr = document.querySelectorAll('mjx-merror, [data-mjx-error]').length;
        r.leftTex = (document.querySelector('main').innerText.match(/\\[(\[]/g) || []).length;
        // Operate each chapter-11 widget once and see that its readout changes; also count the code blocks with a
        // visible output, the slide references and the outside links of the reading lists. The widgets stay in the
        // operated state for the screenshots.
        const slide = (w, id, v) => { const i = w.querySelector('#' + id); i.value = v; i.dispatchEvent(new Event('input')); };
        const press = (w, label) => { const b = [...w.querySelectorAll('button')].find((x) => x.textContent === label); if (!b) throw new Error('no button ' + label); b.click(); };
        const act = {
          drift: (w) => slide(w, 'ch11-d-bias', 0.008),
          icp: (w) => { slide(w, 'ch11-i-wrong', 60); press(w, '짝 짓기'); press(w, '회전·이동 풀기'); press(w, '끝까지'); },
          cell: (w) => press(w, '지나간 사람'),
          comb: (w) => slide(w, 'ch11-r-u', 0.3),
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
        r.icpReadout = (document.querySelector('.widget[data-widget="icp"] .readout') || {}).textContent;
        r.widgetNote = (document.getElementById('widget-note') || {}).textContent.slice(0, 40);
        r.outputsShown = [...document.querySelectorAll('.code .run pre.out')].filter((p) => p.getBoundingClientRect().height > 0).length;
        r.slideRefs = document.querySelectorAll('span.lab-deck-ref').length;
        r.outsideLinks = document.querySelectorAll('main section a[href^="http"]').length;
        r.h3ids = document.querySelectorAll('main h3[id]').length;
        r.quiz = document.querySelectorAll('details.quiz').length;
        r.wideMath = document.querySelectorAll('mjx-container.mjx-wide').length;
