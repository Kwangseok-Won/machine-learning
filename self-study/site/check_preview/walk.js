// A random reader with a slow net: after every action the box, if there is one, belongs to what lies under the pointer or holds the focus,
// holds what the module builds for it, and there is never a second one, a title left behind or a page error.   node walk.js <seed> [steps]
'use strict'
const { serve, launch, inside } = require('./lib.js'), sleep = (ms) => new Promise((r) => setTimeout(r, ms))
const seed = +(process.argv[2] || 1), STEPS = +(process.argv[3] || 120); let s0 = seed * 7919 + 13; const rnd = () => (s0 = (s0 * 48271) % 2147483647) / 2147483647, ri = (n) => Math.floor(rnd() * n)
;(async () => {
  const s = await serve(+(process.env.PORT || 11570) + (seed % 10), { map: (r, b) => (r === '/preview.js' ? inside(b) : null), delay: (r) => (/\.json$/.test(r) ? ri(900) : /preview\.js$/.test(r) ? ri(700) : 0) }), b = await launch(); let shown = 0, checks = 0; const bad = []
  for (const rel of ['index.html', 'hbkb/index.html', 'ch11/index.html', 'midterm/index.html', 'ch13/index.html', 'decks/est/index.html']) {
    const p = await (await b.newContext({ viewport: { width: 1100, height: 760 } })).newPage(), log = []; p.on('pageerror', (e) => log.push(String(e))); await p.goto(s.url + rel, { waitUntil: 'load' }); await sleep(1500)
    if (rel.startsWith('decks')) { await p.fill('#dk-q', '칼만'); await sleep(500) }
    let m = { x: 5, y: 5 }
    const move = async (x, y, o) => { m = { x, y }; await p.mouse.move(x, y, o) }
    for (let i = 0; i < STEPS; i++) {
      const a = rnd(); let what = ''
      if (a < 0.12) { await p.evaluate((y) => scrollTo({ top: y * document.documentElement.scrollHeight, behavior: 'instant' }), rnd()); what = 'jump' }
      else if (a < 0.2) { await p.mouse.wheel(0, ri(500) - 250); what = 'wheel' }
      else if (a < 0.3) { await p.keyboard.press(rnd() < 0.7 ? 'Tab' : 'Shift+Tab'); what = 'tab' }
      else if (a < 0.34) { await p.keyboard.press('Escape'); what = 'esc' }
      else if (a < 0.37) { await p.setViewportSize({ width: 700 + ri(500), height: 420 + ri(400) }); what = 'size' }
      else if (a < 0.4) { const q = await p.evaluate(() => { const t = document.elementFromPoint(3, innerHeight - 3); return t && !t.closest('a,button,summary,input') }); if (q) { const h = p.viewportSize().height; await move(3, h - 3); await p.mouse.down(); await p.mouse.up() } what = 'click' }
      else {
        const pts = await p.evaluate(() => [...document.querySelectorAll('a[href], main img, figure img')].map((e) => { const r = e.getClientRects()[0]; return r && r.width > 2 && { x: r.x + r.width / 2, y: r.y + r.height / 2 } }).filter((r) => r && r.x > 2 && r.y > 2 && r.x < innerWidth - 2 && r.y < innerHeight - 2))
        if (pts.length && rnd() < 0.85) { const q = pts[ri(pts.length)]; await move(q.x + ri(5) - 2, q.y + ri(5) - 2, { steps: 1 + ri(5) }); what = 'to a link' } else { const v = p.viewportSize(); await move(ri(v.width), ri(v.height), { steps: 1 + ri(5) }); what = 'anywhere' }
      }
      await sleep([0, 20, 120, 310, 340, 700, 1500][ri(7)])
      const st = await p.evaluate(async ([x, y]) => {
        const all = document.querySelectorAll('.spv'), on = document.querySelector('.spv.spv-on'), T = window.SitePreview && SitePreview._t; if (!T) return { none: true }
        const S = T.state(), t = document.elementFromPoint(x, y), link = t && (t.closest('a[href]') || (t.tagName === 'IMG' ? t : null)), titles = [...document.querySelectorAll('[data-spv-title]')]
        const o = { n: all.length, on: !!on, how: S.shown && S.shown.how, titles: titles.length, titleOk: titles.every((e) => S.shown && e === S.shown.ref) }
        if (on && !S.shown) o.stale = true
        if (S.shown) { o.ref = S.shown.ref.textContent.trim().slice(0, 40); o.under = S.shown.how !== 'pointer' || link === S.shown.ref; o.focus = S.shown.how !== 'focus' || document.activeElement === S.shown.ref
          if (on) { const norm = SitePreview.norm, clean = (e) => { const k = e.cloneNode(true); k.querySelectorAll('mjx-container,.spv-note').forEach((z) => z.remove()); return norm(k.textContent) }, w = await T.build(S.shown.ref), want = norm((w ? w.nodes : []).map((n) => n.textContent).join('').replace(/\\\(.*?\\\)/g, '')); o.same = clean(on) === want || (on.querySelector('.spv-big') !== null); if (!o.same) o.diff = [clean(on).slice(0, 80), want.slice(0, 80)] } }
        return o
      }, [m.x, m.y])
      if (st.none) continue
      checks++; if (st.on) shown++
      const say = (x) => bad.push([rel, i, what, x, JSON.stringify(st).slice(0, 260)])
      if (st.n > 1) say('two boxes'); if (st.stale) say('a box without its link'); if (st.on && st.under === false) { await sleep(120); const again = await p.evaluate(([x, y]) => { const S = SitePreview._t.state(), t = document.elementFromPoint(x, y), l = t && (t.closest('a[href]') || (t.tagName === 'IMG' ? t : null)); return !S.shown || S.shown.how !== 'pointer' || l === S.shown.ref }, [m.x, m.y]); if (!again) say('not what lies under the pointer') }
      if (st.on && st.focus === false) say('not what holds the focus'); if (!st.titleOk) say('a title was not given back'); if (st.same === false) say('another content than its link\'s')
    }
    if (log.length) bad.push([rel, log.slice(0, 3)]); await p.context().close()
  }
  console.log(`seed ${seed}: ${checks} looks, a box in ${shown} of them, ${bad.length} problems`); bad.slice(0, 15).forEach((x) => console.log('  ', x.join(' | '))); await b.close(); s.server.close()
})()
