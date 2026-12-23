// At which slope does the box of section 3 start to slide in Rapier? The same scene as the slope view in cone3d.js (the
// constants SCENE below are copied into data.json and read by the page), without a browser: for every friction
// coefficient of MUS the angle from which the box slides (bisection on fixed slopes), against arctan(mu).
// gen_data.py reads the result, data/rapier.json.
// usage (from the cone folder):
//   curl -sSL -o <scratch>/rapier.mjs "https://cdn.jsdelivr.net/npm/@dimforge/rapier3d-compat@0.19.2/+esm"
//   node check/rapier_slope.mjs <scratch>/rapier.mjs            (writes data/rapier.json; last line OK)
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const RAPIER = await import(pathToFileURL(path.resolve(process.argv[2])).href);
const warn = console.warn; console.warn = () => {};   // rapier3d-compat 0.19.2 warns about its own init call
await RAPIER.init();
console.warn = warn;

// metres and seconds. The slope is a flat slab that turns about the z axis through the origin; +x is its lower end,
// with a stop there. The box is put down near the upper end.
const SCENE = { dt: 1 / 60, g: 9.81, slab: { half: [2.6, 0.08, 0.9] }, stop: { half: [0.06, 0.16, 0.9] },
  box: { half: [0.32, 0.22, 0.32], start: -1.75, density: 400 } };
const MUS = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2];
const RULE = { seconds: 2, moved: 0.05 };             // it slides when it has moved more than 5 cm after 2 s
const D = Math.PI / 180;

/** metres the box has slid down a slope of `deg` degrees after `secs` seconds */
function slide(mu, deg, secs) {
  const world = new RAPIER.World({ x: 0, y: -SCENE.g, z: 0 });
  world.timestep = SCENE.dt;
  const q = { x: 0, y: 0, z: Math.sin(-deg * D / 2), w: Math.cos(deg * D / 2) };
  const t = [Math.cos(deg * D), -Math.sin(deg * D)], n = [Math.sin(deg * D), Math.cos(deg * D)];
  const slab = world.createRigidBody(RAPIER.RigidBodyDesc.kinematicPositionBased().setRotation(q));
  world.createCollider(RAPIER.ColliderDesc.cuboid(...SCENE.slab.half).setFriction(mu), slab);
  world.createCollider(RAPIER.ColliderDesc.cuboid(...SCENE.stop.half).setTranslation(SCENE.slab.half[0], SCENE.slab.half[1] + SCENE.stop.half[1], 0).setFriction(mu), slab);
  const lift = SCENE.slab.half[1] + SCENE.box.half[1], s = SCENE.box.start;
  const box = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(s * t[0] + lift * n[0], s * t[1] + lift * n[1], 0).setRotation(q).setCanSleep(false));
  world.createCollider(RAPIER.ColliderDesc.cuboid(...SCENE.box.half).setFriction(mu).setDensity(SCENE.box.density), box);
  for (let i = 0; i < Math.round(secs / SCENE.dt); i++) world.step();
  const p = box.translation(), d = p.x * t[0] + p.y * t[1] - s;
  world.free();
  return d;
}
const rows = MUS.map((mu) => {
  const want = Math.atan(mu) / D;
  let lo = 0, hi = 80;
  for (let k = 0; k < 15; k++) { const mid = (lo + hi) / 2; if (slide(mu, mid, RULE.seconds) > RULE.moved) hi = mid; else lo = mid; }
  const from = (lo + hi) / 2;
  // whole degrees, as the page's slider gives them: does the box hold on the last whole degree below arctan(mu) and slide on the next?
  const below = Math.ceil(want - 1e-9) - 1, above = Math.floor(want + 1e-9) + 1;
  const holds = slide(mu, below, RULE.seconds) <= RULE.moved, slides = slide(mu, above, RULE.seconds) > RULE.moved;
  console.log(`mu ${mu.toFixed(1)}: arctan ${want.toFixed(3)} deg, slides from ${from.toFixed(3)} (${(from - want).toFixed(3)}); ${below} deg ${holds ? 'holds' : 'SLIDES'}, ${above} deg ${slides ? 'slides' : 'HOLDS'}`);
  return { mu, arctan: want, slides_from: from, below, holds, above, slides };
});
const worst = Math.max(...rows.map((r) => Math.abs(r.slides_from - r.arctan)));
const out = { made: new Date().toISOString().slice(0, 10), engine: '@dimforge/rapier3d-compat', version: RAPIER.version(), node: process.version,
  scene: SCENE, rule: RULE, rows, max_error: worst };
fs.writeFileSync(path.join(HERE, '..', 'data', 'rapier.json'), JSON.stringify(out, null, 1) + '\n');
console.log(`OK: ${rows.length} friction coefficients, largest error ${worst.toFixed(3)} deg`);
