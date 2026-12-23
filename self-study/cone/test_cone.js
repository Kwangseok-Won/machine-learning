// The page's own computation (page.js, part 1) must give the numbers of data.json, which gen_data.py made by running the
// committed class code; the class bench in MuJoCo's WebAssembly build (the live bench of section 4) must give the same
// slips as the Python runs; and cone.html must hold what build.py promised.
// usage: node test_cone.js        (run build.py first; last line: ALL CHECKS PASSED)
// The engine files mujoco.js and mujoco.wasm (MuJoCo 3.17.0, 11 MB, not in git; the site serves them under lab/) are
// looked for in LAB_DIR and in ../robotics/lab/data/vendor. Without them that part is skipped, and the test says so.
'use strict';
const fs = require('fs');
const os = require('os');
const path = require('path');
const { execFileSync } = require('child_process');
const { pathToFileURL } = require('url');
const G = require('./page.js');
const D = JSON.parse(fs.readFileSync(path.join(__dirname, 'data.json'), 'utf8'));
const HTML = fs.readFileSync(path.join(__dirname, 'cone.html'), 'utf8');

let passed = 0, failed = 0;
const worst = {};
function near(label, got, want, tol = 1e-12) {
  const g = [got].flat(4), w = [want].flat(4);
  let ok = g.length === w.length, d = 0;
  if (ok) for (let i = 0; i < g.length; i++) { const e = Math.abs(g[i] - w[i]); if (!(e <= tol)) ok = false; if (Number.isFinite(e)) d = Math.max(d, e); }
  const key = label.replace(/ \d.*$/, '');
  worst[key] = Math.max(worst[key] || 0, d);
  if (ok) passed++; else { failed++; console.log(`FAIL ${label}: got ${JSON.stringify(got).slice(0, 200)}, want ${JSON.stringify(want).slice(0, 200)} (tol ${tol}, off by ${d})`); }
}
function same(label, got, want) {
  if (JSON.stringify(got) === JSON.stringify(want)) passed++;
  else { failed++; console.log(`FAIL ${label}: got ${JSON.stringify(got).slice(0, 300)}, want ${JSON.stringify(want).slice(0, 300)}`); }
}
function truth(label, ok) { if (ok) passed++; else { failed++; console.log(`FAIL ${label}`); } }
const P = D.params, gk = (grip) => (Number.isInteger(grip) ? grip.toFixed(1) : String(grip));

// ---- one contact: the arrows of deck page 34, read by b05 from MuJoCo ----
near('half angle for mu 1', G.halfAngle(P.mu), D.half_angle);
for (const a of D.arrows) {
  const j = G.judge(a.normal, a.tangential, P.mu);
  near(`arrow ${a.grip} N`, [j.ratio, j.tilt, 45 - j.tilt], [a.ratio, a.angle, a.margin], 1e-10);
  const k = G.judge(a.grip, P.mass * P.g / 2, P.mu);                        // what the wedge figure computes from its sliders
  near(`arrow from the sliders ${a.grip} N`, [k.ratio, k.tilt], [a.ratio, a.angle], 1e-6);
  same(`state at ${a.grip} N`, [j.state, k.state], ['hold', 'hold']);
  near(`page 36 at ${a.grip} N: friction gives what is needed`, k.actual, a.tangential, 1e-6);
}
for (const [grip, angle] of Object.entries(D.angle_at)) near(`tilt at ${grip} N`, G.tilt(Number(grip), D.half), angle, 1e-12);
same('states at the edge of the cone', [[0.95, 'slip'], [0.98, 'edge'], [0.981, 'edge'], [0.982, 'edge'], [1.0, 'hold']].map(([n]) => G.judge(n, D.half, 1).state), ['slip', 'edge', 'edge', 'edge', 'hold']);
const out = G.judge(1, 2, 0.5);
same('outside the cone the friction stays at mu N', [out.state, out.actual, out.lack, out.limit], ['slip', 0.5, 1.5, 0.5]);

// ---- section 6: min_grip_force() of b03, to the last bit ----
const N = D.need;
same('least grip force', [G.minForce(P.mass, P.mu), G.minForce(P.mass, P.mu, 2), G.minForce(P.mass, P.mu, N.accel0), G.minForce(0.2, 0.5), G.minForce(0.5, 1)], [N.base, N.accel2, N.at_start, N.quiz40, N.lab39]);
same('least grip force, page 29', N.examples.map((e) => G.minForce(e.mass, e.mu)), N.examples.map((e) => e.force));
near('twice the least force', G.tilt(2 * N.base, D.half), D.derived.safe2_angle, 1e-12);

