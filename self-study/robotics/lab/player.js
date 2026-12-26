/**
 * player.js: replay of a recorded class run (rec/<folder>/<example>.json, written by gen_lab.py; the page gets all
 * recordings of a folder in one file, rec/<folder>.json, written by embed.py).
 * A page puts <div class="lab-replay" data-lab-rec="rec/..." data-lab-name="..."> where the replay goes;
 * LabKit.mountReplay turns it into an "open" button and, on click, loads the recording and three.js and shows the
 * scenes with play and pause, a time slider, speed, a camera reset and the time readout.
 */
(function (root) {
  'use strict';
  const LabKit = root.LabKit || (root.LabKit = {});
  const T = LabKit.T;
  // The camera of a replay frames the meshes at this many even steps of the replay (plus its start).
  const FIT_SAMPLES = 24;

  /** Recording -> tracks with decoded arrays. A track whose time never moves (mj_forward only) gets a step clock. */
  function decode(rec) {
    const { f32 } = LabKit.util;
    return rec.scenes.map((s, i) => {
      const model = rec.models[s.model];
      const still = s.frames > 1 && s.t[s.t.length - 1] - s.t[0] < 1e-9;
      return {
        index: i, model, frames: s.frames, funcs: s.funcs, still,
        t: still ? s.t.map((_, k) => k * 0.1) : s.t,
        xpos: f32(s.xpos), xmat: f32(s.xmat),
      };
    });
  }
  LabKit.decodeRecording = decode;

  /** The recording a block names ("rec/<folder>/<example>.json"), out of its folder's one file, fetched once per page. */
  const folders = {};
  LabKit.fetchRecording = async function (file) {
    const [, folder, name] = /^rec\/([^/]+)\/([^/]+)\.json$/.exec(file);
    const path = `rec/${folder}.json`;
    folders[path] = folders[path] || LabKit.fetchJson(path).catch((e) => { delete folders[path]; throw e; });
    const all = await folders[path];
    if (!all[name]) throw new Error(`${path} has no recording ${name}`);
    return all[name];
  };

  LabKit.mountReplay = function (el) {
    const { h, button, showError } = LabKit.ui;
    const file = el.dataset.labRec, name = el.dataset.labName || '';
    if (!el.dataset.labSummary) {
      const wait = el.querySelector('.lab-wait');
      el.dataset.labSummary = wait ? wait.textContent : T.classRun;
    }
    el.textContent = '';
    const head = h('div', 'lab-replay-head');
    const open = button(head, T.openReplay, () => start(), 'lab-btn lab-primary');
    head.appendChild(h('span', 'lab-note', el.dataset.labSummary));
    el.appendChild(head);

    async function start() {
      open.disabled = true;
      const wait = h('p', 'lab-wait', T.loading);
      el.appendChild(wait);
      try {
        const [rec, THREE] = await Promise.all([LabKit.fetchRecording(file), LabKit.loadThree()]);
        el.textContent = '';
        build(el, rec, THREE, name);
      } catch (e) {
        wait.remove();
        open.disabled = false;
        showError(el, e);
      }
    }
  };

  function build(el, rec, THREE, name) {
    const { h, showError } = LabKit.ui;
    const tracks = decode(rec);
    const body = h('div', 'lab-replay-body');
    el.appendChild(body);
    const tools = h('div', 'lab-tools');
    tools.appendChild(h('span', 'lab-badge-small', name ? `${T.classRun}: ${name}` : T.classRun));
    body.appendChild(tools);
    let which = tracks.length > 1 ? 'all' : '0';
    if (tracks.length > 1) {
      const select = h('select', 'lab-select');
      select.setAttribute('aria-label', T.sceneLabel);
      const add = (value, text) => { const o = h('option', null, text); o.value = value; select.appendChild(o); };
      add('all', T.allScenes(tracks.length));
      tracks.forEach((k, i) => add(String(i), T.sceneOption(i + 1, k.frames, k.model.timestep)));
      select.addEventListener('change', () => { which = select.value; setup(); });
      tools.appendChild(select);
    }
    const view = h('div', 'lab-view');
    body.appendChild(view);
    let viewer;
    try {
      viewer = LabKit.createViewer(THREE, view, {
        onEvict: () => {
          el.textContent = '';
          LabKit.mountReplay(el);
          el.appendChild(h('p', 'lab-note', T.evicted));
        },
      });
    } catch (e) { showError(body, e); return; }
    const insts = [];
    const shown = () => (which === 'all' ? tracks.map((_, i) => i) : [Number(which)]);
    const format = (t, d) => {
      if (shown().every((i) => tracks[i].still)) return `${T.order} ${Math.round(t / 0.1) + 1} / ${Math.round(d / 0.1) + 1}`;
      return `${t.toFixed(3)} / ${d.toFixed(3)} ${T.seconds}`;
    };
    const timeline = LabKit.createTimeline(body, { duration: 1, onTime: draw, onHome: () => viewer.goHome(), format });
    const notes = [T.replayNote];
    if (tracks.some((k) => k.still)) notes.push(T.forwardOnly);
    if (rec.skipped) notes.push(T.skippedScenes(rec.skipped));
    notes.push(T.dragHint);
    body.appendChild(h('p', 'lab-note', notes.join(' ')));

    function draw(t) {
      for (const { i, inst } of insts) {
        const k = tracks[i];
        viewer.setFrame(inst, k.xpos, k.xmat, LabKit.util.frameAt(k.t, t), k.model.ngeom);
      }
    }
    function setup() {
      viewer.clear();
      insts.length = 0;
      const list = shown();
      let span = 0.6;
      for (const i of list) {
        const k = tracks[i], n = k.model.ngeom;
        for (let g = 0; g < n; g++) if (k.model.type[g] !== LabKit.GEOM.PLANE) span = Math.max(span, Math.abs(k.xpos[g * 3]) * 2 + k.model.size[g][0] * 2);
      }
      list.forEach((i, j) => {
        const off = list.length > 1 ? [(j - (list.length - 1) / 2) * span * 1.25, 0, 0] : [0, 0, 0];
        insts.push({ i, inst: viewer.addRecorded(tracks[i].model, off) });
      });
      timeline.pause();
      const duration = Math.max(0.1, ...list.map((i) => tracks[i].t[tracks[i].t.length - 1]));
      timeline.setDuration(duration);
      // Frame the whole replay (FIT_SAMPLES + 1 moments), then show the first frame.
      viewer.fit((measure) => {
        for (let s = 0; s <= FIT_SAMPLES; s++) { draw((duration * s) / FIT_SAMPLES); measure(); }
      });
      timeline.setTime(0);
    }
    setup();
  }
})(typeof window !== 'undefined' ? window : globalThis);
