/* Writes the first picture into widget.html, so that the figure is there before the script runs, or without it.
   usage: node make_static.js [--check]   (--check only says whether the file is up to date) */
'use strict';
const fs = require('fs'), path = require('path');
const core = require('./widget.js');
const file = path.join(__dirname, 'widget.html');
const [kp, depth, guard] = [1000, 0.01, false], sim = core.run(kp, depth, guard);
const old = fs.readFileSync(file, 'utf8');
const put = (text, name, inner) => text.replace(new RegExp(`(<!--${name}-->)[^]*?(</svg>)`), (m, a, b) => a + inner + b);
let now = put(put(old, 'scene', core.scene(sim, core.STEPS)), 'plot', core.plot(sim, null, 560));
now = now.replace(/(<p class="wg-verdict"[^>]*>)[^<]*/, (m, a) => a + core.verdict(kp, depth, guard, sim));
if (process.argv.includes('--check')) { console.log(now === old ? 'OK' : 'widget.html is older than widget.js: node make_static.js'); process.exit(now === old ? 0 : 1); }
fs.writeFileSync(file, now);
console.log('OK');