// ---- section 5: the pyramid's share by direction, against the formula of gen_data.py and MuJoCo's measured limit ----
near('pyramid share', D.limit.deg.map((a) => G.pyramidShare(a)), D.limit.inscribed, 1e-12);
near('pyramid share against MuJoCo', D.limit.deg.map((a) => G.pyramidShare(a)), D.limit.pyramid, 0.006);
near('pyramid share at 45 degrees', G.pyramidShare(45), D.derived.diag_share, 1e-12);
near('needed force when also pulled sideways', Math.hypot(D.half, D.half), D.side.need, 1e-12);
near('limit of the pyramid for that pull', D.side.grip * G.pyramidShare(45), D.derived.side_pyramid, 1e-12);
same('the pull is inside the cone and outside the pyramid', [D.side.need < D.side.grip, D.side.need < D.derived.side_pyramid], [true, false]);

// ---- section 3: the slope ----
const cls = D.slope;
near('tan of the class slope', G.slope(cls.class_deg, 1).ratio, cls.class_tan, 5e-4);
same('class slope: which friction holds', cls.class_rows.map((r) => G.slope(cls.class_deg, r.mu).state), cls.class_rows.map((r) => (r.mu > cls.class_tan ? 'hold' : 'slip')));
for (const r of cls.class_rows) near(`class slope, half a t squared, mu ${r.mu}`, G.slope(cls.class_deg, r.mu).accel / 2, r.formula, 6e-4);
for (const r of cls.rapier.rows) {
  near(`half angle for mu ${r.mu}`, G.halfAngle(r.mu), r.arctan, 1e-12);
  truth(`slope figure and Rapier agree at ${r.below} degrees, mu ${r.mu}`, G.slope(r.below, r.mu).state !== 'slip' && r.holds);
  const up = G.slope(r.above, r.mu).state;
  truth(`slope figure and Rapier agree at ${r.above} degrees, mu ${r.mu}`, r.slides ? up === 'slip' || up === 'edge' : up === 'edge');
}

// ---- section 4: the recorded runs are the class runs ----
for (const row of D.sweep) for (const [key, col] of [['pyr1', 'default'], ['ell10', 'elliptic']]) {
  const r = D.replay.runs[`${key}/${gk(row.grip)}`];
  if (r) near(`recorded run ${key} ${row.grip} N ends at the slip of b04`, r.end, row[col], 1e-5);
}
// how a run ended, read from its rows: below the least grip force the box stays on the table, with every force on the edge of the cone
for (const [key, run] of Object.entries(D.replay.runs)) {
  const o = G.outcome(run, P.mu), below = Number(key.split('/')[1]) < D.half;
  same(`outcome of ${key}`, [o.kind, o.kind === 'stay' && o.edge], below ? ['stay', true] : [run.end > G.SEEN ? 'slid' : 'held', false]);
}
same('the bench text with the class values is the class text', G.benchXml(D.bench_template, { grip: 1.1, mass: 0.2, pad: '1.0', cone: 'elliptic', impratio: 10 }).includes('cone="elliptic" impratio="10"/>'), true);
truth('the bench text has no gap left', !/\{[A-Z]+\}/.test(G.benchXml(D.bench_template, { grip: 2, mass: 0.3, pad: 0.7, cone: 'pyramidal', impratio: 1 })));

