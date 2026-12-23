// Shared parts of the hover checks: a static server over out/ (or the folder in OUT) and a browser started by Playwright.
// BROWSER_EXE names the Chromium. ENGINE=firefox or ENGINE=webkit takes another engine (engines.js); its program is
// in FIREFOX_EXE or WEBKIT_EXE, the libraries of a WebKit without an installation in WEBKIT_LIBS.
'use strict'
const http = require('http'), fs = require('fs'), path = require('path')
const PW = require('playwright')
const OUT = process.env.OUT || path.join(__dirname, '../out')
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.png': 'image/png', '.gif': 'image/gif', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.wasm': 'application/wasm' }
function serve(port, opts = {}) {
  const hits = []
  const server = http.createServer((req, res) => {
    let rel = decodeURIComponent(req.url.split('?')[0])
    if (opts.extra && opts.extra[rel] != null) { res.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }); res.end(opts.extra[rel]); return }
    if (rel.endsWith('/')) rel += 'index.html'
    const file = path.join(OUT, rel)
    hits.push(rel)
    const go = () => {
      if (!file.startsWith(OUT) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) { res.writeHead(404); res.end('no'); return }
      const read = fs.readFileSync(file), body = opts.map ? Buffer.from(opts.map(rel, read) || read) : read
      res.writeHead(200, { 'content-type': TYPES[path.extname(file)] || 'application/octet-stream', 'content-length': body.length, 'cache-control': 'no-cache' })
      res.end(body)
    }
    const wait = opts.delay ? opts.delay(rel) : 0
    wait ? setTimeout(go, wait) : go()
  })
  return new Promise((ok) => server.listen(port, '127.0.0.1', () => ok({ server, hits, url: `http://127.0.0.1:${port}/` })))
}
const ENGINE = process.env.ENGINE || 'chromium'
const launch = (args = []) => {
  if (ENGINE === 'firefox') return PW.firefox.launch({ executablePath: process.env.FIREFOX_EXE })
  if (ENGINE === 'webkit') return PW.webkit.launch({ executablePath: process.env.WEBKIT_EXE, env: { ...process.env, LD_LIBRARY_PATH: process.env.WEBKIT_LIBS || '' } })
  return PW.chromium.launch({
    executablePath: process.env.BROWSER_EXE,
    args: ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', ...args],
  })
}
// The module as served, with its inner parts reachable as SitePreview._t: candidate(), build(), state().
const inside = (code) => {
  const end = 'boot: boot, words: WORDS};', s = String(code)
  if (s.split(end).length !== 2) throw new Error('preview.js: its last lines changed; bring inside() in line')
  return s.replace(end, 'boot: boot, words: WORDS, _t: {candidate: candidate, build: build, linkText: linkText, state: function () { return {armed: armed, shown: shown, blocked: blocked}; }}};')
}
// The preview data of a site page (the folder '' is the main page), out of the file the module takes them from.
const packs = {}
const pageData = (folder) => {
  const f = require('../preview.js').dataFile(folder)
  packs[f] = packs[f] || JSON.parse(fs.readFileSync(path.join(OUT, f), 'utf8')).pages
  return packs[f][folder]
}
const dataFolders = () => fs.readdirSync(OUT).filter((f) => /^preview(-[a-z0-9]+)?\.json$/.test(f)).flatMap((f) => Object.keys(JSON.parse(fs.readFileSync(path.join(OUT, f), 'utf8')).pages))
// Every page and slide viewer of out/, as a path from its root.
const pagesOf = () => {
  const has = (d) => fs.existsSync(path.join(OUT, d, 'index.html')), names = (d) => fs.readdirSync(path.join(OUT, d)).sort()
  return ['', ...names('').filter(has), ...names('decks').map((d) => 'decks/' + d).filter(has)].map((d) => (d ? d + '/' : '') + 'index.html')
}
// The answers of the CDNs for a browser without TLS (Playwright's WebKit outside its container): fetched once with curl.
const cdn = async (page) => {
  const { execFileSync } = require('child_process'), dir = process.env.CDN_CACHE || path.join(require('os').tmpdir(), 'check-preview-cdn')
  fs.mkdirSync(dir, { recursive: true })
  await page.route(/^https:\/\//, async (r) => {
    const u = r.request().url(), f = path.join(dir, require('crypto').createHash('sha1').update(u).digest('hex'))
    if (!/jsdelivr|cdnjs|fonts\.g/.test(u)) return r.abort()
    try { if (!fs.existsSync(f + '.type')) fs.writeFileSync(f + '.type', execFileSync('curl', ['-sSfL', '-o', f, '-w', '%{content_type}', u])) } catch (e) { return r.abort() }
    return r.fulfill({ status: 200, headers: { 'content-type': fs.readFileSync(f + '.type', 'utf8'), 'access-control-allow-origin': '*' }, body: fs.readFileSync(f) })
  })
}
module.exports = { serve, launch, inside, pagesOf, pageData, dataFolders, cdn, ENGINE, OUT }
