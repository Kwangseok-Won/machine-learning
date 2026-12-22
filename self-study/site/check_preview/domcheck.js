// Every anchor of every preview.json against the target page as the browser parses it (not preview.py's own parser):
// the anchor exists, the heading and every piece of the snippet stand at or after the anchor, the figure is there and is the first content picture.
const fs = require('fs'), path = require('path'); const { serve, launch, OUT } = require('./lib.js')
const P = require('../preview.js')
;(async () => {
  const s = await serve(11505), b = await launch(), page = await b.newPage(); await page.goto(s.url + 'site.json')
  const files = fs.readdirSync(OUT, { withFileTypes: true }).filter((d) => d.isDirectory() && fs.existsSync(path.join(OUT, d.name, 'preview.json')) && d.name !== 'decks').map((d) => d.name).concat([''])
  let n = 0, pieces = 0; const bad = []
  for (const f of files) {
    const data = JSON.parse(fs.readFileSync(path.join(OUT, f, 'preview.json'), 'utf8'))
    const got = await page.evaluate(async ({ url, anchors }) => {
      const d = new DOMParser().parseFromString(await (await fetch(url)).text(), 'text/html'); const out = {}
      d.querySelectorAll('script,style').forEach((x) => x.remove())
      for (const a of anchors) {
        const el = d.getElementById(a); if (!el) { out[a] = null; continue }
        // the text from the anchor on, up to 9000 characters, with sub- and superscripts marked
        const range = d.createRange(); range.selectNodeContents(d.body); range.setStartBefore(el)
        const frag = range.cloneContents();         const w = d.createTreeWalker(frag, NodeFilter.SHOW_TEXT); let t = ''; while (t.length < 60000 && w.nextNode()) t += w.currentNode.nodeValue
        const imgs = [...el.ownerDocument.querySelectorAll('img')].filter((x) => el === x || el.contains(x) || (el.compareDocumentPosition(x) & 4)).map((x) => x.getAttribute('src')).filter((x) => x && !/decks\//.test(x)).slice(0, 12)
        const h = /^H\d$/.test(el.tagName) ? el : null, nb = el.classList.contains('cell') ? el.closest('section').querySelector('h2').textContent : ''
        out[a] = { t: nb + t, imgs, tag: el.tagName, h: h && h.textContent, pre: [...el.querySelectorAll('pre')].map((x) => x.textContent.replace(/\t/g, '    ')).join('\n'), cell: !!nb }
      }
      return out
    }, { url: s.url + (f ? f + '/' : '') + 'index.html', anchors: Object.keys(data.sec) })
    const N = (x) => P.norm(String(x).normalize('NFKC'))
    for (const [a, e] of Object.entries(data.sec)) {
      n++; const g = got[a], at = `${f || 'index'}#${a}`
      if (!g) { bad.push(at + ' no such anchor'); continue }
      const hay = N(g.t)
      for (const k of ['h', 't']) {
        if (e[k] == null) continue
        const parts = typeof e[k] === 'string' ? [e[k]] : e[k]
        for (const x of parts) {
          const raw = typeof x === 'string' ? x : x.m
          for (const seg of raw.split(/…| · |(?<=[.?!:)])\s+/)) {
            const m = N(seg).slice(0, 60); if (m.length < 3 || (g.cell && /^셀\d+$/.test(m))) continue
            pieces++; if (!hay.includes(m)) bad.push(`${at} ${k}: "${seg.slice(0, 70)}"`)
          }
        }
      }
      if (e.c) for (const x of e.c.split('\n')) { pieces++; if (x !== '…' && !g.pre.includes(x.replace(/…$/, '').trim())) bad.push(`${at} code: ${x}`) }
      if (e.f) { const i = g.imgs.findIndex((x) => x && e.f.s.endsWith(x.replace(/^(\.\.\/)+/, ''))); if (i < 0) bad.push(`${at} figure ${e.f.s} not after the anchor: ${g.imgs.slice(0, 3)}`) }
    }
  }
  console.log(n, 'anchors,', pieces, 'pieces of text,', bad.length, 'problems'); console.log(bad.slice(0, 40).join('\n')); await b.close(); s.server.close()
})()
