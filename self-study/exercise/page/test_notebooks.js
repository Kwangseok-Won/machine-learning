// Tests of the notebook pages' pure helpers (nb/pure.js) and of what the worker lets through to the page (makeOutbox()
// of nb/worker.js): node test_notebooks.js. Last line: ALL CHECKS PASSED.
// test_notebooks.py also compares the helpers with the build's Python versions on every saved output.
'use strict';
const assert = require('assert');
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const P = require('./nb/pure.js');

let count = 0;
function check(name, fn) {
  try {
    fn();
    count += 1;
  } catch (e) {
    console.log('FAIL ' + name + ': ' + e.message);
    process.exitCode = 1;
  }
}
const eq = (a, b) => assert.deepStrictEqual(a, b);

check('esc and escAttr', () => {
  eq(P.esc('<a href="x">&</a>'), '&lt;a href="x"&gt;&amp;&lt;/a&gt;');
  eq(P.esc(12), '12');
  eq(P.escAttr('a"b<'), 'a&quot;b&lt;');
});

check('decodeEntities', () => {
  eq(P.decodeEntities('1 &lt; 2 &amp;&nbsp;3'), '1 < 2 & 3');
  eq(P.decodeEntities('&#x27;a&#39; &quot;b&quot;'), '\'a\' "b"');
  eq(P.decodeEntities('&#160;x y'), ' x y');
  eq(P.decodeEntities('&unknown; &#0;'), '&unknown; &#0;');
});

check('stripAnsi', () => {
  eq(P.stripAnsi('\x1b[0;31mValueError\x1b[0m: bad'), 'ValueError: bad');
  eq(P.stripAnsi('a\x1b]8;;http://x\x07b'), 'ab');
});

check('ansiToHtml colors and bold', () => {
  eq(P.ansiToHtml('\x1b[0;31mValueError\x1b[0m: x'), '<span class="a-1">ValueError</span>: x');
  eq(P.ansiToHtml('\x1b[1;32mok\x1b[0m'), '<span class="a-b a-2">ok</span>');
  eq(P.ansiToHtml('\x1b[94mbright\x1b[39m plain'), '<span class="a-4">bright</span> plain');
  eq(P.ansiToHtml('\x1b[38;5;208morange\x1b[0m'), 'orange');
  eq(P.ansiToHtml('\x1b[38;2;1;2;3mrgb\x1b[0m'), 'rgb');
  eq(P.ansiToHtml('\x1b[2Kline'), 'line');
  eq(P.ansiToHtml('<b>&'), '&lt;b&gt;&amp;');
  eq(P.ansiToHtml('\x1b[31mopen'), '<span class="a-1">open</span>');
  eq(P.ansiToHtml('\x1b[mreset'), 'reset');
});

check('applyCR', () => {
  eq(P.applyCR('abc\rX'), 'Xbc');
  eq(P.applyCR('a\r\nb'), 'a\nb');
  eq(P.applyCR('10%\r20%\r100%\ndone'), '100%\ndone');
  eq(P.applyCR('no return'), 'no return');
});

const PANDAS = '<div>\n<style scoped>\n    .dataframe tbody tr th:only-of-type {\n        vertical-align: middle;\n    }\n</style>\n'
  + '<table border="1" class="dataframe">\n  <thead>\n    <tr style="text-align: right;">\n      <th></th>\n      <th>A</th>\n'
  + '    </tr>\n  </thead>\n  <tbody>\n    <tr>\n      <th rowspan="2" valign="top">x</th>\n      <td>1 &lt; 2 &amp;&nbsp;3</td>\n'
  + '    </tr>\n  </tbody>\n</table>\n<p>1 rows</p>\n</div>';

check('sanitizeTable keeps a plain table', () => {
  const t = P.sanitizeTable(PANDAS.replace('<p>1 rows</p>\n', ''));
  assert.ok(t.startsWith('<table>'), t);
  assert.ok(t.includes('<th rowspan="2">x</th>'), t);
  assert.ok(t.includes('<td>1 &lt; 2 &amp; 3</td>'), t);
  assert.ok(!/style|class|border|valign/.test(t), t);
});

