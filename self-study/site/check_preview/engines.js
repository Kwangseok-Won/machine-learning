// More of what the previews do and do not do, for every engine: ENGINE=firefox node engines.js [name,name]   (last line OK or the failures)
// A selection or a slider pulled across a link, a focused link that leaves the window or the page, a slow or broken net, a link that
// gets another address, print, zoom, contrast, a click on a link inside the page, the bar that loads nothing.
'use strict'
const { serve, launch, cdn, ENGINE } = require('./lib.js')
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
const only = process.argv[2] ? process.argv[2].split(',') : null, PORT = +(process.env.PORT || 11530), LINK = 'aside.salso a.salso-a'
const fails = []; let n = 0
const ok = (c, m, x) => { n++; if (!c) fails.push(m + (x === undefined ? '' : ' ' + JSON.stringify(x))); console.log((c ? 'ok   ' : 'FAIL ') + m) }
const state = (p) => p.evaluate(() => { const s = document.querySelector('.spv.spv-on'), r = s && s.getBoundingClientRect(); return { n: document.querySelectorAll('.spv').length, on: !!s, text: s ? s.textContent.slice(0, 90) : '', r: r && { x: r.x, y: r.y, w: r.width, h: r.height } } })
const until = async (p, want, ms) => { const t = Date.now(); while (Date.now() - t < ms) { if ((await state(p)).on === want) return true; await sleep(20) } return false }
// a point of the i-th visible match, brought to the height `at` of the window once the page has come to rest
const spot = (p, sel, i = 0, at = 0.5) => p.evaluate(async ([sel, i, at]) => {
  const e = [...document.querySelectorAll(sel)].filter((x) => x.getClientRects().length)[i]; let last = null, same = 0
  for (let k = 0; k < 80 && same < 6; k++) { const r = e.getClientRects()[0], want = innerHeight * at; if (k === 0 || Math.abs(r.top - want) > innerHeight * 0.3) scrollBy({ top: r.top - want, behavior: 'instant' }); await new Promise((z) => setTimeout(z, 80)); const y = e.getClientRects()[0].top; same = last !== null && Math.abs(y - last) < 0.5 ? same + 1 : 0; last = y }
  const r = e.getClientRects()[0], f = [0.5, 0.25, 0.75, 0.1, 0.9].find((f) => { const t = document.elementFromPoint(r.x + r.width * f, r.y + r.height / 2); return t && (t === e || e.contains(t)) }) || 0.5
  return { x: r.x + r.width * f, y: r.y + r.height / 2, bottom: r.bottom, href: e.href }
}, [sel, i, at])
const rest = async (p, r) => { await p.mouse.move(r.x - 5, r.y); await p.mouse.move(r.x, r.y) }
const away = (p) => p.mouse.move(2, 2)
const add = (p, html) => p.evaluate((html) => { const d = document.createElement('div'); d.id = 'added'; d.style.cssText = 'position:fixed;left:40px;top:300px;z-index:9;background:#fff;padding:20px;width:700px'; d.innerHTML = html; document.body.appendChild(d) }, html)
const SLIDE = '../decks/est/index.html#p24'
const tests = {
  async select(open) {
    const p = await open('ch5/index.html'), a = await spot(p, LINK); await rest(p, a); await until(p, true, 4000); await away(p); await sleep(200)
    // the nearest words outside a link: the selection starts there
    const s = await p.evaluate(([y]) => { const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), c = []; let t; while ((t = w.nextNode())) { if (t.nodeValue.trim().length < 20 || t.parentElement.closest('a,button,summary,nav')) continue; const g = document.createRange(); g.selectNodeContents(t); const r = g.getClientRects()[0]; if (r && r.top > 60 && r.bottom < innerHeight - 20) c.push([Math.abs(r.top - y), r.x + 12, r.y + r.height / 2]) } c.sort((x, z) => x[0] - z[0]); return { x: c[0][1], y: c[0][2] } }, [a.y])
    await p.mouse.move(s.x, s.y); await p.mouse.down(); await p.mouse.move(a.x - 10, a.y, { steps: 6 }); await p.mouse.move(a.x, a.y); const on = await until(p, true, 1200)
    ok(await p.evaluate(() => String(getSelection()).length > 0), 'text is selected'); ok(!on, 'no preview while text is being selected across a link'); await p.mouse.up(); ok(!(await until(p, true, 700)), 'none when the button goes up over the link'); await away(p); await rest(p, a); ok(await until(p, true, 1500), 'the link has its preview afterwards')
  },
  async slider(open) {
    const p = await open('ch5/index.html'); await add(p, `<input type="range" id="rg" style="width:300px"> <a id="al" href="${SLIDE}">a slide</a>`); const l = await spot(p, '#al'); await rest(p, l); await until(p, true, 4000); await away(p); await sleep(150)
    const g = await p.evaluate(() => { const r = document.getElementById('rg').getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 } }); await p.mouse.move(g.x, g.y); await p.mouse.down(); await p.mouse.move(l.x, l.y, { steps: 8 }); ok(!(await until(p, true, 900)), 'no preview while a slider is pulled over a link'); await p.mouse.up()
  },
  async focus(open) {
    const p = await open('ch5/index.html'); await spot(p, LINK); await p.evaluate((s) => { const e = [...document.querySelectorAll(s)].find((x) => x.getClientRects().length), f = [...document.querySelectorAll('a[href],button,summary,input,[tabindex="0"]')].filter((x) => x.getClientRects().length); f[f.indexOf(e) - 1].focus({ preventScroll: true }) }, LINK)
    await p.keyboard.press('Tab'); ok(await until(p, true, 4000), 'keyboard focus shows the preview'); const by = (d) => p.evaluate((d) => { scrollBy({ top: d, behavior: 'instant' }); const r = document.activeElement.getBoundingClientRect(); return { t: r.top, b: r.bottom } }, d)
    const l = await by(120); await sleep(300); const s = await state(p); ok(s.on && (Math.abs(s.r.y - l.b - 8) < 2 || Math.abs(l.t - s.r.y - s.r.h - 8) < 2), 'it follows its link on a scroll', [s, l])
    for (const d of [420, 40, 1500]) { const q = await by(d); await sleep(350); ok(q.b > 0 || !(await state(p)).on, 'no preview without its link in the window') }
    await by(-1960); ok(await until(p, true, 800), 'back with its link'); await add(p, `<button id="fb">b</button> <a id="al" href="${SLIDE}">a slide</a>`); await p.focus('#fb'); await p.keyboard.press('Tab'); ok(await until(p, true, 2500), 'a link that a script added shows its preview on focus'); await p.evaluate(() => document.getElementById('added').remove()); ok(await until(p, false, 800), 'it goes with the link that a script removes')
  },
  async tabs(open) {
    const p = await open('hbkb/index.html'); await p.evaluate(() => { const f = [...document.querySelectorAll('main a[href]')].filter((x) => x.getClientRects().length); f[30].focus({ preventScroll: true }) }); let most = 0; for (let i = 0; i < 25; i++) { await p.keyboard.press('Tab'); await sleep(45); most = Math.max(most, (await state(p)).n) }
    // both places in one look, once the page has stopped scrolling to the link
    await sleep(700); const l = await p.evaluate(async () => { for (let y = -1, k = 0; k < 8; k = scrollY === y ? k + 1 : 0) { y = scrollY; await new Promise((z) => setTimeout(z, 50)) } const r = document.activeElement.getBoundingClientRect(), q = document.querySelector('.spv.spv-on'), b = q && q.getBoundingClientRect(); return { gap: b && Math.min(Math.abs(b.top - r.bottom), Math.abs(r.top - b.bottom)), n: document.querySelectorAll('.spv').length, titles: document.querySelectorAll('[data-spv-title]').length } })
    ok(most <= 1 && l.n <= 1, 'Tab through many links: never two previews', most); ok(l.gap === null || Math.abs(l.gap - 8) < 2, 'and it stands at the link with the focus', l); ok(l.titles <= 1, 'at most one title is put away')
  },
  async inpage(open) {
    const p = await open('ch13/index.html'), a = await spot(p, 'p a[href^="#"]:not([href^="#code"]):not(.snav-anchor), li a[href^="#s"]:not(.snav-anchor)', 6); await rest(p, a); await until(p, true, 4000); await p.mouse.click(a.x, a.y); await sleep(150); ok(!(await state(p)).on, 'a click on a link inside the page ends the preview'); await sleep(3500)
    const q = await p.evaluate((id) => { const e = document.getElementById(decodeURIComponent(id)); return e.getBoundingClientRect().top - (parseFloat(getComputedStyle(e).scrollMarginTop) || 0) - (parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0) }, a.href.split('#')[1]); ok(Math.abs(q) <= 3, 'the page stands at the section', q); ok(!(await state(p)).on, 'nothing for what came under the still pointer')
  },
  async window(open) {
    const p = await open('ch5/index.html'), a = await spot(p, LINK); await rest(p, a); await until(p, true, 4000); await p.setViewportSize({ width: 700, height: 600 }); await sleep(500); let s = await state(p); ok(!s.on || (s.r.x >= 7 && s.r.x + s.r.w <= 693 && s.r.y >= 7 && s.r.y + s.r.h <= 593), 'a smaller window: gone or inside it', s)
    for (const [w, h, k] of [[640, 400, 2], [320, 200, 4]]) { const q = await open('ch5/index.html', { viewport: { width: w, height: h }, deviceScaleFactor: k }), b = await spot(q, LINK); await rest(q, b); const on = await until(q, true, 3000); s = await state(q); ok(!on || (s.r.x >= 5 && s.r.y >= 5 && s.r.x + s.r.w <= w - 5 && s.r.y + s.r.h <= h - 5), `zoom ${k * 100} percent: inside the window`, s) }
  },
  async slow(open) {
    const p = await open('ch5/index.html', { delay: (r) => (/preview\.js$/.test(r) ? 1800 : 0) }), b = await spot(p, LINK, 1), a = await p.evaluate((s) => { const r = [...document.querySelectorAll(s)].filter((x) => x.getClientRects().length)[0].getClientRects()[0]; return { x: r.x + 20, y: r.y + r.height / 2 } }, LINK); await rest(p, a); await sleep(400); await rest(p, b); const on = await until(p, true, 5000); await sleep(150); const s = await state(p); ok(on && Math.abs(s.r.y - b.bottom - 8) < 2, 'the module comes late: the preview of the link the pointer rests on now', [s, b])
    const q = await open('ch5/index.html', { delay: (r) => (/preview(-\w+)?\.json$/.test(r) ? 1500 : 0) }), c = await spot(q, LINK); await rest(q, c); await sleep(700); await away(q); ok(!(await until(q, true, 2500)), 'the data come late: nothing once the pointer has left'); await rest(q, c); ok(await until(q, true, 1500), 'and the preview on the next rest')
  },
  async broken(open) {
    for (const [what, file] of [['the data', /preview(-\w+)?\.json$/], ['Floating UI', /floating-ui/]]) { let cut = true; const p = await open('ch5/index.html', { route: (p) => p.route(file, (r) => (cut ? r.abort() : r.fallback())) }), a = await spot(p, LINK); await rest(p, a); ok(!(await until(p, true, 1500)), `without ${what}: no preview`); ok(!p.errors.length, 'and no script error', p.errors); cut = false; await away(p); await rest(p, a); ok(await until(p, true, 3000), `${what} can be loaded again: the preview shows`) }
  },
  async address(open) {
    const p = await open('ch5/index.html'); await add(p, '<a id="al" href="../ch5/index.html">this page</a>'); await rest(p, await spot(p, '#al')); ok(!(await until(p, true, 1500)), 'a link to the page itself has none'); await away(p); await p.evaluate((h) => { const a = document.getElementById('al'); a.href = h; a.textContent = 'slide 24 of the deck' }, SLIDE); await rest(p, await spot(p, '#al')); ok(await until(p, true, 3000), 'the same link with another address has one')
  },
  async quiet(open) {
    const p = await open('ch5/index.html'); for (let i = 0; i < 12; i++) await p.mouse.move(60 + i * 40, 22); await sleep(800); ok(!p.site.hits.some((h) => /preview\.js/.test(h)), 'the pointer over the bar loads nothing'); await rest(p, await spot(p, LINK)); await until(p, true, 4000); await p.emulateMedia({ media: 'print' }); ok(await p.evaluate(() => getComputedStyle(document.querySelector('.spv')).display === 'none'), 'an open preview is not printed')
  },
  async contrast(open) {
    for (const c of ['light', 'dark']) { const p = await open('ch13/index.html', { colorScheme: c }); await rest(p, await spot(p, LINK)); await until(p, true, 4000); const low = await p.evaluate(() => { const lum = (c) => { const v = c.match(/[\d.]+/g).slice(0, 3).map((x) => (+x / 255 <= 0.03928 ? +x / 255 / 12.92 : ((+x / 255 + 0.055) / 1.055) ** 2.4)); return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2] }, b = document.querySelector('.spv'), bg = lum(getComputedStyle(b).backgroundColor); return [...b.querySelectorAll('p')].map((e) => { const l = lum(getComputedStyle(e).color); return (Math.max(l, bg) + 0.05) / (Math.min(l, bg) + 0.05) }).filter((x) => x < 4.5) }); ok(!low.length, `contrast of at least 4.5 (${c})`, low) }
  },
}
;(async () => {
  const b = await launch(); let port = PORT
  for (const [name, fn] of Object.entries(tests)) {
    if (only && !only.includes(name)) continue
    const used = [], open = async (rel, { delay, route, ...opt } = {}) => { const s = await serve(port++, { delay }), c = await b.newContext({ viewport: { width: 1280, height: 800 }, ...opt }), p = await c.newPage(); p.errors = []; p.site = s; p.on('pageerror', (e) => p.errors.push(String(e))); if (ENGINE === 'webkit') await cdn(p); if (route) await route(p); await p.goto(s.url + rel, { waitUntil: 'load' }); await sleep(1500); used.push([s, c]); return p }
    try { await fn(open) } catch (e) { ok(false, `${name}: ${e}`) }
    for (const [s, c] of used) { await c.close(); s.server.close() }
  }
  await b.close(); console.log(fails.length ? 'FAILED\n' + fails.join('\n') : `OK: ${n} checks (${ENGINE})`); process.exit(fails.length ? 1 : 0)
})()
