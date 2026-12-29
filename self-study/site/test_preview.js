// The pure parts of the hover previews (preview.js): which kind a link is, how a snippet is cut, and the helpers
// for slides and pictures. Run: node test_preview.js (last line ALL CHECKS PASSED, else it exits non-zero).
'use strict';
const fs = require('fs');
const path = require('path');
const P = require('./preview.js');

let n = 0;
const fails = [];
function ok(cond, what) {
  n += 1;
  if (!cond) fails.push(what);
}
function same(a, b, what) {
  ok(JSON.stringify(a) === JSON.stringify(b), `${what}: got ${JSON.stringify(a)}, wanted ${JSON.stringify(b)}`);
}

// ---------------------------------------------------------------- classify
const ROOT = 'https://abc.frame.example.com/site/';
const FOLDERS = ['', 'ch13', 'hbkb', 'midterm1'];
const kinds = [
  ['ch13/index.html#s16', {kind: 'section', folder: 'ch13', anchor: 's16'}],
  ['ch13/', {kind: 'page', folder: 'ch13'}],
  ['ch13/index.html', {kind: 'page', folder: 'ch13'}],
  ['', {kind: 'page', folder: ''}],
  ['index.html#d-12-11', {kind: 'section', folder: '', anchor: 'd-12-11'}],
  ['index.html#deck-est', {kind: 'deck', deck: 'est', card: true}],
  ['decks/est/index.html#p12', {kind: 'slide', deck: 'est', page: 12}],
  ['decks/est/index.html', {kind: 'deck', deck: 'est'}],
  ['decks/est/', {kind: 'deck', deck: 'est'}],
  ['decks/est/index.html#top', {kind: 'deck', deck: 'est'}],
  ['decks/est/index.html#p0', {kind: 'deck', deck: 'est'}],
  ['hbkb/index.html#%EC%9A%A9%EC%96%B4', {kind: 'section', folder: 'hbkb', anchor: '용어'}],
  ['decks/est/t01.webp', null],
  ['ch13/img/inflate.png', null],
  ['lab/04-mujoco/index.html', null],
  ['ch99/index.html#a', null],
  ['editor.js', null],
];
for (const [rel, want] of kinds) same(P.classify(ROOT + rel, ROOT, FOLDERS), want, `classify ${rel || '(root)'}`);
same(P.classify('https://abc.frame.example.com/other/x.html', ROOT, FOLDERS), null, 'classify: same host, outside the site root');
same(P.classify('mailto:someone@example.com', ROOT, FOLDERS), null, 'classify: mail');
same(P.classify('javascript:void(0)', ROOT, FOLDERS), null, 'classify: script');
same(P.classify('not a url', ROOT, FOLDERS), null, 'classify: no address');
const outs = [
  ['https://en.wikipedia.org/wiki/Odometry#History', 'https://en.wikipedia.org/wiki/Odometry', '/wiki/Odometry'],
  ['https://wimblerobotics.github.io/foundations/urdf-fundamentals/', 'https://wimblerobotics.github.io/foundations/urdf-fundamentals',
    '/foundations/urdf-fundamentals/'],
  ['https://wimblerobotics.github.io/', 'https://wimblerobotics.github.io/', '/'],
  ['http://localhost:8000/day2/kinematics.html?x=1', 'http://localhost:8000/day2/kinematics.html?x=1', '/day2/kinematics.html?x=1'],
  ['https://bigdata.dongguk.ac.kr/lectures/med_stat/_book/%EB%A1%9C%EC%A7%80%EC%8A%A4%ED%8B%B1-%ED%9A%8C%EA%B7%80%EB%AA%A8%ED%98%95.html',
    'https://bigdata.dongguk.ac.kr/lectures/med_stat/_book/로지스틱-회귀모형.html', '/lectures/med_stat/_book/로지스틱-회귀모형.html'],
  ['https://EN.Wikipedia.org/wiki/Heuristic', 'https://en.wikipedia.org/wiki/Heuristic', '/wiki/Heuristic'],
];
for (const [href, key, shown] of outs) {
  const c = P.classify(href, ROOT, FOLDERS);
  ok(c && c.kind === 'out' && c.key === key && c.path === shown, `classify out ${href}: ${JSON.stringify(c)}`);
}
// test_site.py expects the same keys (these and the ones above) from preview.out_key: the two sides must agree.
same(P.outKey(new URL('https://wimblerobotics.github.io/navigation/nav2-basics/#x')), 'https://wimblerobotics.github.io/navigation/nav2-basics',
  'outKey: fragment and trailing slash');