check('sanitizeTable refuses other markup', () => {
  eq(P.sanitizeTable(PANDAS), null); // <p> is not a table element
  eq(P.sanitizeTable('<table><tr><td><script>x</script></td></tr></table>'), null);
  eq(P.sanitizeTable('<table><tr><td>a</td></tr></table><table><tr><td>b</td></tr></table>'), null);
  eq(P.sanitizeTable('<table><tr><td>a</td></table>'), null);
  eq(P.sanitizeTable('<img src=x onerror=alert(1)>'), null);
  eq(P.sanitizeTable('plain text'), null);
});

check('pickMime', () => {
  eq(P.pickMime({ 'image/png': 'AAA', 'text/plain': '<Figure>' }), 'image/png');
  eq(P.pickMime({ 'text/html': '<table><tr><td>1</td></tr></table>', 'text/plain': 'x' }), 'text/html');
  eq(P.pickMime({ 'text/html': '<div onclick=x>hi</div>', 'text/plain': 'x' }), 'text/plain');
  eq(P.pickMime({}), null);
  eq(P.pickMime(null), null);
});

check('renderOutput', () => {
  eq(P.renderOutput('stream', { name: 'stdout', text: 'a<b\n' }), '<pre class="o">a&lt;b\n</pre>');
  eq(P.renderOutput('stream', { name: 'stderr', text: 'warn' }), '<pre class="o stderr">warn</pre>');
  eq(P.renderOutput('error', { ename: 'NameError', evalue: 'x', traceback: ['\x1b[31mNameError\x1b[0m: x'] }),
    '<pre class="o err"><span class="a-1">NameError</span>: x</pre>');
  eq(P.renderOutput('error', { ename: 'E', evalue: 'v', traceback: [] }), '<pre class="o err">E: v</pre>');
  eq(P.renderOutput('result', { count: 3, data: { 'text/plain': '42' } }),
    '<div class="orow"><span class="pr po">Out [3]:</span><div class="ob"><pre class="o">42</pre></div></div>');
  const img = P.renderOutput('display', { data: { 'image/png': 'iVBOR"x', 'text/plain': '<Figure>' } });
  assert.ok(img.startsWith('<img class="fig" alt="셀이 그린 그림" src="data:image/png;base64,iVBOR&quot;x">'), img);
  const tbl = P.renderOutput('display', { data: { 'text/html': '<table><tr><td>1</td></tr></table>', 'text/plain': 'x' } });
  eq(tbl, '<div class="tbl df"><table><tr><td>1</td></tr></table></div>');
  eq(P.renderOutput('clear', {}), '');
});

check('inputLines', () => {
  eq(P.inputLines(''), []);
  eq(P.inputLines(undefined), []);
  eq(P.inputLines('a\nb\n'), ['a', 'b']);
  eq(P.inputLines('a\r\nb'), ['a', 'b']);
  eq(P.inputLines('\n'), ['']);
  eq(P.inputLines('x\n\n'), ['x', '']);
});

check('skipReason', () => {
  eq(P.skipReason('from urllib.request import urlopen\nurlopen("http://x")'), 'network');
  eq(P.skipReason('r = requests.get(url)'), 'network');
  eq(P.skipReason('print("urlopen")'), '');
});

// The worker's outbox, with a clock that the test sets.
const outboxOf = (() => {
  const context = { self: { postMessage() {}, addEventListener() {} }, performance, TextDecoder, WebAssembly };
  vm.createContext(context);
  vm.runInContext(fs.readFileSync(path.join(__dirname, 'nb', 'worker.js'), 'utf8') + '\nself.makeOutbox = makeOutbox;', context);
  return context.self.makeOutbox;
})();
function box() {
  const b = { sent: [], time: 0 };
  b.out = outboxOf((m) => b.sent.push({ ...m }), () => b.time);
  b.text = () => b.sent.filter((m) => m.type === 'stream').map((m) => m.text).join('');
  b.kinds = () => b.sent.map((m) => m.type).join(' ');
  return b;
}

