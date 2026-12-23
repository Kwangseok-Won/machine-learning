// Every formula of the drawn decks set by MathJax in a browser (tex.js), at two widths: none may fail, stick out or lose its letters.
// usage: BROWSER_EXE=<browser> NODE_PATH=<folder with playwright> node check_tex.js <folder of the site, with decks/> <empty folder> [deck ...]
// Writes sheet-<n>.png (the letters beside the set formula, for an eye) and prints one line per deck; the last line is ALL CHECKS PASSED.
const { chromium } = require('playwright')
const fs = require('fs')
const path = require('path')

const [site, out, ...only] = process.argv.slice(2)
const decks = only.length
  ? only
  : fs.readdirSync(path.join(site, 'decks')).filter((d) => {
      const f = path.join(site, 'decks', d, 'index.html')
      return fs.existsSync(f) && fs.readFileSync(f, 'utf8').includes('data-tex=')
    })

;(async () => {
  const browser = await chromium.launch({ executablePath: process.env.BROWSER_EXE || undefined, args: ['--no-sandbox'] })
  let bad = 0
  const rows = []
  const jobs = decks.flatMap((deck) => [1280, 390].map((width) => [deck, width]))
  const work = async () => {
    for (let job; (job = jobs.shift()); ) {
      const [deck, width] = job
      const page = await browser.newPage({ viewport: { width, height: 900 }, deviceScaleFactor: 2 })
      const errors = []
      page.on('pageerror', (e) => errors.push(String(e)))
      await page.goto('file://' + path.resolve(site, 'decks', deck, 'index.html'))
      // Scroll through the deck by the formulas, so that every one comes near the screen.
      const total = await page.evaluate(async () => {
        const all = [...document.querySelectorAll('.rd [data-tex]')]
        for (const el of all) {
          el.scrollIntoView({ behavior: 'instant', block: 'center' })
          await new Promise((r) => requestAnimationFrame(() => setTimeout(r, 15)))
        }
        return all.length
      })
      await page.waitForFunction(() => window.MathJax && window.MathJax.startup && window.MathJax.startup.promise, null, { timeout: 60000 }).catch(() => {})
      await page.waitForTimeout(1500)
      const found = await page.evaluate(() =>
        [...document.querySelectorAll('.rd [data-tex]')].map((el) => {
          const m = el.querySelector('.tx-m svg')
          let block = el.tagName === 'P' ? el : el.parentNode
          while (!block.clientWidth && block.parentNode !== document.body) block = block.parentNode
          const box = block.getBoundingClientRect()
          const r = m && m.getBoundingClientRect()
          return {
            page: el.closest('.dk-slide').id,
            alone: el.tagName === 'P',
            tex: el.dataset.tex,
            letters: el.querySelector('.tx-p').innerHTML,
            svg: m && m.outerHTML,
            style: m && el.querySelector('.tx-m').style.fontSize,
            out: r ? Math.max(0, r.right - box.right, box.left - r.left) : 0,
            tiny: r ? r.width < 4 || r.height < 4 : false,
          }
        })
      )
      const over = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth)
      const unset = found.filter((f) => !f.svg)
      const wrong = found.filter((f) => f.out > 1 || f.tiny)
      const failed = (width === 1280 ? unset.length : 0) + wrong.length + errors.length + (over > 0 ? 1 : 0)
      bad += failed
      console.log(`${failed ? 'FAIL' : 'ok  '} ${deck} at ${width}: ${total} formulas, ${total - unset.length} set, ${unset.length} left as letters, ${found.filter((f) => f.style).length} made smaller, sideways ${over}`)
      for (const f of [...(width === 1280 ? unset : []), ...wrong].slice(0, 6)) console.log('     ', f.page, f.tex, f.out.toFixed(1))
      for (const e of errors.slice(0, 3)) console.log('     ', e)
      if (width === 1280) for (const f of found) if (f.svg && !rows.some((r) => r.tex === f.tex && r.letters === f.letters)) rows.push({ deck, ...f })
      await page.close()
    }
  }
  await Promise.all([work(), work(), work(), work()])
  rows.sort((a, b) => decks.indexOf(a.deck) - decks.indexOf(b.deck) || a.page.slice(1) - b.page.slice(1))
  fs.mkdirSync(out, { recursive: true })
  const page = await browser.newPage({ viewport: { width: 1500, height: 900 } })
  const size = 42
  for (let i = 0; i < rows.length; i += size) {
    const body = rows
      .slice(i, i + size)
      .map((r) => `<div class=r><i>${r.deck} ${r.page}</i><span>${r.letters}</span><b>${r.svg}</b></div>`)
      .join('')
    await page.setContent(`<meta charset=utf-8><style>body{margin:10px;font:15px sans-serif;columns:2}.r{display:grid;grid-template-columns:70px 1fr 1fr;gap:8px;align-items:center;border-bottom:1px solid #ccc;padding:4px 0;break-inside:avoid}i{font-size:10px;color:#666}b{font-weight:400;font-size:16px}svg{max-width:300px}</style>${body}`)
    await page.screenshot({ path: path.join(out, `sheet-${i / size}.png`), fullPage: true })
  }
  await browser.close()
  console.log(`${rows.length} different formulas on ${Math.ceil(rows.length / size)} sheets`)
  console.log(bad ? `${bad} checks failed` : 'ALL CHECKS PASSED')
  process.exit(bad ? 1 : 0)
})()