// ---------------------------------------------------------------- cut
const plain = (parts) => P.plainOf(parts);
same(P.cut('짧은 글입니다.', 100), ['짧은 글입니다.'], 'cut: short text unchanged');
same(P.cut(null, 10), [], 'cut: nothing');
same(P.cut('출력입니다(원고와 같음. 2026년에 돌림). 다음 문장은 조금 더 길게 이어집니다.', 34), ['출력입니다(원고와 같음. 2026년에 돌림).'], 'cut: no end inside an open bracket');
const korean = '첫 문장입니다. 둘째 문장은 조금 더 깁니다. 셋째 문장은 여기서 끝나지 않고 길게 이어집니다 그리고 더 이어집니다.';
same(P.cut(korean, 40), ['첫 문장입니다. 둘째 문장은 조금 더 깁니다.'], 'cut: whole sentences');
const words = '띄어쓰기는 있지만 마침표가 없는 아주 긴 한 줄의 글이 여기에 길게 길게 이어지고 또 이어집니다';
const w = P.cut(words, 30);
ok(w[w.length - 1] === '…' && plain(w).length <= 31 && words.startsWith(plain(w).slice(0, -1)) && !/\s…$/.test(plain(w)),
  `cut: at a space with an ellipsis: ${JSON.stringify(w)}`);
same(P.cut('값은 0.5와 1.25이고 다음 값은 2.75이며 그 다음 값은 3.5입니다 그리고 끝', 30).slice(-1), ['…'],
  'cut: a decimal point is not a sentence end');
const formula = ['합은 ', {m: '\\alpha_1 + \\alpha_2 + \\alpha_3', p: 'α₁ + α₂ + α₃'}, ' 이고 그 뒤로 더 긴 설명이 이어집니다.'];
const f1 = P.cut(formula, 8);
ok(f1.every((x) => typeof x === 'string') && plain(f1) === '합은…', `cut: a formula is never split: ${JSON.stringify(f1)}`);
const f2 = P.cut(formula, 22);
ok(f2.some((x) => typeof x === 'object' && x.m.includes('alpha_3')) && plain(f2).length <= 23, `cut: a whole formula kept: ${JSON.stringify(f2)}`);
const twoSentences = ['식 ', {m: 'x^2', p: 'x²'}, '을 씁니다. 그다음 문장은 아주 길어서 한도를 넘깁니다 넘깁니다 넘깁니다.'];
same(P.cut(twoSentences, 20), ['식 ', {m: 'x^2', p: 'x²'}, '을 씁니다.'], 'cut: a sentence after a formula');
same(P.cut(twoSentences, 30).slice(-1), ['…'], 'cut: a sentence shorter than 40 percent of the limit is not enough');
const initials = 'Kevin M. Lynch and Frank C. Park wrote the book. It has videos for every section of it.';
same(P.cut(initials, 60), ['Kevin M. Lynch and Frank C. Park wrote the book.'], 'cut: an initial does not end a sentence');
same(P.cut('See Fig. 3 and the text e.g. this one. And then a second sentence follows here.', 50),
  ['See Fig. 3 and the text e.g. this one.'], 'cut: an abbreviation does not end a sentence');
same(P.cut('Kevin M. Lynch and Frank C. Park and many more people wrote it', 30).slice(-1), ['…'],
  'cut: no sentence end, only initials: an ellipsis');
for (const limit of [10, 25, 60, 120]) {
  const r = P.cut(korean + ' ' + korean, limit);
  ok(plain(r).length <= limit + 1, `cut: at most the limit (${limit}) plus the ellipsis`);
}

