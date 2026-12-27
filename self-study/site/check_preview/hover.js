// Hovers samples of every kind of link and picture and checks place, content and side effects.
// node hover.js <out dir> [--pages=ch13,ch5,...] [--w=1280,400] [--themes=light,dark] [--per=3] [--port=11510] [--jobs=4]
'use strict'
const fs = require('fs'), path = require('path')
const { serve, launch, pageData, OUT } = require('./lib.js')
const P = require('../preview.js')
const DATA = process.env.DATA || path.join(__dirname, '../../decks/data')
const arg = (k, d) => { const a = process.argv.find((x) => x.startsWith('--' + k + '=')); return a ? a.split('=').slice(1).join('=') : d }
const dir = process.argv[2]; fs.mkdirSync(dir, { recursive: true })
const PAGES = arg('pages', 'index,ch13,ch5,team,hbkb,decks/basics2,decks/path2').split(',')
const WIDTHS = arg('w', '1280,400').split(',').map(Number), THEMES = arg('themes', 'light,dark').split(',')
const PER = +arg('per', '3'), PORT = +arg('port', '11510'), JOBS = +arg('jobs', '4')
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
const norm = P.norm
const recs = {}
const deckRec = (id) => (recs[id] = recs[id] || JSON.parse(fs.readFileSync(path.join(DATA, id + '.json'), 'utf8')))
const fixedOf = (id) => { const f = path.join(DATA, '../fixed', id + '.json'); return fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, 'utf8')) : null }

// every visible link and picture of the page with what it is and where it stands
const COLLECT = () => {
  const out = []
  let i = 0
  for (const el of document.querySelectorAll('a[href], img')) {
    const r = el.getBoundingClientRect()
    if (!r.width || !r.height || getComputedStyle(el).visibility === 'hidden') continue
    if (el.closest('details:not([open])') && !el.closest('summary')) continue
    el.setAttribute('data-hv', i)
    out.push({ i: i++, tag: el.tagName, href: el.tagName === 'A' ? el.href : '', text: (() => { const k = el.cloneNode(true); k.querySelectorAll('.snav-out,.sr,[aria-hidden=true]').forEach((x) => x.remove()); return k.textContent.trim().replace(/\s+/g, ' ') })(), card: (el.closest('[id^="deck-"]') || {}).id || '', title: el.getAttribute('title') || '',
      off: !!el.closest('nav,.snav,.spages,.sfam,.shelf,ol.map,.snav-anchor,.dk-head,.sdeck,.lab-file'), near: (el.closest('tr') || el.closest('li,p,dd,dt,figcaption') || el.parentElement).textContent, strip: !!el.closest('.sslide'), head: !!el.closest('.sslide-h'),
      jump: !!el.closest('.dk-jumps') && el.classList.contains('j-a'), practice: !!el.closest('.dk-practice'), inA: el.tagName === 'IMG' && !!el.closest('a[href]'),
      frame: !!el.closest('.dk-frame,.dk-compare'), nw: el.naturalWidth || 0, nh: el.naturalHeight || 0, w: r.width, h: r.height, y: r.top + scrollY })
  }
  return out
}
const pick = (list, n) => { if (list.length <= n) return list; const o = []; for (let k = 0; k < n; k++) o.push(list[Math.floor((k + 0.5) * list.length / n)]); return o }