check('outbox: a few prints go out at once and in order', () => {
  const b = box();
  b.out.open(1);
  b.out.stream('stdout', 'a\n');
  b.out.stream('stderr', 'e\n');
  b.out.rich('result', '{"data":{"text/plain":"1"}}');
  b.out.stream('stdout', 'b\n');
  b.out.close();
  eq(b.sent.map((m) => [m.id, m.type, m.name || '', m.text || '']), [[1, 'stream', 'stdout', 'a\n'], [1, 'stream', 'stderr', 'e\n'],
    [1, 'result', '', ''], [1, 'stream', 'stdout', 'b\n']]);
});

check('outbox: a flood is joined, cut at 200,000 characters and told once', () => {
  const b = box();
  b.out.open(1);
  for (let i = 0; i < 100000; i++) { b.out.stream('stdout', 'line ' + i + '\n'); b.time += 0.01; }
  b.out.close();
  eq(b.text().length, 200000);
  assert.ok(b.text().startsWith('line 0\nline 1\n'));
  assert.ok(b.sent.length < 1000, b.sent.length + ' messages');
  eq(b.sent.filter((m) => m.type === 'cut').length, 1);
  eq(b.sent[b.sent.length - 1].type, 'cut');
  b.out.open(2);
  b.out.stream('stdout', 'again');
  b.out.close();
  eq(b.sent[b.sent.length - 1], { type: 'stream', id: 2, name: 'stdout', text: 'again' });
});

check('outbox: held text goes out before a picture, an error and the end', () => {
  const b = box();
  b.out.open(1);
  for (let i = 0; i < 150; i++) b.out.stream('stdout', 'x');
  b.out.rich('error', '{}');
  eq(b.text().length, 150);
  eq(b.sent[b.sent.length - 1].type, 'error');
  for (let i = 0; i < 50; i++) b.out.stream('stdout', 'y');
  b.out.close();
  eq(b.text().length, 200);
});

check('outbox: at most 50 pictures; clear makes room again', () => {
  const b = box();
  b.out.open(1);
  for (let i = 0; i < 60; i++) { b.out.rich('display', '{"data":{"image/png":"AAAA"}}'); b.time += 100; }
  eq(b.sent.filter((m) => m.type === 'display').length, 50);
  eq(b.sent.filter((m) => m.type === 'cut').length, 1);
  b.out.rich('clear', '{"wait":false}');
  b.out.rich('display', '{"data":{"image/png":"AAAA"}}');
  eq(b.kinds().endsWith('cut clear display'), true);
});

check('outbox: a long value counts as text, an error always arrives', () => {
  const b = box();
  b.out.open(1);
  b.out.rich('result', '"' + 'x'.repeat(250000) + '"');
  b.out.rich('error', '{"ename":"E"}');
  eq(b.kinds(), 'cut error');
});

check('outbox: a package that did not arrive is told after what Pyodide wrote', () => {
  const b = box();
  b.out.open(1);
  for (let i = 0; i < 120; i++) b.out.stream('stderr', 'x');
  b.out.missing();
  eq(b.text().length, 120);
  eq(b.sent[b.sent.length - 1], { type: 'missing', id: 1 });
});

check('outbox: nothing is sent outside a run', () => {
  const b = box();
  b.out.stream('stdout', 'x');
  b.out.rich('display', '{}');
  eq(b.sent.length, 0);
});

if (process.argv[2] === '--compare') {
  // Called by test_notebooks.py: read {kind: [inputs]} as JSON on the given file, print the JS results as JSON.
  const cases = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
  const out = {
    ansi: cases.ansi.map((t) => P.ansiToHtml(t)),
    cr: cases.cr.map((t) => P.applyCR(t)),
    table: cases.table.map((t) => P.sanitizeTable(t)),
    skip: cases.skip.map((t) => P.skipReason(t))
  };
  fs.writeFileSync(process.argv[4], JSON.stringify(out));
}

console.log(process.exitCode ? 'SOME CHECKS FAILED' : `${count} checks; ALL CHECKS PASSED`);