// ---------------------------------------------------------------- names, sessions, thumbnails, pictures
ok(P.norm('ROS 2') === P.norm('ros2') && P.norm('13장 경로 계획:') === P.norm('13장  경로 계획'), 'norm: case, spaces, punctuation');
ok(P.norm('5장 ROS 2') !== P.norm('5장 ROS 2 기초'), 'norm: different titles stay different');
const ss = [[4, 6, '카메라 모델'], [30, 7, '보정']];
same(P.sessionOf(ss, 3), null, 'sessionOf: a cover page');
same(P.sessionOf(ss, 4), [4, 6, '카메라 모델'], 'sessionOf: first page of a session');
same(P.sessionOf(ss, 29), [4, 6, '카메라 모델'], 'sessionOf: last page of a session');
same(P.sessionOf(ss, 86), [30, 7, '보정'], 'sessionOf: the last session runs to the end');
same(P.sessionOf(undefined, 5), null, 'sessionOf: a deck without sessions');
const deck = {th: [{f: 't01.webp', a: 1, z: 86, c: 8, w: 240, h: 135, W: 1920, H: 1485}]};
same(P.thumbOf(deck, 1), {f: 't01.webp', x: 0, y: 0, w: 240, h: 135, W: 1920, H: 1485}, 'thumbOf: first slide');
same(P.thumbOf(deck, 86), {f: 't01.webp', x: 1200, y: 1350, w: 240, h: 135, W: 1920, H: 1485}, 'thumbOf: page 86');
same(P.thumbOf(deck, 87), null, 'thumbOf: past the last slide');
same(P.thumbOf({}, 1), null, 'thumbOf: a text-only deck');
same(P.fitBox(1600, 900, 334, 120), {w: 213, h: 120}, 'fitBox: height-bound');
same(P.fitBox(200, 100, 334, 120), {w: 200, h: 100}, 'fitBox: never larger');
const big = P.pictureBox(1600, 900, 680, 382.5, 1280, 800, 66);
ok(big && big.w >= 680 * 1.25 && big.w <= 1280 - 30 && big.h <= 800 - 30 - 66, `pictureBox: a reduced figure grows: ${JSON.stringify(big)}`);
same(P.pictureBox(1600, 900, 1200, 675, 1280, 800, 66), null, 'pictureBox: nothing when it would not grow enough');
same(P.pictureBox(1920, 1485, 152, 86, 1280, 800, 0), null, 'pictureBox: a sprite cell (other shape) gets nothing');
same(P.pictureBox(1600, 900, 370, 208, 400, 800, 66), null, 'pictureBox: nothing at 400 px');
same(P.pictureBox(0, 0, 10, 10, 1280, 800, 0), null, 'pictureBox: a picture not loaded');

// ---------------------------------------------------------------- the data file of a page
// test_site.py expects the same names from preview.data_path: the two sides must agree.
for (const [folder, file] of [['', 'preview.json'], ['ch9', 'preview-ch.json'], ['ch13', 'preview-ch1.json'], ['day2', 'preview-day.json'],
  ['midterm', 'preview-midterm.json'], ['midterm5', 'preview-midterm.json'], ['hbkb', 'preview-hbkb.json'],
  ['ch24', 'preview-ch2.json'], ['parts', 'preview-etc.json'], ['pyreview', 'preview-etc.json'],
  ['slamdeep', 'preview-etc.json'], ['wiki', 'preview-etc.json'], ['dwa', 'preview-etc.json']]) {
  same(P.dataFile(folder), file, `dataFile ${folder || '(the main page)'}`);
}

// ---------------------------------------------------------------- the file itself
const src = fs.readFileSync(path.join(__dirname, 'preview.js'), 'utf8');
ok((src.match(/\/\*WORDS\*\/\{\}/g) || []).length === 1, 'preview.js: one WORDS slot for preview.py');
// the pages that share preview-etc.json: the same list in both files
const shared = (text, open, close) => (text.split('SHARED = ' + open)[1] || '').split(close)[0].match(/[a-z]+/g) || [];
same(shared(src, '[', ']').join(), shared(fs.readFileSync(path.join(__dirname, 'preview.py'), 'utf8'), '(', ')').join(), 'SHARED in preview.js and preview.py');
ok(shared(src, '[', ']').length > 5, 'SHARED: a list of pages');
ok(!/[가-힣]/.test(src), 'preview.js: Korean words belong in preview.py WORDS');
ok(!/decks\/[A-Za-z0-9_-]+\/(?:index\.html|[st]\d+\.webp)/.test(src), 'preview.js: no literal path into a deck (test_decks.py DECK_PATH)');
ok(/@floating-ui\/core@1\.8\.0\/dist\/floating-ui\.core\.umd\.min\.js/.test(src) && /@floating-ui\/dom@1\.8\.0\//.test(src),
  'preview.js: Floating UI pinned to 1.8.0');

if (fails.length) {
  console.log(fails.join('\n'));
  console.log(`${fails.length} of ${n} checks failed`);
  process.exit(1);
}
console.log(`${n} checks`);
console.log('ALL CHECKS PASSED');