async function targetOf(page, root, c) {
  // the target's own DOM, parsed by the browser: heading text and the text that follows the anchor
  return page.evaluate(async ({ url, anchor }) => {
    window.__docs = window.__docs || {}
    const d = window.__docs[url] = window.__docs[url] || new DOMParser().parseFromString(await (await fetch(url)).text(), 'text/html')
    const el = anchor ? d.getElementById(anchor) : d.body
    if (!el) return { missing: true, title: d.title }
    const h = /^H[1-6]$/.test(el.tagName) ? el : el.classList.contains('cell') ? el.closest('section').querySelector('h2') : el.querySelector('h1,h2,h3,h4,h5,h6')
    let after = el.textContent, n = el
    while (after.length < 40000 && n && n !== d.body) { let s = n.nextElementSibling; while (s && after.length < 40000) { after += ' ' + s.textContent; s = s.nextElementSibling } n = n.parentElement }
    const own = [...el.querySelectorAll('img')].map((x) => x.getAttribute('src'))
    let sect = el.closest('section') || el.parentElement
    return { title: d.title, cell: el.classList.contains('cell'), code: [...el.querySelectorAll('pre')].map((x) => x.textContent).join('\n'), tag: el.tagName, heading: h ? h.textContent.trim().replace(/\s+/g, ' ') : '', after, imgs: own.concat([...sect.querySelectorAll('img')].map((x) => x.getAttribute('src'))), short: el.getAttribute('data-short') }
  }, { url: root + (c.folder ? c.folder + '/' : '') + 'index.html', anchor: c.anchor || '' })
}