// ---- the same bench in the WebAssembly engine ----
async function engineChecks() {
  const dir = [process.env.LAB_DIR, path.join(__dirname, '..', 'robotics', 'lab', 'data', 'vendor')]
    .find((d) => d && fs.existsSync(path.join(d, 'mujoco.js')) && fs.existsSync(path.join(d, 'mujoco.wasm')));
  if (!dir) { console.log('SKIPPED: the engine files mujoco.js and mujoco.wasm are not here (LAB_DIR), so the live bench was not compared'); return; }
  const wasm = fs.readFileSync(path.join(dir, 'mujoco.wasm'));
  same('the sizes that the page announces', [fs.statSync(path.join(dir, 'mujoco.js')).size, wasm.length], [D.downloads.mujoco_js, D.downloads.mujoco_wasm]);
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'cone-'));                 // Node reads the module only under the name .mjs
  fs.copyFileSync(path.join(dir, 'mujoco.js'), path.join(tmp, 'mujoco.mjs'));
  const load = (await import(pathToFileURL(path.join(tmp, 'mujoco.mjs')).href)).default;
  const mj = await load({ wasmBinary: new Uint8Array(wasm) });
  same('the engine version that the page names', [mj.mj_versionString(), HTML.includes(`MuJoCo ${mj.mj_versionString()}`)], ['3.17.0', true]);
  const run = (grip, s) => G.benchRun(mj, G.benchXml(D.bench_template, { grip, mass: P.mass, pad: P.pad_mu, cone: s.cone, impratio: s.impratio }));
  for (const s of D.settings) for (const [i, grip] of D.grips.entries()) {
    const r = run(grip, s);
    near(`live bench ${s.key} ${grip} N against Python`, r.end, D.grid[s.key][i], 1e-6);
    const rec = D.replay.runs[`${s.key}/${gk(grip)}`];
    if (!rec) continue;
    same(`live bench ${s.key} ${grip} N: rows`, r.n.length, rec.n.length);
    near(`live bench rows, slip ${s.key} ${grip} N`, r.slip, rec.slip, 6e-4);
    near(`live bench rows, forces ${s.key} ${grip} N`, [r.n, r.t], [rec.n, rec.t], 6e-4);
    near(`live bench rows, lengths ${s.key} ${grip} N`, [r.width, r.lift], [rec.width, rec.lift], 6e-6);
  }
  // page 39's box of 0.5 kg: the class setting as lab2.py prints it, and MuJoCo's default, where it is lifted and lost
  const heavy = (grip, mass, pad, cone, impratio) => G.benchRun(mj, G.benchXml(D.bench_template, { grip, mass, pad, cone, impratio }));
  for (const [i, row] of D.lab2_default.entries()) {
    near(`page 39's box, class setting ${row.grip} N`, heavy(row.grip, D.deck.p39.mass, P.pad_mu, 'elliptic', 10).end, D.lab2[i].slip, 0.05 + 1e-9);
    const r = heavy(row.grip, D.deck.p39.mass, P.pad_mu, 'pyramidal', 1), o = G.outcome(r, P.mu);
    near(`page 39's box, default setting ${row.grip} N against Python`, r.end, row.slip, 1e-6);
    near(`page 39's box, default setting ${row.grip} N: how far it rose`, o.top, 1000 * row.top, 0.3);
    same(`page 39's box, default setting ${row.grip} N: how it ended`, [o.kind, row.grip > D.need.lab39 && o.share < 0.98], [['stay', false], ['stay', false], ['lost', true], ['lost', true], ['slid', true]][i]);
  }
  // the other ways to end that the sliders can reach: [kind, inside the cone, every force on the edge]
  for (const [args, want] of [[[3.5, 1, 1.5, 'pyramidal', 1], ['stay', true, false]], [[4.5, 1, 1, 'pyramidal', 1], ['stay', false, false]], [[4.5, 1, 1, 'elliptic', 10], ['stay', false, true]],
    [[7.4, 0.75, 0.5, 'elliptic', 10], ['lost', false, true]], [[12, 0.05, 1.5, 'elliptic', 100], ['held', false, false]]]) {
    const o = G.outcome(heavy(...args), Math.max(args[2], P.box_mu));
    same(`how a run ended: ${args.join(' ')}`, [o.kind, o.kind !== 'held' && o.share < 0.98, o.edge], want);
  }
  fs.rmSync(tmp, { recursive: true });
}

