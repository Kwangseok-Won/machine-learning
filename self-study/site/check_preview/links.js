// Every link and picture of every page and viewer, also the ones that scripts add, through the module's own functions: how many have a
// preview, why the others have none, and what each preview holds.   node links.js [<out.json>] [--pages=ch5,decks/est]
'use strict'
const fs = require('fs'), path = require('path')
const { serve, launch, inside, pagesOf, OUT } = require('./lib.js')
const dest = process.argv[2] && !process.argv[2].startsWith('--') ? process.argv[2] : null, only = (process.argv.find((a) => a.startsWith('--pages=')) || '').slice(8).split(',').filter(Boolean)
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
;(async () => {
  const s = await serve(+(process.env.PORT || 11500)), b = await launch(), all = [], logs = [], mod = inside(fs.readFileSync(path.join(OUT, 'preview.js'), 'utf8'))
  const queue = pagesOf().filter((p) => !only.length || only.includes(p.replace(/\/?index\.html$/, '') || 'index'))
  await Promise.all(Array.from({ length: 8 }, async () => { while (queue.length) {
    const rel = queue.shift(), p = await (await b.newContext({ viewport: { width: 1280, height: 800 } })).newPage(); p.on('pageerror', (e) => logs.push(rel + ' ' + e))
    await p.goto(s.url + rel, { waitUntil: 'load', timeout: 120000 }); await sleep(2500)
    await p.evaluate(async () => { for (let y = 0; y < document.documentElement.scrollHeight; y += innerHeight) { scrollTo({ top: y, behavior: 'instant' }); await new Promise((r) => setTimeout(r, 15)) } }); await sleep(1200)   // lazy parts
    const cfg = JSON.parse(/var cfg = (\{[^\n]*\});/.exec(fs.readFileSync(path.join(OUT, rel), 'utf8'))[1]); await p.addScriptTag({ content: mod })
    all.push(...await p.evaluate(async ({ cfg, rel }) => {
      cfg.root = document.getElementById('site-nav').getAttribute('data-site-root') || ''; SitePreview.boot(cfg, null); const T = SitePreview._t, root = new URL(cfg.root || './', location.href).href, rows = [], data = {}
      for (const e of document.querySelectorAll('a[href], img')) {
        const link = e.tagName === 'A', c = link ? SitePreview.classify(e.href, root, cfg.folders) : null, row = { page: rel, to: e.getAttribute(link ? 'href' : 'src'), text: (link ? T.linkText(e) : e.alt || '').replace(/\s+/g, ' ').slice(0, 120), kind: link ? (c ? c.kind : 'other') : 'picture' }; rows.push(row)
        if (T.candidate(e) !== e) { row.why = T.candidate(e) ? 'a picture inside a link' : 'a place without previews'; continue }
        let got = null; try { got = await T.build(e) } catch (x) { row.why = 'ERROR ' + x; continue }
        if (got && got.nodes.length) { row.shows = got.nodes.map((k) => k.textContent || (k.querySelector('img') || k).src.replace(root, '')).join(' | '); continue }
        if (c && c.kind === 'section') { const f = (c.folder ? c.folder + '/' : '') + 'preview.json'; data[f] = data[f] || await (await fetch(root + f)).json(); row.why = data[f].sec[c.anchor] ? 'its words are the title' : /^(code-|toc|site-)/.test(c.anchor) ? 'a code block or the kit\'s own anchor' : 'no entry' } else row.why = 'nothing to add'
      }
      return rows
    }, { cfg, rel })); await p.context().close()
  } })); await b.close(); s.server.close()
  const count = {}; for (const r of all) { const k = r.shows ? r.kind + ': preview' : r.kind + ': ' + r.why; count[k] = (count[k] || 0) + 1 }
  for (const [k, n] of Object.entries(count).sort((x, y) => y[1] - x[1])) console.log(String(n).padStart(6), k)
  const none = {}; for (const r of all) if (r.why === 'no entry') (none[r.to] = none[r.to] || new Set()).add(r.page.replace('/index.html', ''))
  console.log('section links without an entry (every link to them carries their name, or a script fills the box):'); for (const [k, v] of Object.entries(none)) console.log('   ', k, 'from', [...v].join(', '))
  const bad = all.filter((r) => /^ERROR/.test(r.why || '')).map((r) => r.page + ' ' + r.to + ' ' + r.why).concat(logs); bad.slice(0, 20).forEach((x) => console.log(x))
  if (dest) fs.writeFileSync(dest, JSON.stringify(all)); console.log(`${all.length} links and pictures, ${all.filter((r) => r.shows).length} with a preview, ${bad.length} errors`); process.exit(bad.length ? 1 : 0)
})()