async function sample(page, root, item, kind, c, name, probs) {
  const bad = (m) => probs.push(`${name}: ${m} [${item.text.slice(0, 50)}] ${item.href}`)
  const sel = `[data-hv="${item.i}"]`
  await page.mouse.move(2, 2)
  const there = await page.evaluate(async (sel) => {
    const e = document.querySelector(sel); if (!e) return null
    e.scrollIntoView({ block: 'center', behavior: 'instant' })
    for (let k = 0; k < 20; k++) { await new Promise((r) => setTimeout(r, 60)); const r = e.getBoundingClientRect(); if (Math.abs((r.top + r.bottom) / 2 - innerHeight / 2) < innerHeight / 2 - 10) { if (k > 3) break } else e.scrollIntoView({ block: 'center', behavior: 'instant' }) }
    // a 3D view near the link builds itself once it has rested near the screen (fig3d.js) and makes the page longer: wait until that is over
    const building = () => [...document.querySelectorAll('.fig3d[data-fig]')].some((f) => { const r = f.getBoundingClientRect(); return r.top < innerHeight + 250 && r.bottom > -250 && !f.querySelector('canvas') })
    for (let k = 0, h = 0, still = 0; still < 5 && k < 100; k++) { const n = document.documentElement.scrollHeight; still = n === h && !building() ? still + 1 : 0; h = n; await new Promise((r) => setTimeout(r, 100)) }
    e.scrollIntoView({ block: 'center', behavior: 'instant' }); await new Promise((r) => setTimeout(r, 150))
    if (e.tagName === 'IMG' && !e.complete) await new Promise((r) => { e.onload = e.onerror = r; setTimeout(r, 3000) })
    const rs = [...e.getClientRects()].filter((r) => r.width > 1 && r.height > 1).map((r) => ({ x: r.x, y: r.y, w: r.width, h: r.height }))
    return { rs, sw: document.documentElement.scrollWidth, sh: document.documentElement.scrollHeight, title: e.getAttribute('title') }
  }, sel)
  if (!there || !there.rs.length) return { name, skipped: 'not visible' }
  // a point of the link where nothing lies over it
  const pt = await page.evaluate((sel) => {
    const e = document.querySelector(sel)
    for (const r of e.getClientRects()) for (const fx of [0.5, 0.2, 0.8]) for (const fy of [0.5, 0.25, 0.75]) {
      const x = r.x + r.width * fx, y = r.y + r.height * fy, t = document.elementFromPoint(x, y)
      if (t && (t === e || e.contains(t))) return { x, y }
    }
    return null
  }, sel)
  if (!pt) return { name, skipped: 'covered' }
  const act = await page.evaluate(() => (window.__shift = 0, document.activeElement === document.body))
  await page.mouse.move(pt.x - 3, pt.y); await page.mouse.move(pt.x, pt.y)
  const t0 = Date.now()
  let on = false
  while (Date.now() - t0 < (kind === 'none' ? 1300 : 6000)) { on = await page.evaluate(() => !!document.querySelector('.spv.spv-on')); if (on) break; await sleep(30) }
  const ms = Date.now() - t0
  if (kind === 'none') { if (on) bad('a preview where none is wanted: ' + await page.evaluate(() => document.querySelector('.spv').textContent.slice(0, 80))); return { name, kind, ok: !on } }
  if (!on) { bad('no preview'); return { name, kind, ok: false } }
  await sleep(180)
  const st = await page.evaluate((sel) => {
    const b = document.querySelector('.spv'), e = document.querySelector(sel), r = b.getBoundingClientRect(), cs = getComputedStyle(b)
    const q = (s) => { const n = b.querySelector(s); if (!n) return ''; const k = n.cloneNode(true); k.querySelectorAll('mjx-container').forEach((x) => x.replaceWith('\u241f')); return k.textContent }
    const rs = [...e.getClientRects()].filter((r) => r.width > 1 && r.height > 1).map((r) => ({ x: r.x, y: r.y, w: r.width, h: r.height }))
    const over = rs.filter((k) => Math.min(k.x + k.w, r.right) - Math.max(k.x, r.left) > 0.5 && Math.min(k.y + k.h, r.bottom) - Math.max(k.y, r.top) > 0.5).length
    const th = b.querySelector('.spv-thumb img'), fig = b.querySelector('.spv-fig'), big = b.querySelector('.spv-big')
    const img = (n) => n && { src: n.src, w: n.getBoundingClientRect().width, h: n.getBoundingClientRect().height, l: n.style.left, t: n.style.top, ok: n.complete && n.naturalWidth > 0, nat: n.naturalWidth / n.naturalHeight }
    return { box: { x: r.x, y: r.y, w: r.width, h: r.height }, rs, over, vw: document.documentElement.clientWidth, vh: innerHeight, where: q('.spv-where'), wheres: [...b.querySelectorAll('.spv-where')].map((x) => x.textContent), h: q('.spv-h'), t: q('.spv-t'), host: q('.spv-host'), path: q('.spv-path'), note: q('.spv-note'), cap: q('.spv-cap'), code: [...b.querySelectorAll('.spv-code span')].map((x) => x.textContent), wide: [...b.querySelectorAll('.spv-code')].some((x) => x.scrollWidth > x.clientWidth + 1),
      thumb: img(th), fig: img(fig), big: img(big), tex: /\\\(|\\\[|\\[a-z]+\{/.test(b.textContent), mjx: b.querySelectorAll('mjx-container').length, cut: b.scrollHeight - b.clientHeight, bg: cs.backgroundColor, ink: cs.color, op: cs.opacity, pe: cs.pointerEvents, z: cs.zIndex, title: e.getAttribute('title'), sw: document.documentElement.scrollWidth, sh: document.documentElement.scrollHeight, active: document.activeElement === document.body, shift: window.__shift, imgRect: e.tagName === 'IMG' ? { w: e.getBoundingClientRect().width, h: e.getBoundingClientRect().height, src: e.currentSrc } : null }
  }, sel)
  const B = st.box
  if (B.x < 6 || B.y < 6 || B.x + B.w > st.vw - 6 || B.y + B.h > st.vh - 6) bad('outside the viewport or closer than 6 px: ' + JSON.stringify(B) + ` in ${st.vw}x${st.vh}`)
  if (kind !== 'picture' && st.over) bad('lies over its link ' + JSON.stringify([B, st.rs]))
  if (st.sw !== there.sw || Math.abs(st.sh - there.sh) > 0.5) bad(`the page changed its size ${there.sw}x${there.sh} -> ${st.sw}x${st.sh}`)
  if (st.shift > 0.0005) bad('layout shift ' + st.shift)
  if (!st.active && act) bad('focus moved')
  if (st.pe !== 'none') bad('takes pointer events')
  if (st.tex) bad('TeX marks in the text: ' + st.t.slice(0, 120))
  if (st.title) bad('the native title is still there')
  const file = `${name}.png`
  const all = [B, ...st.rs]
  const x0 = Math.max(0, Math.min(...all.map((r) => r.x)) - 24), y0 = Math.max(0, Math.min(...all.map((r) => r.y)) - 40)
  const x1 = Math.min(st.vw, Math.max(...all.map((r) => r.x + r.w)) + 24), y1 = Math.min(st.vh, Math.max(...all.map((r) => r.y + r.h)) + 40)
  await page.screenshot({ path: path.join(dir, file), clip: { x: x0, y: y0, width: Math.max(320, Math.min(x1 - x0, st.vw - x0)), height: Math.max(60, y1 - y0) }, animations: 'allow' })
  // ---- the content against the target
  const strip = (s) => norm(String(s).replace(/…/g, ''))
  const pieces = (s) => String(s).split(/\u241f|…|\n| · |(?<=[.?!:)])\s+/).filter((x) => !/[\u2070-\u209f\u1d2c-\u1d6a\u02b0-\u02ff²³¹]|\^\(|_\(/.test(x)).map(norm).filter((x) => x.length > 2)
  if (kind === 'section' || kind === 'page') {
    const T = await targetOf(page, root, c)
    if (T.missing) bad('the target has no such anchor')
    if (kind === 'page') { if (!norm(T.title).includes(strip(st.h)) && !strip(st.h).includes(norm(T.title))) bad(`title ${st.h} against ${T.title}`) }
    else {
      if (st.h && !pieces(st.h).every((x) => (T.cell && /^셀\d+$/.test(x)) || norm(T.heading + ' ' + T.after.slice(0, 3000)).includes(x))) bad(`heading "${st.h}" is not the target's "${T.heading}"`)
      const hay = norm(T.after)
      const plain = !(await page.evaluate(() => !!(window.MathJax && MathJax.typesetPromise))) && /\\\(/.test(T.after.slice(0, 6000))   // formulas stand in their plain form here (domcheck.js checks the data)
      for (const x of pieces(st.t)) if (!plain && !hay.includes(x.slice(0, 24))) bad(`snippet piece "${x.slice(0, 40)}" is not in the target`)
      if (!st.h && !st.t && !st.fig && !st.code.length) bad('an empty preview')
      for (const x of st.code) if (x !== '…' && !T.code.includes(x.replace(/…$/, '').trim())) bad(`a line of code that the target does not have: ${x}`)
      if (st.code.length > 9 || st.wide) bad('the code is too long or wider than the preview')
      if (st.fig && (!st.fig.ok || !T.imgs.some((s) => st.fig.src.endsWith((s || '~').replace(/^(\.\.\/)+/, ''))))) bad('figure ' + st.fig.src)
      if (st.fig && Math.abs(st.fig.w / st.fig.h / st.fig.nat - 1) > 0.05) bad('figure stretched')
    }
  }
  if (kind === 'slide') {
    const R = deckRec(c.deck), pg = R.pages[c.page - 1], fx = fixedOf(c.deck)
    if (!st.where.includes(`${c.page}쪽`) || !st.where.includes(String(R.page_count))) bad('page number: ' + st.where)
    const text = norm(fx ? fx.pages[c.page - 1].plain : pg.text)
    for (const x of pieces(st.t)) if (!text.includes(x.slice(0, 18))) bad(`slide text "${x.slice(0, 40)}"`)
    if (!!st.thumb !== !R.text_only) bad('thumbnail: ' + !!st.thumb)
    if (st.thumb && (!st.thumb.ok || !st.thumb.src.endsWith(`decks/${c.deck}/${pg.thumb.sprite}`) || st.thumb.l !== `${-pg.thumb.x}px` || st.thumb.t !== `${-pg.thumb.y}px`)) bad('thumbnail cell ' + JSON.stringify(st.thumb))
  }
  if (kind === 'deck') { const R = deckRec(c.deck); if (!st.where.includes(String(R.page_count))) bad('deck facts: ' + st.where) }
  if (kind === 'out') { const u = new URL(item.href); if (st.host !== u.host) bad('host ' + st.host); if (u.pathname !== '/' && !st.path && !/[0-9a-f]{8}-/.test(u.pathname)) bad('no path') }
  if (kind === 'picture') { if (!st.big || !st.big.ok || st.big.src !== st.imgRect.src || st.big.w < 1.24 * st.imgRect.w) bad('larger picture ' + JSON.stringify([st.big, st.imgRect])); if (Math.abs(st.big.w / st.big.h / st.big.nat - 1) > 0.05) bad('picture stretched') }
  // ---- it leaves with the pointer
  await page.mouse.move(2, 2); await sleep(60)
  const left = await page.evaluate((sel) => ({ on: !!document.querySelector('.spv.spv-on'), hidden: !document.querySelector('.spv') || document.querySelector('.spv').hidden, title: document.querySelector(sel).getAttribute('title') }), sel)
  if (left.on || !left.hidden) bad('stays after the pointer left')
  if ((left.title || null) !== (there.title || null)) bad('the title did not come back')
  return { name, kind, ok: true, ms, file, text: item.text, href: item.href, st }
}

async function job(b, url, key, w, theme) {
  const h = w === 400 ? 800 : 800
  const ctx = await b.newContext({ viewport: { width: w, height: h }, colorScheme: theme })
  await ctx.addInitScript(() => { try { new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__shift = (window.__shift || 0) + e.value }).observe({ type: 'layout-shift', buffered: true }) } catch (e) {} })
  const page = await ctx.newPage(), probs = [], log = []
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') log.push(m.type() + ': ' + m.text() + ' @ ' + ((m.location() || {}).url || '')) })
  page.on('pageerror', (e) => log.push('pageerror: ' + e))
  const rel = key === 'index' ? 'index.html' : key + '/index.html', tag = `${key.replace('/', '-')}-${w}-${theme}`
  await page.goto(url + rel, { waitUntil: 'load' }); await sleep(2500)
  if (key === 'index') { await page.click('#slides .index-fold > summary'); await page.fill('#sq', '칼만 이득'); await sleep(1500) }
  if (key.startsWith('decks/')) { await page.fill('#dk-q', key === 'decks/path2' ? '퍼텐셜' : '야코비안'); await sleep(700) }
  await page.evaluate(async () => { const s = innerHeight * 0.8; for (let y = 0; y < document.documentElement.scrollHeight; y += s) { scrollTo({ top: y, behavior: 'instant' }); await new Promise((r) => setTimeout(r, 25)) } scrollTo({ top: 0, behavior: 'instant' }) }); await sleep(1200)
  let loaded = await page.evaluate(() => performance.getEntriesByType('resource').some((e) => /preview\.js|floating-ui/.test(e.name)))
  if (loaded) probs.push(tag + ': the module was loaded before any pointer')
  const items = await page.evaluate(COLLECT)
  const cfg = JSON.parse(/var cfg = (\{[^\n]*\});/.exec(await page.content())[1])
  const kinds = { code: [], section: [], sectionFig: [], sectionHere: [], page: [], slide: [], slideHere: [], hit: [], strip: [], deck: [], out: [], outRec: [], picture: [], none: [] }
  const outRec = JSON.parse(fs.readFileSync(path.join(OUT, 'outside.json'), 'utf8')).links
  const decks = JSON.parse(fs.readFileSync(path.join(OUT, 'decks/preview.json'), 'utf8')).decks
  const named = (t, l) => l.some((x) => x && norm(P.plainOf(x)) === norm(t))
  const pdata = pageData
  for (const it of items) {
    if (it.tag === 'IMG') {
      if (it.inA || it.frame || it.off) { if (it.frame) kinds.none.push(it); continue }
      if (it.nw && P.pictureBox(it.nw, it.nh, it.w, it.h, w, h, 66)) kinds.picture.push(it)
      continue
    }
    const c = P.classify(it.href, url, cfg.folders); it.c = c
    if (it.off || it.jump || it.practice) { kinds.none.push(it); continue }
    if (!c) continue
    if (c.kind === 'slide') { (it.head ? kinds.slide : it.strip ? kinds.strip : c.deck === cfg.deck ? kinds.slideHere : kinds.slide).push(it) }
    else if (c.kind === 'deck') { const d = decks[c.deck]; if (c.deck !== cfg.deck && it.card !== 'deck-' + c.deck) (named(it.text, [d.t, d.s]) ? kinds.none : kinds.deck).push(it) }
    else if (c.kind === 'page') { const d = pdata(c.folder); (c.folder === cfg.folder || d.names.some((x) => norm(x) === norm(it.text)) ? kinds.none : kinds.page).push(it) }
    else if (c.kind === 'section') {
      const s = pdata(c.folder).sec[c.anchor]
      if (!s) continue
      if (!s.d && [s.h, s.s].some((x) => x && norm(P.plainOf(x)) === norm(it.text))) kinds.none.push(it)
      else if (s.c) kinds.code.push(it)
      else (s.f ? kinds.sectionFig : c.folder === cfg.folder ? kinds.sectionHere : kinds.section).push(it)
    } else if (c.kind === 'out') {
      const rec = outRec[c.key], said = (x) => !x || norm(it.near).includes(norm(x))
      if (rec && said(rec.t) && said(rec.s)) kinds.none.push(it)   // title and line already stand in or beside the link
      else if (!rec && norm(it.text).includes(norm(c.host + (c.path === '/' ? '' : c.path)))) kinds.none.push(it)   // the text is the address
      else (rec ? kinds.outRec : kinds.out).push(it)
    }
  }
  const counts = Object.fromEntries(Object.entries(kinds).map(([k, v]) => [k, v.length]))
  const done = []
  for (const [k, list] of Object.entries(kinds)) {
    const kind = k.startsWith('section') || k === 'code' ? 'section' : k === 'strip' || k === 'slideHere' ? 'slide' : k.startsWith('out') ? 'out' : k
    let n = 0
    for (const it of pick(list, k === 'none' ? PER * 2 : PER)) done.push(Object.assign({ k }, await sample(page, url, it, kind, it.c, `${tag}-${k}-${++n}`, probs).catch((e) => (probs.push(`${tag}-${k}-${n}: ${e}`), { ok: false }))))
  }
  const noise = log.filter((x) => !/favicon|THREE\.Clock|GPU stall|WebGL/.test(x))
  for (const x of new Set(noise)) probs.push(tag + ': ' + x)
  await ctx.close()
  return { tag, counts, n: done.length, skipped: done.filter((d) => d.skipped).length, probs, done }
}

;(async () => {
  const s = await serve(PORT), b = await launch(), queue = [], results = []
  for (const key of PAGES) for (const w of WIDTHS) for (const t of THEMES) queue.push([key, w, t])
  await Promise.all(Array.from({ length: JOBS }, async () => { while (queue.length) { const q = queue.shift(); const r = await job(b, s.url, ...q).catch((e) => ({ tag: q.join('-'), probs: ['JOB ' + e], done: [], counts: {} })); results.push(r); console.log(r.tag, r.n, 'samples', r.skipped || 0, 'skipped', r.probs.length, 'problems', JSON.stringify(r.counts)) } }))
  await b.close(); s.server.close()
  fs.writeFileSync(path.join(dir, 'report.json'), JSON.stringify(results, null, 1))
  const probs = results.flatMap((r) => r.probs)
  const ms = results.flatMap((r) => r.done.filter((d) => d.ms).map((d) => d.ms)).sort((a, c) => a - c)
  console.log(probs.slice(0, 80).join('\n'))
  console.log(`${results.reduce((a, r) => a + (r.n || 0), 0)} samples, ${probs.length} problems; ms to show: median ${ms[ms.length >> 1]}, max ${ms[ms.length - 1]}`)
})()
