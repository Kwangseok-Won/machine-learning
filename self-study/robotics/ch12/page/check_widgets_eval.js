        // Evaluated inside the page by R/ch4/page/check_page.js (5th argument).
        // Wait until MathJax has typeset every formula, then count again.
        await MathJax.startup.promise;
        await new Promise((res) => setTimeout(res, 300));
        r.mjx = document.querySelectorAll('mjx-container').length;
        r.mjxErr = document.querySelectorAll('mjx-merror, [data-mjx-error]').length;
        r.leftTex = (document.querySelector('main').innerText.match(/\\[(\[]/g) || []).length;
        // Operate the chapter-12 widget and read what it says: every class preset, then the sliders. The widget
        // stays in the last state for the screenshots.
        const w = document.querySelector('.widget[data-widget="step"]');
        const ro = w && w.querySelector('.readout');
        const slide = (id, v) => { const i = w.querySelector('#' + id); i.value = v; i.dispatchEvent(new Event('input')); };
        const press = (label) => { const b = [...w.querySelectorAll('button')].find((x) => x.textContent === label); if (!b) throw new Error('no button ' + label); b.click(); };
        const line = () => (ro.textContent.match(/영문판 예제가 찍는 줄: (.*)/) || [])[1];
        r.step = {};
        try {
          r.step.start = line();
          for (const label of ['P만 (b04)', 'PD (b05)', 'PID (b06)', 'ki 100 (b06)', 'kd 3, 2초 (b02)', 'kd 4 (과제 1)', '주기 0.06초 (b07)']) { press(label); r.step[label] = line(); }
          press('PID (b06)'); press('이 곡선 남기기');
          const before = ro.textContent;
          slide('ch12-s-ki', 100); slide('ch12-s-kd', 3); slide('ch12-s-kp', 45);
          r.step.sliders = line();
          r.step.changes = before !== ro.textContent;
          r.step.ghost = w.querySelector('.ghost-label').textContent;
          r.step.readout = ro.textContent;
        } catch (e) { r.step.error = e.message; }
        const cv = w ? [...w.querySelectorAll('canvas')] : [];
        r.step.canvas = cv.map((c) => c.width + 'x' + c.height).join('/');
        r.step.widerThanBox = w ? w.scrollWidth > w.clientWidth + 1 : null;
        r.step.readoutScrolls = ro ? ro.scrollWidth > ro.clientWidth + 1 : null;
        r.widgetNote = (document.getElementById('widget-note') || {}).textContent.slice(0, 40);
        r.outputsShown = [...document.querySelectorAll('.code .run pre.out')].filter((p) => p.getBoundingClientRect().height > 0).length;
        r.nameTables = document.querySelectorAll('.code table.gloss').length;
        r.slideRefs = document.querySelectorAll('span.lab-deck-ref').length;
        r.dates = [...document.querySelectorAll('p.date')].map((p) => p.textContent.slice(0, 60));
        r.h3ids = document.querySelectorAll('main h3[id]').length;
        r.quiz = document.querySelectorAll('details.quiz').length;
        r.wideMath = document.querySelectorAll('mjx-container.mjx-wide').length;
        r.figSizes = [...document.querySelectorAll('figure.fig img')].map((i) => i.getAttribute('width') + 'x' + i.getAttribute('height')).join(' ');
        r.tops = Object.fromEntries(['before', 'before-2', 's14', 's14-intro', 's14-1d', 's14-2b', 's14-3', 's14-4', 's14-6', 's14-try', 's15', 's15-7b', 's15-8b', 's15-8c', 's15-11', 's15-12', 's15-try', 'terms', 'quiz', 'code-practical_pid.py', 'code-b19_practice.py']
          .map((id) => [id, document.getElementById(id) ? Math.round(document.getElementById(id).getBoundingClientRect().top + scrollY) : null]));
