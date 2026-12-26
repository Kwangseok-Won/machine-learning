// The notebook pages' runner. Nothing loads until the reader presses 「실행 준비」 or 「처음부터 모두 실행」 on a
// notebook: then a module Web Worker made from the text of #nb-worker loads Pyodide from jsDelivr (version pinned in
// #nb-config) and runs the kernel of #nb-kernel. One notebook holds the Python state at a time, and every new state is
// a new interpreter (a new worker), as in Jupyter: modules, plot styles and settings of the last run are gone. The cell
// tools (실행, 고치기, 원래대로, the answers for input()) and the live output area are made here when a notebook is
// prepared, so the page itself carries none of them. 「고치기」 turns a cell into a text box; the site's code editor
// (../editor.js) shows code on load and attaches to the box. The native controls also work without the editor.
// Uses NBPure (nb/pure.js).
(function () {
  'use strict';
  var P = window.NBPure;
  var cfgEl = document.getElementById('nb-config');
  if (!P || !cfgEl || !window.Worker || !window.Blob || !window.URL || !window.Promise) return;
  var cfg = JSON.parse(cfgEl.textContent);
  var workerText = document.getElementById('nb-worker').textContent;
  var kernelText = document.getElementById('nb-kernel').textContent;
  var DRAW = 40; // ms between two drawings of a cell's printed text
  var DRAW_LONG = 250; // the same for a text of more than MUCH characters, whose layout takes 0.1 s and more each time
  var MUCH = 20000;
  var LONG = 700; // ms after which a running cell's button becomes 멈추기 (a double click on 실행 must not stop it)
  var SLOW = 15000; // ms of loading Pyodide after which the status line says that it goes on
  var MSG = {
    pyodide: 'Pyodide를 불러옵니다. 처음에는 약 9MB를 받습니다.',
    slow: '아직 준비하고 있습니다. 연결이나 기기가 느리면 몇 분 걸립니다. 그만두려면 「멈추기」를 누릅니다.',
    restart: 'Python을 새로 시작합니다. 몇 초 걸립니다.',
    packages: '패키지를 불러옵니다: ',
    started: '이 노트북을 새 상태로 준비했습니다. ',
    ran: '셀을 실행했습니다. ',
    ranError: '셀을 실행했고 오류가 났습니다. ',
    stopped: '멈췄습니다. Python 상태는 지웠습니다. 다시 돌리려면 「실행 준비」를 누릅니다.',
    other: '다른 노트북을 준비해서 이 노트북의 Python 상태는 지웠습니다.',
    fail: '브라우저 실행을 준비하지 못했습니다. 인터넷이 끊겼거나, 이 브라우저나 보기 창이 Pyodide를 막았을 수 있습니다. 노트북 안내 '
      + '페이지의 「내 컴퓨터에서 돌리기」대로 돌릴 수도 있습니다. 까닭: ',
    broke: '브라우저의 Python이 끝나서 이 노트북의 상태를 잃었습니다. 다시 돌리려면 「실행 준비」를 누릅니다. 까닭: ',
    running: '실행 중입니다. ',
    cut: '출력이 길어서 여기까지만 보입니다.',
    missing: '이 셀이 쓰는 패키지를 받지 못했습니다. 인터넷 연결을 확인하고 이 셀을 다시 돌립니다.',
    lost: '이 자리의 출력을 읽지 못했습니다. 파이썬이 쓰는 메모리가 2GB를 넘으면 이런 일이 생깁니다. 큰 변수를 del로 지우거나 '
      + '「실행 준비」로 새로 시작한 뒤 다시 돌립니다.',
    stoppedCell: '이 셀을 돌리다 멈췄습니다.',
    asks: '셀이 input()의 답을 기다립니다. 셀 아래 칸에 적습니다.',
    answers: 'input()에 줄 답 (한 줄에 하나, 위에서부터 차례로 씁니다',
    answersAsk: '. 모자라면 셀이 돌다가 묻습니다',
    network: '네트워크를 쓰는 셀이라 브라우저에서는 돌리지 않습니다. 저장된 출력은 학습자가 돌린 결과입니다.',
    why: '저장된 출력과 다른 까닭: '
  };

  // The same test as in nb/worker.js: a running cell can wait for the reader.
  var canWait = typeof WebAssembly === 'object' && ('Suspending' in WebAssembly || 'Suspender' in WebAssembly);
  var worker = null;
  var workerUrl = '';
  var version = '';
  var phase = 'off'; // off, loading, ready, failed
  var used = false; // the interpreter has held a notebook: the next state needs a new one
  var active = null; // the notebook section whose state the interpreter holds
  var busy = null; // the section that is preparing or running
  var working = ''; // the status line of the run that goes on, for after a package has been loaded
  var nextId = 1;
  var waiting = null; // {id, cell, resolve, long, timer} of the running cell
  var readyWaiters = [];
  var startWaiter = null;
  var stopFlag = false;

  function sections() { return [].slice.call(document.querySelectorAll('section.nb')); }
  function cellsOf(sec) { return [].slice.call(sec.querySelectorAll('.cell.code')); }
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text) e.textContent = text;
    return e;
  }

  // ---- buttons and status
  function status(section, text) {
    var s = section && section.querySelector('.nbrun .st');
    if (s) s.textContent = text;
  }

  // A cell's button: 실행, or 멈추기 once the cell has run for a while.
  function skipCell(cell) {
    return cell.hasAttribute('data-skip') && !cell.hasAttribute('data-example');
  }
  function setRun(cell) {
    var b = cell.querySelector('.ctools .run');
    if (!b) return;
    var running = !!waiting && waiting.cell === cell;
    var stoppable = running && waiting.long;
    b.setAttribute('data-act', stoppable ? 'stop' : 'run');
    b.textContent = stoppable ? '멈추기' : '실행';
    b.disabled = stoppable ? false : !!busy || !active || !active.contains(cell) || skipCell(cell);
  }
  // The tools are shown on the notebook that holds the state, and on a changed cell anywhere: 「원래대로」 must stay in reach.
  function setButtons() {
    sections().forEach(function (sec) {
      var bar = sec.querySelector('.nbrun');
      if (!bar) return;
      bar.querySelector('[data-act="prepare"]').disabled = !!busy;
      bar.querySelector('[data-act="all"]').disabled = !!busy;
      var examples = bar.querySelector('[data-act="examples"]');
      if (examples) examples.disabled = !!busy;
      bar.querySelector('[data-act="stop"]').disabled = busy !== sec && active !== sec;
      cellsOf(sec).forEach(function (cell) {
        var tools = cell.querySelector('.ctools');
        if (!tools) return;
        tools.hidden = active !== sec && busy !== sec && !editBox(cell);
        setRun(cell);
      });
    });
  }

  // ---- the worker
  // The payloads are JSON written by the kernel. Pyodide garbles a text that lies above 2 GB of its memory (seen on
  // 2026-12-22 in a cell that kept 2.3 GB): then it does not parse, and the reader learns that something is missing.
  function parse(text) {
    try { return JSON.parse(text); } catch (err) { return null; }
  }

  function onMessage(e) {
    var m = e.data;
    if (m.type === 'status') {
      status(busy, m.names ? MSG.packages + m.names : working);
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
    if (m.type === 'fail' && (m.id === null || m.dead || !waiting)) {
      fail(m.text);
      return;
    }
    if (!waiting || m.id !== waiting.id) return;
    var cell = waiting.cell;
    if (m.type === 'fail') {
      appendHtml(cell, '<pre class="o err">' + P.esc(m.text) + '</pre>');
      finish({ ok: false });
    } else if (m.type === 'ask') askReader(cell);
    else if (m.type === 'stream') appendStream(cell, m.name, m.text);
    else if (m.type === 'cut') appendNote(cell, MSG.cut);
    else if (m.type === 'missing') appendNote(cell, MSG.missing);
    else {
      var data = parse(m.payload);
      if (!data) appendNote(cell, MSG.lost);
      if (m.type === 'done') finish(data || { ok: false });
      else if (data && m.type === 'clear') clearLater(cell, data.wait);
      else if (data) appendHtml(cell, P.renderOutput(m.type, data));
    }
  }

  // All cells in the active section share one IPython namespace.
  function publishNames(names) {
    if (active) active.dispatchEvent(new CustomEvent('study-python-names', { bubbles: true, detail: names }));
  }

  function finish(result) {
    var w = waiting;
    waiting = null;
    clearTimeout(w.timer);
    draw(w.cell);
    var form = w.cell.querySelector('.ask');
    if (form) form.remove();
    publishNames(result.names || null);
    w.resolve(result);
  }

  function dropWorker() {
    publishNames(null);
    if (worker) worker.terminate();
    worker = null;
    phase = 'off';
    used = false;
  }

  function rejectWaiters(text) {
    readyWaiters.splice(0).forEach(function (w) { w.reject(new Error(text)); });
    if (startWaiter) { var s = startWaiter; startWaiter = null; s.reject(new Error(text)); }
  }

  // The worker could not load or died: every waiter learns why, and the notebook that held the state shows it.
  function fail(text) {
    dropWorker();
    phase = 'failed';
    stopFlag = true;
    var sec = active;
    active = null;
    busy = null;
    rejectWaiters(text);
    if (waiting) {
      appendHtml(waiting.cell, '<pre class="o err">' + P.esc(text) + '</pre>');
      finish({ ok: false });
    }
    if (sec) {
      sec.setAttribute('data-state', 'failed');
      status(sec, MSG.broke + text);
    }
    setButtons();
  }

  function ensureWorker() {
    if (phase === 'ready' && worker) return Promise.resolve();
    return new Promise(function (resolve, reject) {
      readyWaiters.push({ resolve: resolve, reject: reject });
      if (phase === 'loading') return;
      phase = 'loading';
      try {
        if (!workerUrl) workerUrl = URL.createObjectURL(new Blob([workerText], { type: 'text/javascript' }));
        worker = new Worker(workerUrl, { type: 'module' });
      } catch (err) {
        fail(String(err && err.message || err));
        return;
      }
      var mine = worker;
      worker.onmessage = function (e) { if (worker === mine) onMessage(e); };
      worker.onerror = function (ev) {
        ev.preventDefault();
        if (worker === mine) fail(ev.message || 'worker error');
      };
      worker.postMessage({ type: 'init', url: cfg.pyodide, kernel: kernelText });
    });
  }

  // ---- a cell's tools and its live output
  function answersBox(cell, answers) {
    if (cell.querySelector('textarea.answers')) return;
    var label = el('label', '', MSG.answers + (canWait ? MSG.answersAsk : '') + ')');
    var box = el('textarea', 'answers');
    box.rows = Math.max(2, Math.min(8, answers.length + 1));
    box.setAttribute('spellcheck', 'false');
    box.value = answers.join('\n');
    box.defaultValue = box.value;
    label.appendChild(box);
    cell.querySelector('.ctools').appendChild(label);
  }

  // Made once. The reset button gets its own listener here, before the editor can attach to the cell (the editor
  // reads the box after a click on .reset-btn, in a microtask).
  function equip(cell) {
    if (cell.querySelector('.ctools')) return;
    var tools = el('div', 'ctools');
    tools.hidden = true;
    var run = el('button', 'run', '실행');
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
    var live = el('div', 'live');
    live.hidden = true;
    var head = el('p', 'live-h', '브라우저에서 돌린 결과 ');
    head.appendChild(el('span', 'lc'));
    live.appendChild(head);
    live.appendChild(el('div', 'live-body'));
    cell.querySelector('.cin').after(tools, live);
    if (cell.hasAttribute('data-answers')) {
      var answers = [];
      try { answers = JSON.parse(cell.getAttribute('data-answers')); } catch (err) { answers = []; }
      answersBox(cell, answers);
    }
  }

  function liveBody(cell) { return cell.querySelector('.live .live-body'); }
  function clearLive(cell) {
    if (cell._stream) clearTimeout(cell._stream.timer);
    cell._stream = null;
    cell._clear = false;
    liveBody(cell).innerHTML = '';
  }
  // clear_output(wait=True) keeps the old output until the next one arrives.
  function clearLater(cell, wait) {
    if (wait) cell._clear = true;
    else clearLive(cell);
  }
  // Printed text arrives in many small pieces: it is put on the page once in DRAW (or DRAW_LONG) ms, and before anything
  // else is.
  function draw(cell) {
    var s = cell._stream;
    if (!s || !s.timer) return;
    clearTimeout(s.timer);
    s.timer = 0;
    s.pre.innerHTML = P.ansiToHtml(P.applyCR(s.text));
  }
  function appendHtml(cell, html) {
    if (!html) return;
    if (cell._clear) clearLive(cell);
    draw(cell);
    cell._stream = null;
    liveBody(cell).insertAdjacentHTML('beforeend', html);
  }
  function appendNote(cell, text) { appendHtml(cell, '<p class="note">' + P.esc(text) + '</p>'); }
  function appendStream(cell, name, text) {
    if (cell._clear) clearLive(cell);
    var s = cell._stream;
    if (!s || s.name !== name) {
      draw(cell);
      s = cell._stream = { name: name, text: '', pre: el('pre', name === 'stderr' ? 'o stderr' : 'o'), timer: 0 };
      liveBody(cell).appendChild(s.pre);
    }
    s.text += text;
    if (!s.timer) s.timer = setTimeout(function () { if (cell._stream === s) draw(cell); }, s.text.length > MUCH ? DRAW_LONG : DRAW);
  }
  // What a cell printed, as text: the saved outputs or the live ones, a folded text joined to its head.
  function textOf(outputs) {
    return [].map.call(outputs.querySelectorAll('pre, .tbl'), function (e) { return e.textContent.replace(/\s+$/, ''); }).join('\n');
  }

  // input() without an answer left: a line to type in under the cell, while Python waits.
  function askReader(cell) {
    draw(cell);
    var sec = cell.closest('section.nb');
    var form = el('form', 'ask');
    var label = el('label', '', '답 ');
    var box = el('input');
    box.type = 'text';
    box.setAttribute('autocomplete', 'off');
    box.setAttribute('spellcheck', 'false');
    var send = el('button', '', '보내기');
    send.type = 'submit';
    label.appendChild(box);
    form.appendChild(label);
    form.appendChild(send);
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      form.remove();
      if (!waiting || waiting.cell !== cell || !worker) return;
      status(sec, working);
      worker.postMessage({ type: 'answer', text: box.value });
    });
    liveBody(cell).appendChild(form);
    status(sec, MSG.asks);
    if (waiting.alone) box.focus({ preventScroll: true });
  }

  // ---- preparing, running, stopping
  function prepare(sec) {
    var again = used;
    busy = sec;
    stopFlag = false;
    if (used) dropWorker();
    if (active && active !== sec) {
      status(active, MSG.other);
      active.removeAttribute('data-state');
    }
    active = null;
    sec.setAttribute('data-state', 'loading');
    setButtons();
    status(sec, again ? MSG.restart : MSG.pyodide);
    var slow = setTimeout(function () { if (busy === sec && phase === 'loading') status(sec, MSG.slow); }, SLOW);
    return ensureWorker().then(function () {
      clearTimeout(slow);
      return new Promise(function (resolve, reject) {
        startWaiter = { resolve: resolve, reject: reject };
        used = true;
        worker.postMessage({ type: 'start', files: cfg.files });
      });
    }).then(function () {
      active = sec;
      busy = null;
      cellsOf(sec).forEach(function (cell) {
        equip(cell);
        cell.querySelector('.live').hidden = true;
        clearLive(cell);
        cell.removeAttribute('data-run');
      });
      sec.setAttribute('data-state', 'ready');
      status(sec, MSG.started + version);
      setButtons();
    }, function (err) {
      clearTimeout(slow);
      busy = null;
      if (err.message === 'stopped') {
        sec.setAttribute('data-state', 'stopped');
        status(sec, MSG.stopped);
      } else {
        sec.setAttribute('data-state', 'failed');
        status(sec, MSG.fail + err.message);
      }
      setButtons();
      throw err;
    });
  }

  function editBox(cell) { return cell.querySelector('textarea.src-edit'); }
  function codeOf(cell) {
    var box = editBox(cell);
    return box ? box.value : cell.querySelector('pre.nbcode').textContent;
  }

  // alone: the reader ran this one cell, so its input() may take the focus.
  function runCell(cell, alone) {
    var live = cell.querySelector('.live');
    var count = live.querySelector('.lc');
    clearLive(cell);
    live.hidden = false;
    if (cell.hasAttribute('data-skip') && (skipCell(cell) || P.skipReason(codeOf(cell)))) {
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
    var code = codeOf(cell);
    var asWritten = code === cell.querySelector('pre.nbcode').textContent;
    var id = nextId++;
    return new Promise(function (resolve) {
      waiting = { id: id, cell: cell, resolve: resolve, alone: !!alone, long: false, timer: 0 };
      waiting.timer = setTimeout(function () {
        if (waiting && waiting.id === id) { waiting.long = true; setRun(cell); }
      }, LONG);
      setRun(cell);
      worker.postMessage({ type: 'run', id: id, code: code, lines: P.inputLines(answers ? answers.value : '') });
    }).then(function (res) {
      count.textContent = res.count ? '[' + res.count + ']' : '';
      cell.setAttribute('data-run', res.stopped ? 'stopped' : res.ok ? 'ok' : 'error');
      if (res.short) answersBox(cell, []);
      // The recorded reason explains other values. It says nothing where no output was saved, where this run gave the
      // saved one, or where only one of the two ended in an error (a cell run without the cells before it).
      var saved = cell.querySelector('.couts');
      var why = asWritten && !res.stopped && saved && cfg.why && cfg.why[cell.getAttribute('data-why')];
      if (why && !!saved.querySelector('pre.err') !== !!res.ok && textOf(saved) !== textOf(liveBody(cell))) {
        appendNote(cell, MSG.why + why);
      }
      setRun(cell);
      return res;
    });
  }

  function runOne(cell) {
    var sec = cell.closest('section.nb');
    var button = cell.querySelector('.ctools .run');
    var focused = document.activeElement === button;
    busy = sec;
    working = MSG.running;
    setButtons();
    status(sec, working);
    return runCell(cell, true).then(function (res) {
      if (busy === sec) busy = null;
      if (active === sec) status(sec, (res.ok ? MSG.ran : MSG.ranError) + version);
      setButtons();
      // A disabled button loses the focus: give it back to a reader who works with the keys.
      if (focused && (!document.activeElement || document.activeElement === document.body)) {
        button.focus({ preventScroll: true });
      }
    });
  }

  // From the start: always a fresh state, then every code cell in order, going on after a cell's error.
  function runAll(sec, withExamples) {
    return prepare(sec).then(function () {
      busy = sec;
      sec.setAttribute('data-state', 'running');
      setButtons();
      var cells = cellsOf(sec);
      if (withExamples) cells.forEach(function (cell) {
        var example = cfg.examples[cell.id];
        if (example && !editBox(cell)) edit(cell, example);
      });
      var errors = 0;
      var done = 0;
      var skipped = 0;
      var step = function (i) {
        if (stopFlag || i >= cells.length || active !== sec) return Promise.resolve();
        working = MSG.running + (i + 1) + ' / ' + cells.length;
        status(sec, working);
        return runCell(cells[i]).then(function (res) {
          if (res.stopped) return;
          if (res.skipped) skipped += 1;
          else done += 1;
          if (!res.ok) errors += 1;
          return step(i + 1);
        });
      };
      return step(0).then(function () {
        if (stopFlag || active !== sec) return;
        busy = null;
        sec.setAttribute('data-state', 'done');
        status(sec, '모두 실행했습니다. 코드 셀 ' + done + '개, 오류가 난 셀 ' + errors + '개'
          + (skipped ? ', 네트워크를 써서 건너뛴 셀 ' + skipped + '개' : '') + '입니다.');
        setButtons();
      });
    }).catch(function () { /* the status line already says why */ });
  }

  function stop(sec) {
    stopFlag = true;
    dropWorker();
    active = null;
    busy = null;
    rejectWaiters('stopped');
    if (waiting) {
      appendNote(waiting.cell, MSG.stoppedCell);
      finish({ ok: false, stopped: true });
    }
    sec.setAttribute('data-state', 'stopped');
    status(sec, MSG.stopped);
    setButtons();
  }

  // ---- changing a cell
  function edit(cell, example) {
    var box = editBox(cell);
    if (!box) {
      var pre = cell.querySelector('pre.nbcode');
      box = document.createElement('textarea');
      box.className = 'src-edit';
      box.setAttribute('data-lang', 'python');
      box.setAttribute('spellcheck', 'false');
      box.setAttribute('aria-label', '셀 코드 고치기');
      box.defaultValue = pre.textContent;
      box.value = example || pre.textContent;
      box.rows = Math.min(30, box.value.split('\n').length + 1);
      if (example) {
        cell.setAttribute('data-example', '');
        var label = cell.querySelector('.ctools .note');
        if (label) label.textContent = '저장된 시각으로 JSON을 읽는 오프라인 예제입니다.';
        else cell.querySelector('.ctools').appendChild(el('span', 'note', '수정 예제'));
      }
      pre.after(box);
      pre.hidden = true;
    }
    if (!example && !box.hidden) box.focus();
    var content = cell.querySelector('.cm-pane .cm-content[contenteditable="true"]');
    if (!example && content) content.focus();
  }

  // Back to the cell as the learner left it: the coloured code again, the first answers, no live output. The box goes
  // after the editor's own work on this click (see equip()).
  function reset(cell) {
    var box = editBox(cell);
    if (box) {
      if (cell.hasAttribute('data-example')) {
        cell.removeAttribute('data-example');
        var label = cell.querySelector('.ctools .note');
        if (cell.hasAttribute('data-skip')) label.textContent = MSG.network;
        else label.remove();
      }
      box.value = box.defaultValue;
      setTimeout(function () {
        cell.querySelectorAll('.cin .cm-tools, .cin .cm-pane').forEach(function (e) { e.remove(); });
        box.remove();
        cell.querySelector('pre.nbcode').hidden = false;
        setButtons();
      }, 0);
    }
    var answers = cell.querySelector('textarea.answers');
    if (answers) answers.value = answers.defaultValue;
    if (waiting && waiting.cell === cell) return; // its output goes on
    cell.querySelector('.live').hidden = true;
    clearLive(cell);
    cell.removeAttribute('data-run');
  }

  sections().forEach(function (sec) {
    var bar = sec.querySelector('.nbrun');
    if (!bar) return;
    if (cellsOf(sec).some(function (cell) { return cfg.examples[cell.id]; })) {
      var examples = el('button', '', '예제로 모두 실행');
      examples.type = 'button';
      examples.setAttribute('data-act', 'examples');
      bar.querySelector('[data-act="all"]').after(examples);
      var note = sec.getAttribute('data-nb') === '2026-09-22'
        ? '예제에서는 소수를 1,000까지 찾습니다. 원본은 100,000까지 찾아 여러 분이 걸립니다.'
        : sec.getAttribute('data-nb') === '2026-09-23'
          ? '예제에서는 실시간 조회 대신 저장된 시각을 JSON으로 읽습니다.' : '';
      if (note) bar.before(el('p', 'note', note));
    }
    bar.hidden = false;
  });

  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('button[data-act]');
    if (!b || b.disabled) return;
    var act = b.getAttribute('data-act');
    var sec = b.closest('section.nb');
    var cell = b.closest('.cell');
    if (!sec) return;
    if (act === 'prepare') prepare(sec).catch(function () {});
    else if (act === 'all' || act === 'examples') runAll(sec, act === 'examples');
    else if (act === 'stop') stop(sec);
    else if (act === 'run' && cell && active === sec && !busy) runOne(cell);
    else if (act === 'edit' && cell) edit(cell);
  });

  // Shift+Enter and Ctrl+Enter (Cmd+Enter on a Mac) in a cell's box, its editor or its answers run the cell, as in
  // Jupyter. In the capture phase, before the editor's own keys.
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Enter' || !(e.shiftKey || e.ctrlKey || e.metaKey) || e.isComposing) return;
    var cell = e.target.closest && e.target.closest('.cell.code');
    if (!cell || !e.target.closest('textarea, .cm-pane')) return;
    var sec = cell.closest('section.nb');
    if (active !== sec) return;
    e.preventDefault();
    e.stopPropagation();
    if (!busy && !skipCell(cell)) runOne(cell);
  }, true);

  setButtons();
})();
