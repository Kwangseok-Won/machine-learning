// Shared parts of the hover checks: a static server over the mirror's out/ and a Chromium started by Playwright.
'use strict'
const http = require('http'), fs = require('fs'), path = require('path')
const { chromium } = require('playwright')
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
      const body = fs.readFileSync(file)
      res.writeHead(200, { 'content-type': TYPES[path.extname(file)] || 'application/octet-stream', 'content-length': body.length, 'cache-control': 'no-cache' })
      res.end(body)
    }
    const wait = opts.delay ? opts.delay(rel) : 0
    wait ? setTimeout(go, wait) : go()
  })
  return new Promise((ok) => server.listen(port, '127.0.0.1', () => ok({ server, hits, url: `http://127.0.0.1:${port}/` })))
}
const launch = (args = []) => chromium.launch({
  executablePath: process.env.BROWSER_EXE,
  args: ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', ...args],
})
module.exports = { serve, launch, OUT }
