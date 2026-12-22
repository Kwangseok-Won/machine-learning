// Pure helpers of the notebook pages' runner: turning the kernel's messages into HTML, the answers for input(), the
// packages a cell needs. No DOM: test_notebooks.js loads this file in Node. The page inlines it before runner.js.
(function (root, factory) {
  var api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.NBPure = api;
})(this, function () {
  'use strict';

  var MAX_LIVE = 200000; // characters of live output kept per cell

  // Text content: &, < and > escaped, as the build's esc() does (SP/midterm/build.py), so the two give the same HTML.
  function esc(s) {
    return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  // An attribute value in double quotes.
  function escAttr(s) {
    return esc(s).replace(/"/g, '&quot;');
  }

  // Character references in the text of an HTML table, as Python's html.unescape reads them (the named ones that
  // pandas writes), with a no-break space read as a plain space.
  var NAMED = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ' };
  function decodeEntities(t) {
    return String(t).replace(/&(#[xX][0-9a-fA-F]+|#\d+|[A-Za-z]+);/g, function (all, n) {
      if (n.charAt(0) === '#') {
        var code = n.charAt(1) === 'x' || n.charAt(1) === 'X' ? parseInt(n.slice(2), 16) : parseInt(n.slice(1), 10);
        if (code === 0xa0) return ' ';
        return code > 0 && code < 0x110000 ? String.fromCodePoint(code) : all;
      }
      return Object.prototype.hasOwnProperty.call(NAMED, n) ? NAMED[n] : all;
    }).replace(/\u00a0/g, ' ');
  }

  // CSI sequences (colors, cursor moves) and OSC sequences; only SGR colors are kept by ansiToHtml.
  var ANSI = /\x1b\[([0-9;?]*)([A-Za-z])|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b[()][A-Za-z0-9]|\x1b[=>]/g;

  function stripAnsi(text) {
    return String(text).replace(ANSI, '');
  }

  // Bold and the eight foreground colors (normal and bright share a class), as Jupyter shows them in outputs.
  function ansiToHtml(text) {
    var out = '';
    var bold = false;
    var fg = -1;
    var open = false;
    var last = 0;
    var s = String(text);
    function flush(chunk) {
      if (!chunk) return;
      out += esc(chunk);
    }
    function reopen() {
      if (open) { out += '</span>'; open = false; }
      var cls = [];
      if (bold) cls.push('a-b');
      if (fg >= 0) cls.push('a-' + fg);
      if (cls.length) { out += '<span class="' + cls.join(' ') + '">'; open = true; }
    }
    ANSI.lastIndex = 0;
    var m;
    while ((m = ANSI.exec(s)) !== null) {
      flush(s.slice(last, m.index));
      last = ANSI.lastIndex;
      if (m[2] !== 'm') continue;
      var codes = m[1] === '' ? [0] : m[1].split(';').map(function (c) { return c === '' ? 0 : +c; });
      for (var i = 0; i < codes.length; i++) {
        var c = codes[i];
        if (c === 0) { bold = false; fg = -1; }
        else if (c === 1) bold = true;
        else if (c === 22) bold = false;
        else if (c >= 30 && c <= 37) fg = c - 30;
        else if (c >= 90 && c <= 97) fg = c - 90;
        else if (c === 39) fg = -1;
        else if (c === 38 || c === 48) i += codes[i + 1] === 5 ? 2 : codes[i + 1] === 2 ? 4 : 0;
      }
      reopen();
    }
    flush(s.slice(last));
    if (open) out += '</span>';
    return out;
  }

  // A carriage return without a newline sends the cursor back to the start of the line, as a terminal does.
  function applyCR(text) {
    return String(text).replace(/\r\n/g, '\n').split('\n').map(function (line) {
      if (line.indexOf('\r') < 0) return line;
      var cur = '';
      line.split('\r').forEach(function (part) { cur = part + cur.slice(part.length); });
      return cur;
    }).join('\n');
  }

  // Only a plain table (pandas' to_html) is shown as a table; any other HTML is shown as its text/plain form.
  var TABLE_TAGS = { table: 1, thead: 1, tbody: 1, tfoot: 1, tr: 1, th: 1, td: 1 };

  function sanitizeTable(html) {
    // (<!-{2} keeps the page's inline script free of a literal comment opener.)
    var s = String(html).replace(/<style[\s\S]*?<\/style>/gi, '').replace(/<!-{2}[\s\S]*?-{2}>/g, '');
    var re = /<(\/?)([A-Za-z][A-Za-z0-9]*)([^>]*)>|([^<]+)|(<)/g;
    var out = '';
    var stack = [];
    var tables = 0;
    var m;
    while ((m = re.exec(s)) !== null) {
      if (m[4] !== undefined || m[5] !== undefined) {
        var t = m[4] !== undefined ? m[4] : '<';
        if (stack.length) out += esc(decodeEntities(t));
        continue;
      }
      var tag = m[2].toLowerCase();
      if (tag === 'div' || tag === 'br') continue;
      if (!TABLE_TAGS[tag]) return null;
      if (m[1]) {
        if (stack[stack.length - 1] !== tag) return null;
        stack.pop();
        out += '</' + tag + '>';
      } else {
        if (tag === 'table') tables++;
        var attrs = '';
        var a;
        var are = /\b(rowspan|colspan)\s*=\s*"?(\d{1,3})"?/gi;
        while ((a = are.exec(m[3])) !== null) attrs += ' ' + a[1].toLowerCase() + '="' + a[2] + '"';
        stack.push(tag);
        out += '<' + tag + attrs + '>';
      }
    }
    if (stack.length || tables !== 1) return null;
    return out;
  }

  function pickMime(data) {
    if (!data) return null;
    if (data['image/png']) return 'image/png';
    if (data['text/html'] && sanitizeTable(data['text/html']) !== null) return 'text/html';
    if (data['text/plain'] !== undefined) return 'text/plain';
    return null;
  }

  // HTML for one message of the kernel. kind: stream, result, display, error. The image is a data: URL made here.
  function renderOutput(kind, msg) {
    if (kind === 'stream') {
      var cls = msg.name === 'stderr' ? 'o stderr' : 'o';
      return '<pre class="' + cls + '">' + ansiToHtml(applyCR(msg.text)) + '</pre>';
    }
    if (kind === 'error') {
      var tb = (msg.traceback && msg.traceback.length ? msg.traceback.join('\n') : msg.ename + ': ' + msg.evalue);
      return '<pre class="o err">' + ansiToHtml(tb) + '</pre>';
    }
    if (kind === 'result' || kind === 'display') {
      var data = msg.data || {};
      var mime = pickMime(data);
      var body = '';
      if (mime === 'image/png') {
        body = '<img class="fig" alt="셀이 그린 그림" src="data:image/png;base64,' + escAttr(data['image/png']) + '">';
      } else if (mime === 'text/html') {
        body = '<div class="tbl df">' + sanitizeTable(data['text/html']) + '</div>';
      } else if (mime === 'text/plain') {
        body = '<pre class="o">' + ansiToHtml(data['text/plain']) + '</pre>';
      }
      if (kind === 'result') {
        return '<div class="orow"><span class="pr po">Out [' + esc(msg.count) + ']:</span><div class="ob">' + body
          + '</div></div>';
      }
      return body;
    }
    return '';
  }

  // The answers for input(): one per line; the last line break of the box adds no empty answer.
  function inputLines(text) {
    var s = String(text || '').replace(/\r\n/g, '\n');
    if (s === '') return [];
    if (s.slice(-1) === '\n') s = s.slice(0, -1);
    return s.split('\n');
  }

  // Packages that Pyodide's import scan does not find: zoneinfo needs the time zone data.
  function extraPackages(code) {
    return /\bzoneinfo\b/.test(code) ? ['tzdata'] : [];
  }

  // Keep at most MAX_LIVE characters of a cell's live text; returns the text to add and whether it was cut.
  function capText(used, text, limit) {
    var max = limit === undefined ? MAX_LIVE : limit;
    if (used >= max) return { text: '', cut: true };
    if (used + text.length <= max) return { text: text, cut: false };
    return { text: text.slice(0, max - used), cut: true };
  }

  // A cell that the browser cannot run as the learner ran it: the reason shown instead of running it.
  function skipReason(code) {
    if (/\burlopen\(|\brequests\.get\(/.test(code)) return 'network';
    return '';
  }

  return {
    MAX_LIVE: MAX_LIVE, esc: esc, escAttr: escAttr, decodeEntities: decodeEntities, stripAnsi: stripAnsi,
    ansiToHtml: ansiToHtml, applyCR: applyCR, sanitizeTable: sanitizeTable, pickMime: pickMime,
    renderOutput: renderOutput, inputLines: inputLines, extraPackages: extraPackages, capText: capText,
    skipReason: skipReason
  };
});
