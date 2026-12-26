// Tests of the lab kit: node test_lab.js (run gen_lab.py first; verify_lab.py wrote the files under verify/).
// 1. Each live scene's numbers against our verified English outputs and our own Python runs.
// 2. Decoding of the recorded arrays (base64 float32) against Python's decoding.
// 3. Helpers (Python number formats, numpy rounding) and the English-only rule for code and data keys.
// 4. The one file per folder that the pages fetch (rec/<folder>.json, embed.py) holds every recording of the folder, and
//    the player fetches it once.
const fs = require('fs');
const os = require('os');
const path = require('path');
const { pathToFileURL } = require('url');

const HERE = __dirname;
const ROBOTICS = path.dirname(HERE);
const read = (p) => fs.readFileSync(p, 'utf8');
const json = (p) => JSON.parse(read(p));
const LabKit = require('./strings.js');
require('./engine.js');
require('./player.js');
for (const s of ['b10_ik2_analytic', 'b15_position_kp', 'b19_timestep', 'b09_q_effect']) require(`./scenes/${s}.js`);
const { util, scenes, T } = LabKit;
const sources = json(path.join(HERE, 'data', 'scenes.json'));

let passed = 0, failed = 0;
function check(name, ok, detail = '') {
  if (ok) passed++; else { failed++; console.log(`FAIL ${name}${detail ? ': ' + detail : ''}`); }
}
const outputLines = (rel) => read(path.join(ROBOTICS, rel)).replace(/\r/g, '').split('\n').filter((l) => l.length);
const maxAbsDiff = (a, b) => a.reduce((m, x, i) => Math.max(m, Math.abs(x - b[i])), 0);

async function loadMujoco() {
  const tmp = path.join(os.tmpdir(), `lab-mujoco-${process.pid}.mjs`);
  fs.copyFileSync(path.join(HERE, 'data', 'vendor', 'mujoco.js'), tmp);
  try {
    const load = (await import(pathToFileURL(tmp).href)).default;
    return await load({ wasmBinary: fs.readFileSync(path.join(HERE, 'data', 'vendor', 'mujoco.wasm')), print: () => {}, printErr: () => {} });
  } finally { fs.unlinkSync(tmp); }
}

