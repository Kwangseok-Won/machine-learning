/* Writes the first picture into widget.html, so that the figure is there before the script runs, or without it.
   usage: node make_static.js [--check]   (--check only says whether the file is up to date) */
'use strict';
const fs = require('fs'), path = require('path');
const core = require('./widget.js');
const file = path.join(__dirname, 'widget.html'), old = fs.readFileSync(file, 'utf8');
const { method, pursuit, v, lag, k } = core.START, WIDE = 760, PLOT = 420;
const sim = core.run(method, pursuit, v, lag), line = core.VALUES.pursuit.map((d) => core.short(core.run(method, d, v, lag)));
const put = (text, name, inner) => text.replace(new RegExp(`(<!--${name}-->)[^]*?(</svg>)`), (m, a, b) => a + inner + b);
const fill = (text, id, words) => text.replace(new RegExp(`(id="path-tracking-${id}"[^>]*>)[^<]*`), (m, a) => a + words);
let now = put(put(old, 'scene', core.scene(sim, k, WIDE)), 'plot', core.plot(method, line, null, pursuit, PLOT));
now = now.replace(/viewBox="0 0 760 \d+" width="760" height="\d+"/, `viewBox="0 0 ${WIDE} ${core.height(WIDE)}" width="${WIDE}" height="${core.height(WIDE)}"`);
now = now.replace(/(id="path-tracking-time" min="0" max=")\d+/, (m, a) => a + sim.frames);
for (const [id, words] of [['verdict', core.verdict(method, pursuit, v, lag, sim, line)], ['seconds', `${core.num(sim.seconds, 1)}초`], ['mean', `${core.num(sim.mean, 3)}m`], ['most', `${core.num(sim.most, 3)}m`]]) now = fill(now, id, words);
if (process.argv.includes('--check')) { console.log(now === old ? 'OK' : 'widget.html is older than widget.js: node make_static.js'); process.exit(now === old ? 0 : 1); }
fs.writeFileSync(file, now);
console.log('OK');
