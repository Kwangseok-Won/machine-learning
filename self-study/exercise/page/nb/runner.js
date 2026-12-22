// The notebook pages' runner. Nothing loads until the reader presses 「실행 준비」 or 「처음부터 모두 실행」 on a
// notebook: then a module Web Worker made from the text of #nb-worker loads Pyodide from jsDelivr (version pinned in
// #nb-config) and runs the kernel of #nb-kernel. One notebook holds the Python state at a time; preparing another
// notebook starts it afresh. The cell tools (실행, 고치기, 원래대로, the answers for input()) and the live output area
// are made here when a notebook is prepared, so the page itself carries none of them. 「고치기」 turns a cell into a
// text box; the site's code editor (../editor.js) is loaded on the first 「고치기」 and attaches to that box, and
// without it the plain box stays. Uses NBPure (nb/pure.js).
(function () {
  'use strict';
  var P = window.NBPure;
  var cfgEl = document.getElementById('nb-config');
  if (!P || !cfgEl || !window.Worker || !window.Blob || !window.URL || !window.Promise) return;
  var cfg = JSON.parse(cfgEl.textContent);
  var workerText = document.getElementById('nb-worker').textContent;
  var kernelText = document.getElementById('nb-kernel').textContent;
  var MSG = {
    pyodide: 'Pyodide를 불러옵니다. 처음에는 수십 MB를 받아서 시간이 걸립니다.',
    packages: '패키지를 불러옵니다: ',
    started: '이 노트북을 새 상태로 준비했습니다. ',
    stopped: '멈췄습니다. Python 상태는 지웠습니다. 다시 돌리려면 「실행 준비」를 누릅니다.',
    other: '다른 노트북을 준비해서 이 노트북의 Python 상태는 지웠습니다.',
    fail: '브라우저 실행을 준비하지 못했습니다: ',
    failHint: '이 브라우저나 보기 창이 Pyodide를 받지 못하게 막았을 수 있습니다. 노트북 안내 페이지의 「내 컴퓨터에서 돌리기」대로 '
      + '돌릴 수도 있습니다.',
    broke: '브라우저의 Python이 멈췄습니다: ',
    running: '실행 중입니다. ',
    network: '네트워크를 쓰는 셀이라 브라우저에서는 돌리지 않습니다. 저장된 출력은 학습자가 돌린 결과입니다.'
  };

  var worker = null;
  var version = '';
  var phase = 'off'; // off, loading, ready, failed
  var active = null; // the notebook section whose state the kernel holds
  var busy = null; // the section that is preparing or running
  var serial = 0;
  var nextId = 1;
  var waiting = null; // {id, cell, resolve} of the running cell
  var readyWaiters = [];
  var startWaiter = null;
  var stopFlag = false;
  var editorState = 'none';

  function sections() { return [].slice.call(document.querySelectorAll('section.nb')); }
  function status(section, text) {
    var s = section && section.querySelector('.nbrun .st');
    if (s) s.textContent = text;
  }
  function setButtons() {
    sections().forEach(function (sec) {
      var bar = sec.querySelector('.nbrun');
      if (!bar) return;
      bar.querySelector('[data-act="prepare"]').disabled = !!busy;
      bar.querySelector('[data-act="all"]').disabled = !!busy;
      bar.querySelector('[data-act="stop"]').disabled = busy !== sec && active !== sec;
      var on = active === sec;
      sec.querySelectorAll('.ctools').forEach(function (t) {
        t.hidden = !on;
        var run = t.querySelector('[data-act="run"]');
        if (run) run.disabled = !!busy || t.closest('.cell').hasAttribute('data-skip');
      });
    });
  }

  sections().forEach(function (sec) {
    var bar = sec.querySelector('.nbrun');
    if (bar) bar.hidden = false;
  });

  function onMessage(e) {
    var m = e.data;
    if (m.type === 'status') {
      status(busy, m.text === 'packages' ? MSG.packages + (m.names || '') : MSG.pyodide);
      return;
    }
    if (m.type === 'ready') {
      phase = 'ready';
      version = 'Python ' + m.python + ' (Pyodide ' + m.version + ')';
      readyWaiters.splice(0).forEach(function (w) { w.resolve(); });
      return;
    }
    if (m.type === 'started') {
      if (startWaiter) { var s = startWaiter; startWaiter = null; s.resolve(); }
      return;
    }
    if (m.type === 'fail' && (m.id === null || !waiting)) {
      fail(m.text);
      return;
    }
    if (!waiting || m.id !== waiting.id) return;
    var cell = waiting.cell;
    if (m.type === 'done' || m.type === 'fail') {
      var w = waiting;
      waiting = null;
      var res = m.type === 'done' ? JSON.parse(m.payload) : { ok: false, failed: m.text };
      if (m.type === 'fail') appendHtml(cell, '<pre class="o err">' + P.esc(m.text) + '</pre>');
      w.resolve(res);
      return;
    }
    if (m.type === 'stream') { appendStream(cell, m.name, m.text); return; }
    var payload = JSON.parse(m.payload);
    if (m.type === 'clear') { liveBody(cell).innerHTML = ''; cell._stream = null; return; }
    appendHtml(cell, P.renderOutput(m.type, payload));
  }

  // The worker could not load or died: every waiter learns why, and the notebook that held the state shows it.
  function fail(text) {
    phase = 'failed';
    if (worker) worker.terminate();
    worker = null;
    readyWaiters.splice(0).forEach(function (w) { w.reject(new Error(text)); });
    if (startWaiter) { var s = startWaiter; startWaiter = null; s.reject(new Error(text)); }
    if (waiting) {
      var w = waiting;
      waiting = null;
      appendHtml(w.cell, '<pre class="o err">' + P.esc(text) + '</pre>');
      w.resolve({ ok: false, failed: text });
    }
    if (active) {
      active.setAttribute('data-state', 'failed');
      status(active, MSG.broke + text);
      active = null;
    }
    stopFlag = true;
    busy = null;
    setButtons();
  }

  function ensureWorker() {
    if (phase === 'ready' && worker) return Promise.resolve();
    return new Promise(function (resolve, reject) {
      readyWaiters.push({ resolve: resolve, reject: reject });
      if (phase === 'loading') return;
      phase = 'loading';
      var url = URL.createObjectURL(new Blob([workerText], { type: 'text/javascript' }));
      try {
        worker = new Worker(url, { type: 'module' });
      } catch (err) {
        fail(String(err && err.message || err));
        return;
      }
      worker.onmessage = onMessage;
      worker.onerror = function (ev) { ev.preventDefault(); fail(ev.message || 'worker error'); };
      worker.postMessage({ type: 'init', url: cfg.pyodide, kernel: kernelText });
    });
  }

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text) e.textContent = text;
    return e;
  }

  // The tools and the live area of one code cell, made once. The reset button gets its own listener here, before
  // the editor can attach to the cell (the editor reads the box after a click on .reset-btn, in a microtask).
  function equip(cell) {
    if (cell.querySelector('.ctools')) return;
    var tools = el('div', 'ctools');
    tools.hidden = true;
    var run = el('button', '', '실행');
    run.type = 'button';
    run.setAttribute('data-act', 'run');
    var editB = el('button', '', '고치기');
    editB.type = 'button';
    editB.setAttribute('data-act', 'edit');
    var resetB = el('button', 'reset-btn', '원래대로');
    resetB.type = 'button';
    resetB.addEventListener('click', function () { reset(cell); });
    tools.appendChild(run);
    tools.appendChild(editB);
    tools.appendChild(resetB);
    if (cell.hasAttribute('data-skip')) tools.appendChild(el('span', 'note', MSG.network));
    if (cell.hasAttribute('data-answers')) {
      var answers = [];
      try { answers = JSON.parse(cell.getAttribute('data-answers')); } catch (err) { answers = []; }
      var label = el('label', '', 'input()에 줄 답 (한 줄에 하나, 위에서부터 차례로 씁니다)');
      var box = el('textarea', 'answers');
      box.rows = Math.max(2, Math.min(8, answers.length + 1));
      box.setAttribute('spellcheck', 'false');
      box.value = answers.join('\n');
      box.defaultValue = box.value;
      label.appendChild(box);
      tools.appendChild(label);
    }
    var live = el('div', 'live');
    live.hidden = true;
    var head = el('p', 'live-h', '브라우저에서 돌린 결과 ');
    head.appendChild(el('span', 'lc'));
    live.appendChild(head);
    live.appendChild(el('div', 'live-body'));
    var cin = cell.querySelector('.cin');
    cin.after(tools, live);
  }

  function prepare(sec) {
    busy = sec;
    stopFlag = false;
    sec.setAttribute('data-state', 'loading');
    setButtons();
    status(sec, phase === 'ready' ? MSG.running : MSG.pyodide);
    return ensureWorker().then(function () {
      return new Promise(function (resolve, reject) {
        startWaiter = { resolve: resolve, reject: reject };
        serial += 1;
        worker.postMessage({ type: 'start', serial: serial, files: cfg.files });
      });
    }).then(function () {
      if (active && active !== sec) {
        status(active, MSG.other);
        active.removeAttribute('data-state');
      }
      active = sec;
      sec.querySelectorAll('.cell.code').forEach(function (cell) {
        equip(cell);
        var live = cell.querySelector('.live');
        live.hidden = true;
        liveBody(cell).innerHTML = '';
        cell.removeAttribute('data-run');
      });
      busy = null;
      sec.setAttribute('data-state', 'ready');
      status(sec, MSG.started + version);
      setButtons();
    }, function (err) {
      busy = null;
      if (err.message === 'stopped') {
        sec.setAttribute('data-state', 'stopped');
        status(sec, MSG.stopped);
      } else {
        sec.setAttribute('data-state', 'failed');
        status(sec, MSG.fail + err.message + ' ' + MSG.failHint);
      }
      setButtons();
      throw err;
    });
  }

  function liveBody(cell) { return cell.querySelector('.live .live-body'); }
  function appendHtml(cell, html) {
    var body = liveBody(cell);
    if (!html || !body) return;
    if ((cell._used || 0) > P.MAX_LIVE) return;
    cell._stream = null;
    body.insertAdjacentHTML('beforeend', html);
    cell._used = (cell._used || 0) + html.length;
  }
  function appendStream(cell, name, text) {
    var cap = P.capText(cell._used || 0, text);
    cell._used = (cell._used || 0) + cap.text.length;
    if (cap.text) {
      var s = cell._stream;
      if (!s || s.name !== name) {
        var pre = document.createElement('pre');
        pre.className = name === 'stderr' ? 'o stderr' : 'o';
        liveBody(cell).appendChild(pre);
        s = cell._stream = { name: name, text: '', pre: pre };
      }
      s.text += cap.text;
      s.pre.innerHTML = P.ansiToHtml(P.applyCR(s.text));
    }
    if (cap.cut && !cell._cutShown) {
      cell._cutShown = true;
      liveBody(cell).insertAdjacentHTML('beforeend', '<p class="note">출력이 길어서 앞의 ' + P.MAX_LIVE
        + '자만 보입니다.</p>');
    }
  }

  function codeOf(cell) {
    var box = cell.querySelector('textarea.src-edit');
    return box ? box.value : cell.querySelector('pre.nbcode').textContent;
  }

  function runCell(cell) {
    var live = cell.querySelector('.live');
    live.hidden = false;
    liveBody(cell).innerHTML = '';
    cell._stream = null;
    cell._used = 0;
    cell._cutShown = false;
    var count = live.querySelector('.lc');
    if (cell.hasAttribute('data-skip')) {
      count.textContent = '';
      liveBody(cell).innerHTML = '<p class="note">' + MSG.network + '</p>';
      cell.setAttribute('data-run', 'skipped');
      return Promise.resolve({ ok: true, skipped: true });
    }
    if (!worker || phase !== 'ready') {
      cell.setAttribute('data-run', 'stopped');
      return Promise.resolve({ ok: false, stopped: true });
    }
    count.textContent = '[*]';
    cell.setAttribute('data-run', 'running');
    var answers = cell.querySelector('textarea.answers');
    var id = nextId++;
    return new Promise(function (resolve) {
      waiting = { id: id, cell: cell, resolve: resolve };
      worker.postMessage({ type: 'run', id: id, code: codeOf(cell), lines: P.inputLines(answers ? answers.value : '') });
    }).then(function (res) {
      count.textContent = res.count ? '[' + res.count + ']' : '';
      cell.setAttribute('data-run', res.stopped ? 'stopped' : res.ok ? 'ok' : 'error');
      return res;
    });
  }

  function runOne(cell) {
    var sec = cell.closest('section.nb');
    busy = sec;
    setButtons();
    status(sec, MSG.running);
    return runCell(cell).then(function () {
      if (busy === sec) busy = null;
      if (active === sec) status(sec, MSG.started + version);
      setButtons();
    });
  }

  // From the start: always a fresh state, then every code cell in order, going on after a cell's error.
  function runAll(sec) {
    return prepare(sec).then(function () {
      busy = sec;
      sec.setAttribute('data-state', 'running');
      setButtons();
      var cells = [].slice.call(sec.querySelectorAll('.cell.code'));
      var errors = 0;
      var done = 0;
      var step = function (i) {
        if (stopFlag || i >= cells.length || active !== sec) return Promise.resolve();
        status(sec, MSG.running + (i + 1) + ' / ' + cells.length);
        return runCell(cells[i]).then(function (res) {
          if (res.stopped) return;
          done += 1;
          if (!res.ok) errors += 1;
          return step(i + 1);
        });
      };
      return step(0).then(function () {
        if (stopFlag || active !== sec) return;
        busy = null;
        sec.setAttribute('data-state', 'done');
        status(sec, '모두 실행했습니다. 코드 셀 ' + done + '개, 오류가 난 셀 ' + errors + '개입니다.');
        setButtons();
      });
    }).catch(function () { /* the status line already says why */ });
  }

  function stop(sec) {
    stopFlag = true;
    if (worker) worker.terminate();
    worker = null;
    phase = 'off';
    readyWaiters.splice(0).forEach(function (w) { w.reject(new Error('stopped')); });
    if (startWaiter) { var s = startWaiter; startWaiter = null; s.reject(new Error('stopped')); }
    if (waiting) {
      var w = waiting;
      waiting = null;
      appendHtml(w.cell, '<p class="note">이 셀을 돌리다 멈췄습니다.</p>');
      w.resolve({ ok: false, stopped: true });
    }
    sections().forEach(function (other) {
      if (other.hasAttribute('data-state')) {
        other.setAttribute('data-state', 'stopped');
        status(other, MSG.stopped);
      }
    });
    status(sec, MSG.stopped);
    active = null;
    busy = null;
    setButtons();
  }

  function loadEditor() {
    if (editorState !== 'none' || !cfg.editor) return;
    editorState = 'loading';
    var s = document.createElement('script');
    s.src = cfg.editor;
    s.onload = function () { editorState = 'done'; };
    s.onerror = function () { editorState = 'failed'; s.remove(); };
    document.head.appendChild(s);
  }

  function edit(cell) {
    var box = cell.querySelector('textarea.src-edit');
    if (!box) {
      var pre = cell.querySelector('pre.nbcode');
      box = document.createElement('textarea');
      box.className = 'src-edit';
      box.setAttribute('data-lang', 'python');
      box.setAttribute('spellcheck', 'false');
      box.setAttribute('aria-label', '셀 코드 고치기');
      box.defaultValue = pre.textContent;
      box.value = pre.textContent;
      box.rows = Math.min(30, pre.textContent.split('\n').length + 1);
      pre.after(box);
      pre.hidden = true;
    }
    box.focus();
    loadEditor();
  }

  function reset(cell) {
    var box = cell.querySelector('textarea.src-edit');
    if (box) box.value = box.defaultValue;
    var answers = cell.querySelector('textarea.answers');
    if (answers) answers.value = answers.defaultValue;
    var live = cell.querySelector('.live');
    if (live) { live.hidden = true; liveBody(cell).innerHTML = ''; }
    cell.removeAttribute('data-run');
  }

  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('button[data-act]');
    if (!b || b.disabled) return;
    var act = b.getAttribute('data-act');
    var sec = b.closest('section.nb');
    var cell = b.closest('.cell');
    if (act === 'prepare') prepare(sec).catch(function () {});
    else if (act === 'all') runAll(sec);
    else if (act === 'stop') stop(sec);
    else if (act === 'run' && cell && active === sec && !busy) runOne(cell);
    else if (act === 'edit' && cell) edit(cell);
  });
  setButtons();
})();
