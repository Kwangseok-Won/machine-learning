/* Writes the two curves of the first picture into widget.html, so that the figure is there before the script runs, or
   without it. usage: node make_static.js [--check]   (--check only says whether the file is up to date) */
'use strict';
const fs = require('fs'), path = require('path');
const core = require('./widget.js'), data = require('./data.json');
const file = path.join(__dirname, 'widget.html');
const numbers = core.decode(data.numbers), places = core.layout(data.tensors);
const sim = core.run(data.pendulum, core.network(numbers, places, 'policy.mean_net'), null, data.start.angle, data.start.speed);
const old = fs.readFileSync(file, 'utf8');
const put = (text, name, inner) => text.replace(new RegExp(`(<!--${name}-->)[^]*?(</svg>)`), (m, a, b) => a + inner + b);
const now = put(put(old, 'error', core.errorPlot(sim, null, 560)), 'torque', core.torquePlot(sim, null, 560));
if (process.argv.includes('--check')) { console.log(now === old ? 'OK' : 'widget.html is older than widget.js: node make_static.js'); process.exit(now === old ? 0 : 1); }
fs.writeFileSync(file, now);
console.log('OK');