// ---- cone.html: what build.py promised ----
function pageChecks() {
  truth('page is built (no marks left)', !/\{\{/.test(HTML.replace(/<script\b[\s\S]*?<\/script>/g, '')));
  same('sections in order', [...HTML.matchAll(/<h2 id="([^"]+)"/g)].map((m) => m[1]), ['contact', 'wedge', 'slope', 'bench', 'pyramid', 'grip', 'fixes', 'check', 'more']);
  truth('every section has a short name for the contents', [...HTML.matchAll(/<h2 id="[^"]+"([^>]*)>/g)].every((m) => /data-short="\d\. /.test(m[1])));
  same('widgets', [...HTML.matchAll(/<figure class="widget" data-fig="([^"]+)"/g)].map((m) => m[1]), ['contact', 'wedge', 'slope', 'bench', 'limit', 'creep', 'calc']);
  same('3D views with a fallback paragraph', [...HTML.matchAll(/<div class="fig3d" data-fig="([^"]+)"[^>]*>\s*<p class="fig3d-fallback">[^<]{40,}<\/p>/g)].map((m) => m[1]), ['cone3d', 'slope3d']);
  truth('every drawing has a description', [...HTML.matchAll(/<div class="fig( grab)?" data-role="[^"]+"[^>]*>/g)].every((m) => /data-label="[^"]{20,}"/.test(m[0])));
  const map = JSON.parse(HTML.match(/<script type="importmap">([\s\S]*?)<\/script>/)[1]).imports, jsd = 'https://cdn.jsdelivr.net/npm/';
  same('import map pins the versions', [map.react, map['@react-three/fiber'], map.three, map['@react-three/rapier']],
    ['react@19.3.1/+esm', '@react-three/fiber@9.8.2/+esm', 'three@0.182.0/+esm', '@react-three/rapier@2.2.0/+esm'].map((x) => jsd + x));
  truth('the import map leads every other address of react, three and fiber to those', Object.entries(map).every(([k, v]) => !/\/(react|three|@react-three\/fiber)@/.test(k) || [map.react, map.three, map['@react-three/fiber']].includes(v)));
  const embedded = JSON.parse(HTML.match(/<script type="application\/json" id="cone-data">([\s\S]*?)<\/script>/)[1]);
  same('embedded data', [embedded.params, embedded.replay, embedded.creep, embedded.template, embedded.scene, embedded.mujoco], [D.params, D.replay, D.creep, D.bench_template, D.slope.rapier.scene, D.mujoco]);
  for (const m of HTML.matchAll(/<input[^>]*\bid="([^"]+)"[^>]*>/g)) {
    truth(`input ${m[1]} has a label and an output`, HTML.includes(`<label for="${m[1]}"`) && HTML.includes(`id="${m[1]}-out"`));
    const [lo, hi, step, v] = ['min', 'max', 'step', 'value'].map((k) => Number(m[0].match(new RegExp(` ${k}="([^"]+)"`))[1]));
    truth(`input ${m[1]} starts inside its range, on a step`, v >= lo && v <= hi && Math.abs((v - lo) / step - Math.round((v - lo) / step)) < 1e-6);
  }
  // the buttons name runs and cases that exist
  const buttons = (fig, name) => [...HTML.split(`data-fig="${fig}"`)[1].split('</figure>')[0].matchAll(new RegExp(`data-${name}="([^"]+)"`, 'g'))].map((m) => m[1]);
  truth('bench buttons have recorded runs', buttons('bench', 'grip').every((g) => buttons('bench', 'key').every((k) => D.replay.runs[`${k}/${gk(Number(g))}`])));
  truth('creep buttons have recorded runs', buttons('creep', 'grip').every((g) => D.creep.runs[`pyr1/${gk(Number(g))}`]));
  same('the arrow buttons are page 34', buttons('wedge', 'grip').map(Number).slice(1), D.arrows.map((a) => a.grip));
  same('the first figure draws page 33', buttons('contact', 'phi').map(Number), [D.p33.left.force, D.p33.right.force].map(Math.round));
  const cases = buttons('calc', 'case').map((c) => c.split(',').map(Number));
  same('calculator cases', cases.map(([m, mu, a]) => G.minForce(m, mu, a)), [...N.examples.map((e) => e.force), N.accel2, N.quiz40, N.lab39]);
  // the tables of the text say what the figures compute (page.js's own number format)
  const SRC = fs.readFileSync(path.join(__dirname, 'page.js'), 'utf8'), grab = (name) => SRC.match(new RegExp(`const ${name} = [^\\n]*;`))[0];
  const fx = new Function(`${grab('MINUS')}\n${grab('fx')}\nreturn fx;`)();
  const text = HTML.replace(/<script\b[\s\S]*?<\/script>/g, '').replace(/&nbsp;/g, ' ');
  for (const a of D.arrows) truth(`table row of ${a.grip} N`, text.includes(`<td class="n">${fx(a.normal, 3)} N</td><td class="n">${fx(a.tangential, 3)} N</td><td class="n">${fx(a.ratio, 2)}</td><td class="n">${fx(a.angle, 1)}°</td>`));
  for (const r of D.sweep) truth(`table row of ${r.grip} N`, text.includes(`<td class="n">${fx(r.grip, 2)} N</td><td class="n">${fx(r.times, 2)}</td><td class="n">${fx(r.default, 1)} mm</td><td class="n">${fx(r.elliptic, 1)} mm</td>`));
  for (const f of ['page.js', 'cone3d.js']) {
    try { execFileSync(process.execPath, ['--check', path.join(__dirname, f)], { stdio: 'pipe' }); passed++; } catch (e) { failed++; console.log(`FAIL ${f} does not parse: ${e.stderr}`); }
  }
}

(async () => {
  await engineChecks();
  pageChecks();
  console.log('largest differences: ' + Object.entries(worst).filter(([, v]) => v > 0).sort((a, b) => b[1] - a[1]).slice(0, 14).map(([k, v]) => `${k} ${v.toExponential(1)}`).join(', '));
  console.log(`${passed} passed, ${failed} failed`);
  if (failed) { console.log('SOME CHECKS FAILED'); process.exit(1); }
  console.log('ALL CHECKS PASSED');
})().catch((e) => { console.error(e); process.exit(1); });