function testHelpers() {
  check('pyG 7.86e+05', util.pyG(785823.4) === '7.86e+05');
  check('pyG 0.101', util.pyG(0.10050377) === '0.101');
  check('pyG 0.32', util.pyG(0.3200036) === '0.32');
  check('pyE 3.5e-16', util.pyE(3.4694469519536142e-16) === '3.5e-16');
  check('pyE 0.0e+00', util.pyE(0) === '0.0e+00');
  check('npRound half to even', util.npRound(0.25, 1) === 0.2 && util.npRound(0.75, 1) === 0.8 && util.npRound(-0.04, 1) === 0 && Object.is(util.npRound(-0.04, 1), -0));
  check('pyMod sign of divisor', util.pyMod(-1, 2 * Math.PI) === -1 + 2 * Math.PI && util.pyMod(1.5, 2) === 1.5);
  check('pyFloat', util.pyFloat(0) === '0.0' && util.pyFloat(0.05) === '0.05' && util.pyFloat(-0.5) === '-0.5');
  check('frameAt', util.frameAt([0, 0.1, 0.2], 0.15) === 1 && util.frameAt([0, 0.1, 0.2], -1) === 0 && util.frameAt([0, 0.1, 0.2], 5) === 2);
  const glue = read(path.join(HERE, 'data', 'vendor', 'mujoco.js'));
  const script = LabKit.glueToScript(glue);
  check('glue becomes a classic script', !/import\.meta|export default|new Function\(/.test(script) && script.includes('new __labFunction('));
}

function testB15(mujoco) {
  const scene = scenes.b15_position_kp, src = sources.b15_position_kp;
  const v = scene.defaults(src);
  check('b15 first values from the English file', v.target_deg === 60 && v.kp0 === 5 && v.kp1 === 20 && v.kp2 === 100 && v.dampratio === 1 && v.duration === 3);
  const res = scene.simulate(mujoco, src, v);
  const want = outputLines('en/04-mujoco-basics/outputs/b15_position_kp.txt').filter((l) => l.startsWith('kp='));
  const got = scene.printLines(res);
  check('b15 printed lines = English output', JSON.stringify(got) === JSON.stringify(want), `\n  got  ${got.join('\n       ')}\n  want ${want.join('\n       ')}`);
  const ref = json(path.join(HERE, 'verify', 'ref_b15.json'));
  let worst = 0;
  for (const c of ref.cases) {
    const vc = { target_deg: c.case.target_deg, kp0: c.case.kps[0], kp1: c.case.kps[1], kp2: c.case.kps[2], dampratio: Number(c.case.dampratio), duration: c.case.duration };
    const r = scene.simulate(mujoco, src, vc);
    r.runs.forEach((run, i) => {
      const py = c.runs[i];
      check(`b15 steps kp=${run.kp}`, run.undamped.t.length === py.steps && run.damped.t.length === py.steps);
      const u = run.undamped.deg.filter((_, k) => k % 10 === 0), d = run.damped.deg.filter((_, k) => k % 10 === 0);
      worst = Math.max(worst, maxAbsDiff(u, py.undamped_every10), maxAbsDiff(d, py.damped_every10));
    });
    // the printed numbers of a second case, formatted from the Python values with the same rules
    const lines = scene.printLines(r);
    // the numbers written next to the curves are the printed maximum and last angle
    r.runs.forEach((run, i) => {
      const m = lines[i].match(/and\s+(\S+) deg \/ .* s\s+(\S+) deg \(/);
      check(`b15 case ${vc.target_deg} kp=${run.kp} plot notes = printed numbers`, !!m && scene.noteAt(run.undamped, 'undamped').text === m[1]
        && scene.noteAt(run.damped, 'damped').text === m[2], `${lines[i]} vs ${scene.noteAt(run.undamped, 'undamped').text}, ${scene.noteAt(run.damped, 'damped').text}`);
    });
    c.runs.forEach((py, i) => {
      const fake = { v: vc, runs: [{ kp: py.kp, undamped: { deg: [py.undamped_min, py.undamped_max] }, damped: { deg: [py.damped_last] } }] };
      check(`b15 case ${vc.target_deg} kp=${py.kp} line`, scene.printLines(fake)[0] === lines[i], `${lines[i]} vs ${scene.printLines(fake)[0]}`);
    });
  }
  check('b15 trajectories within 1e-6 deg of MuJoCo 4.0.1', worst < 1e-6, `max diff ${worst}`);
  console.log(`b15: largest angle difference to Python MuJoCo ${ref.mujoco}: ${worst.toExponential(2)} deg`);
  check('b15 index at time', scene.indexAt({ t: [0.002, 0.004, 0.006] }, 0.004) === 1 && scene.indexAt({ t: [0.002] }, 0) === -1);
}

function testB19(mujoco) {
  const scene = scenes.b19_timestep, src = sources.b19_timestep;
  const v = scene.defaults(src);
  check('b19 first values from the English file', v.dt0 === 0.002 && v.dt1 === 0.019 && v.dt2 === 0.021 && v.stiffness === 10000 && v.mass === 1 && v.x0 === 0.1 && v.duration === 0.5);
  check('b19 XML unchanged for the first values', scene.modelXml(src, v) === src.xml);
  const res = scene.simulate(mujoco, src, v);
  const want = outputLines('en/04-mujoco-basics/outputs/b19_timestep.txt').filter((l) => !l.startsWith('saved'));
  const got = scene.printLines(res);
  check('b19 printed lines = English output', JSON.stringify(got) === JSON.stringify(want), `\n  got  ${got.join('\n       ')}\n  want ${want.join('\n       ')}`);
  const ref = json(path.join(HERE, 'verify', 'ref_b19.json'));
  let worstRel = 0;
  for (const c of ref.cases) {
    const vc = { dt0: c.case.dts[0], dt1: c.case.dts[1], dt2: c.case.dts[2], stiffness: c.case.stiffness, mass: c.case.mass, x0: c.case.x0, duration: c.case.duration };
    const r = scene.simulate(mujoco, src, vc);
    check(`b19 omega k=${vc.stiffness}`, r.omega === c.omega);
    r.runs.forEach((run, i) => {
      const py = c.runs[i];
      check(`b19 steps dt=${run.dt}`, run.x.length === py.steps, `${run.x.length} vs ${py.steps}`);
      const rel = run.x.reduce((m, x, k) => Math.max(m, Math.abs(x - py.x[k]) / Math.max(1e-12, Math.abs(py.x[k]))), 0);
      worstRel = Math.max(worstRel, rel);
      check(`b19 farthest text dt=${run.dt}`, util.pyG(run.farthest) === util.pyG(py.farthest));
      const th = scene.theory(run.dt, r.omega, vc.x0);
      check(`b19 hw label dt=${run.dt}`, th.hw.toFixed(2) === (run.dt * c.omega).toFixed(2));
      // the theory line is the envelope of the swing: the samples never pass it, and with the file's values they reach it
      if (th.stable) check(`b19 theory bound dt=${run.dt}`, py.farthest <= th.bound * (1 + 1e-9), `${th.bound} vs ${py.farthest}`);
      if (th.stable && c === ref.cases[0]) check(`b19 theory bound reached dt=${run.dt}`, Math.abs(th.bound - py.farthest) / py.farthest < 0.01, `${th.bound} vs ${py.farthest}`);
      if (!th.stable) check(`b19 unstable run grows dt=${run.dt}`, py.farthest > 10 * vc.x0 || py.steps < 12);
    });
  }
  check('b19 positions within 1e-9 (relative) of MuJoCo 4.0.1', worstRel < 1e-9, `max relative diff ${worstRel}`);
  console.log(`b19: largest relative position difference to Python MuJoCo ${ref.mujoco}: ${worstRel.toExponential(2)}`);
}

function testB10() {
  const scene = scenes.b10_ik2_analytic, src = sources.b10_ik2_analytic;
  const v = scene.defaults(src);
  check('b10 first values from the English file', v.x === 0.5 && v.y === 0.3 && v.upper === 0.4 && v.fore === 0.3);
  const got = scene.printLines(scene.simulate(null, src, v));
  const want = outputLines('day2/page/outputs/b10_ik2_analytic.txt');
  check('b10 line count', got.length === want.length, `${got.length} vs ${want.length}`);
  let sameErrors = 0, errorLines = 0;
  got.forEach((line, i) => {
    const strip = (l) => l.replace(/\(check error [^)]*\)/, '');
    check(`b10 line ${i + 1} (angles and counts)`, strip(line) === strip(want[i] || ''), `${line} vs ${want[i]}`);
    const a = line.match(/check error (\S+)m/), b = (want[i] || '').match(/check error (\S+)m/);
    if (a && b) {
      errorLines++;
      if (a[1] === b[1]) sameErrors++;
      check(`b10 line ${i + 1} check error below 1e-15`, Number(a[1]) < 1e-15 && Number(b[1]) < 1e-15);
    }
  });
  console.log(`b10: check error identical to Python in ${sameErrors} of ${errorLines} lines (both below 1e-15 m in all)`);
  const ref = json(path.join(HERE, 'verify', 'ref_b10.json'));
  let worst = 0, count = 0, rings = 0;
  for (const c of ref.cases) {
    const [L1, L2] = c.links, [x, y] = c.target;
    const r = scene.inverseKinematics2(L1, L2, x, y);
    check(`b10 solutions count ${c.links} ${c.target}`, r.solutions.length === c.solutions.length, `${r.solutions.length} vs ${c.solutions.length}`);
    r.solutions.forEach(([s, e], k) => {
      if (!c.solutions[k]) return;
      worst = Math.max(worst, Math.abs(s - c.solutions[k][0]), Math.abs(e - c.solutions[k][1]));
      count++;
      const err = scene.checkError({ upper: L1, fore: L2 }, c.target, s, e);
      check('b10 check error below 1e-15', err < 1e-15 && c.errors[k] < 1e-15, `${err} ${c.errors[k]}`);
    });
    // the shaded ring of the picture (reach radii written under it) holds exactly the targets numpy solves
    const [rin, rout] = scene.reachRadii(L1, L2), dist = Math.hypot(x, y);
    if (Math.abs(dist - rin) > 1e-9 && Math.abs(dist - rout) > 1e-9) {
      rings++;
      check(`b10 ring ${c.links} ${c.target}`, (dist > rin && dist < rout) === (c.solutions.length > 0), `r ${dist} ring ${rin}..${rout} numpy ${c.solutions.length}`);
    }
  }
  check('b10 angles within 1e-12 rad of numpy', worst < 1e-12, `max diff ${worst}`);
  check('b10 ring checked on most grid targets', rings > 500, `${rings}`);
  console.log(`b10: ${count} solutions on the grid, largest angle difference to numpy ${worst.toExponential(2)} rad`);
}

function testB09() {
  const scene = scenes.b09_q_effect, src = sources.b09_q_effect;
  const rng = json(path.join(HERE, 'data', 'rng.json')).seeds;
  const v = scene.defaults(src);
  const res = scene.simulate(rng[String(v.seed)], v);
  const run = read(path.join(HERE, 'verify', 'b09_q_effect.class_code_run.txt')).replace(/\r/g, '').split('\n').filter((l) => l.includes('|'));
  const want = run.slice(1).map((l) => l.split('|').map((c) => c.trim()));
  const got = scene.rows(res, T);
  check('b09 table = class code run', JSON.stringify(got) === JSON.stringify(want), `\n  got  ${JSON.stringify(got)}\n  want ${JSON.stringify(want)}`);
  const ref = json(path.join(HERE, 'verify', 'ref_b09.json'));
  for (const c of ref.cases) {
    const vc = { noise: c.noise_sigma, rSigma: c.r_sigma, after: c.after, seed: c.seed };
    c.runs.forEach((r, i) => { vc[`q${i}`] = scene.Q_STEPS.findIndex((q) => q === r.q); });
    check(`b09 case seed ${c.seed}: Q on the slider steps`, [0, 1, 2, 3, 4].every((i) => vc[`q${i}`] >= 0));
    const r = scene.simulate(rng[String(c.seed)], vc);
    check(`b09 case seed ${c.seed}: measurements bit for bit`, r.measured.every((x, k) => x === c.measured[k]));
    r.runs.forEach((run, i) => {
      const py = c.runs[i];
      check(`b09 seed ${c.seed} Q ${py.q}: estimates and gains bit for bit`, run.estimates.every((x, k) => x === py.estimates[k]) && run.gains.every((x, k) => x === py.gains[k]));
      check(`b09 seed ${c.seed} Q ${py.q}: catch-up`, run.catchUp === py.catch_up);
      check(`b09 seed ${c.seed} Q ${py.q}: spread`, py.spread == null ? run.spread == null : run.spread === py.spread, `${run.spread} vs ${py.spread}`);
    });
  }
}

const recFolders = (dir) => fs.readdirSync(dir, { withFileTypes: true }).filter((e) => e.isDirectory()).map((e) => e.name);

async function testBundles() {
  const dir = path.join(HERE, 'data', 'rec');
  const bundles = fs.readdirSync(dir).filter((f) => f.endsWith('.json'));
  check('recordings in one file per folder of a page', bundles.length >= 3, bundles.join(' '));
  for (const f of bundles) {
    const all = json(path.join(dir, f)), folder = f.slice(0, -5);
    const names = fs.readdirSync(path.join(dir, folder)).map((x) => x.slice(0, -5)).sort();
    check(`rec/${f}: every recording of the folder`, JSON.stringify(Object.keys(all)) === JSON.stringify(names));
    check(`rec/${f}: the recordings as they are`, names.every((n) => JSON.stringify(all[n]) === JSON.stringify(json(path.join(dir, folder, `${n}.json`)))));
  }
  const kept = LabKit.fetchJson, asked = [];
  let offline = true;
  LabKit.fetchJson = async (p) => { asked.push(p); if (offline) throw new Error('offline'); return json(path.join(HERE, 'data', p)); };
  const error = await LabKit.fetchRecording('rec/04-mujoco-basics/b09_slope.json').catch((e) => e);
  check('fetchRecording passes an error on', error instanceof Error && error.message === 'offline');
  offline = false;
  const [a, b] = await Promise.all(['b09_slope', 'b10_bounce'].map((n) => LabKit.fetchRecording(`rec/04-mujoco-basics/${n}.json`)));
  const again = await LabKit.fetchRecording('rec/04-mujoco-basics/b09_slope.json');
  check('fetchRecording tries again after an error and then fetches a folder once', asked.length === 2 && asked.every((p) => p === 'rec/04-mujoco-basics.json'), asked.join(' '));
  check('fetchRecording gives the recording that was asked for', JSON.stringify(a) === JSON.stringify(json(path.join(dir, '04-mujoco-basics', 'b09_slope.json')))
    && JSON.stringify(b) === JSON.stringify(json(path.join(dir, '04-mujoco-basics', 'b10_bounce.json'))) && again === a);
  const before = JSON.stringify(a);
  LabKit.decodeRecording(a);
  check('decoding leaves the kept recording as it is', JSON.stringify(a) === before);
  LabKit.fetchJson = kept;
}

function testRecordings() {
  const checks = json(path.join(HERE, 'data', 'rec_check.json'));
  check('rec_check has entries', checks.length > 0);
  for (const c of checks) {
    const rec = json(path.join(HERE, 'data', c.file));
    const s = rec.scenes[c.scene], q = util.f32(s.qpos), x = util.f32(s.xpos);
    const model = rec.models[s.model];
    check(`${c.file}: qpos length`, q.length === c.frames * c.nq && s.frames === c.frames && model.nq === c.nq);
    check(`${c.file}: xpos length`, x.length === c.frames * model.ngeom * 3);
    check(`${c.file}: xmat length`, util.f32(s.xmat).length === c.frames * model.ngeom * 9);
    check(`${c.file}: first and last qpos`, c.qpos_first.every((v, i) => v === q[i]) && c.qpos_last.every((v, i) => v === q[q.length - c.nq + i]));
    check(`${c.file}: last xpos`, c.xpos_last.every((v, i) => v === x[x.length - 3 + i]));
    check(`${c.file}: times sorted`, s.t.every((t, i) => i === 0 || t >= s.t[i - 1]));
    // what the replay shows: the player's decoding gives the same frame count, timestep, end time and last pose
    const track = LabKit.decodeRecording(rec)[c.scene], n = model.ngeom;
    check(`${c.file} scene ${c.scene}: player frames, timestep, end`, track.frames === c.frames && track.model.timestep === c.timestep
      && s.t[s.t.length - 1] === c.t_last && (track.still || track.t[track.t.length - 1] === c.t_last), `${track.frames} ${track.model.timestep} ${track.t[track.t.length - 1]}`);
    check(`${c.file} scene ${c.scene}: player last pose`, c.xpos_last.every((v, i) => v === track.xpos[track.xpos.length - 3 + i]) && track.xpos.length === c.frames * n * 3);
  }
  const sceneCount = json(path.join(HERE, 'data', 'lessons.json')).examples.filter((x) => x.recording).reduce((a, x) => a + x.recording.scenes, 0);
  check('rec_check covers every recorded scene', checks.length === sceneCount, `${checks.length} vs ${sceneCount}`);
  const lessons = json(path.join(HERE, 'data', 'lessons.json'));
  let n = 0;
  for (const e of lessons.examples.filter((x) => x.recording)) {
    const rec = json(path.join(HERE, 'data', e.recording.file));
    for (const s of rec.scenes) {
      const m = rec.models[s.model];
      n++;
      if (util.f32(s.xpos).length !== s.frames * m.ngeom * 3 || util.f32(s.xmat).length !== s.frames * m.ngeom * 9 || s.t.length !== s.frames) {
        check(`${e.recording.file}: array sizes`, false);
      }
      for (const mesh of Object.values(m.meshes)) {
        const faces = util.i32(mesh.f), verts = util.f32(mesh.v);
        if (!(faces.length % 3 === 0 && verts.length % 3 === 0 && faces.every((f) => f >= 0 && f < verts.length / 3))) check(`${e.recording.file}: mesh indices`, false);
      }
    }
  }
  check('every recording decodes', n > 0);
  console.log(`recordings: ${lessons.examples.filter((x) => x.recording).length} files, ${n} scenes decoded`);
}

function testEnglishOnly() {
  const hangul = /[가-힣ㄱ-ㆎ]/;
  const files = ['engine.js', 'player.js', 'embed.py', 'gen_lab.py', 'recorder.py', 'verify_lab.py', 'test_lab.js', 'lab.css',
    ...fs.readdirSync(path.join(HERE, 'scenes')).map((f) => `scenes/${f}`)];
  for (const f of files) {
    const lines = read(path.join(HERE, f)).split('\n');
    const bad = lines.map((l, i) => [i + 1, l]).filter(([, l]) => hangul.test(l));
    // Korean is allowed only in strings that are learner-facing data (titles, reasons) built in gen_lab.py and embed.py
    const allowed = (l) => /reason_ko|RUN_WORDS|return f?"|f"|"[^"]*[가-힣][^"]*"|'[^']*[가-힣][^']*'/.test(l) && /\.py$/.test(f);
    const real = bad.filter(([, l]) => !allowed(l) && !/test_lab\.js$/.test(f));
    check(`${f}: no Korean in code`, real.length === 0, real.slice(0, 3).map(([n, l]) => `${n}: ${l.trim().slice(0, 80)}`).join(' | '));
  }
  const keysOk = (obj, where) => {
    if (Array.isArray(obj)) return obj.every((x) => keysOk(x, where));
    if (obj && typeof obj === 'object') return Object.entries(obj).every(([k, x]) => !hangul.test(k) && keysOk(x, where));
    return true;
  };
  // the copy rules on every Korean word of strings.js (embed.py checks the words of the built blocks)
  const banned = /[–—!]|아니라/;
  const texts = [];
  const collect = (x) => {
    if (typeof x === 'string') texts.push(x);
    else if (typeof x === 'function') texts.push(String(x(1, 2, 3)));
    else if (Array.isArray(x)) x.forEach(collect);
    else if (x && typeof x === 'object') Object.values(x).forEach(collect);
  };
  collect(T);
  const badWords = texts.filter((s) => banned.test(s));
  check('strings.js follows the copy rules', texts.length > 80 && badWords.length === 0, badWords.join(' | '));
  check('lessons.json keys are English', keysOk(json(path.join(HERE, 'data', 'lessons.json'))));
  check('scenes.json keys are English', keysOk(sources));
  const dir = path.join(HERE, 'data', 'rec');
  for (const folder of recFolders(dir)) for (const f of fs.readdirSync(path.join(dir, folder))) {
    check(`rec ${folder}/${f} keys are English`, keysOk(json(path.join(dir, folder, f))));
  }
}

(async () => {
  testHelpers();
  testRecordings();
  await testBundles();
  testEnglishOnly();
  testB10();
  testB09();
  const mujoco = await loadMujoco();
  testB15(mujoco);
  testB19(mujoco);
  console.log(`${passed} passed, ${failed} failed`);
  if (failed) process.exit(1);
  console.log('ALL CHECKS PASSED');
})().catch((e) => { console.error(e); process.exit(1); });
