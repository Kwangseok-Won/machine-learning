// Tests of the notebook pages' pure helpers (nb/pure.js): node test_notebooks.js. Last line: ALL CHECKS PASSED.
// test_notebooks.py also compares these helpers with the build's Python versions on every saved output.
'use strict';
const assert = require('assert');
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

check('extraPackages', () => {
  eq(P.extraPackages('from zoneinfo import ZoneInfo'), ['tzdata']);
  eq(P.extraPackages('import datetime'), []);
});

check('capText', () => {
  eq(P.capText(0, 'abc', 5), { text: 'abc', cut: false });
  eq(P.capText(4, 'abc', 5), { text: 'a', cut: true });
  eq(P.capText(5, 'abc', 5), { text: '', cut: true });
  eq(P.capText(0, 'x').cut, false);
});

check('skipReason', () => {
  eq(P.skipReason('from urllib.request import urlopen\nurlopen("http://x")'), 'network');
  eq(P.skipReason('r = requests.get(url)'), 'network');
  eq(P.skipReason('print("urlopen")'), '');
});

if (process.argv[2] === '--compare') {
  // Called by test_notebooks.py: read {kind: [inputs]} as JSON on the given file, print the JS results as JSON.
  const fs = require('fs');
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
