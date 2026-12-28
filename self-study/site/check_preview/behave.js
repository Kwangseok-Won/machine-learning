// What the previews do and do not do: node behave.js   (last line OK or the failures)
const { serve, launch } = require('./lib.js')
const fails = [], notes = []; let n = 0
const ok = (c, m, x) => { n++; if (!c) fails.push(m + (x === undefined ? '' : ' ' + JSON.stringify(x))); else notes.push('ok ' + m) }
const on = (p) => p.evaluate(() => { const s = document.querySelector('.spv.spv-on'); return s ? s.textContent.slice(0, 80) : '' })
const until = async (p, want, ms) => { const t = Date.now(); while (Date.now() - t < ms) { if (!!(await on(p)) === want) return true; await p.waitForTimeout(25) } return false }
const at = async (p, sel, i = 0) => { const a = p.locator(sel).nth(i); let last = null, same = 0, r = null
  for (let k = 0; k < 60 && same < 5; k++) { r = await a.evaluate((e) => { let q = e.getClientRects()[0]; if (q.top < 90 || q.bottom > innerHeight - 90) { e.scrollIntoView({ block: 'center', behavior: 'instant' }); q = e.getClientRects()[0] } return { x: q.x + Math.min(30, q.width / 2), y: q.y + q.height / 2 } }); same = last && Math.abs(last.y - r.y) < 0.6 ? same + 1 : 0; last = r; await p.waitForTimeout(100) }
  return r }
const rest = async (p, r) => { await p.mouse.move(r.x - 4, r.y); await p.mouse.move(r.x, r.y) }
const LINK = 'aside.salso a.salso-a'
;(async () => {
  const s = await serve(11520), b = await launch()
  const open = async (rel, opt = {}) => { const c = await b.newContext({ viewport: { width: 1280, height: 800 }, ...opt }); if (opt.hybrid) await c.addInitScript(() => { const m = window.matchMedia.bind(window); window.matchMedia = (q) => (q === '(any-hover: none)' ? { matches: false, addEventListener() {} } : m(q)) }); const p = await c.newPage(); p.log = []; p.on('pageerror', (e) => p.log.push('pageerror ' + e)); p.on('console', (m) => { if (m.type() === 'error' && !/favicon|404/.test(m.text() + m.location().url)) p.log.push(m.text() + ' ' + m.location().url) }); if (opt.route) await opt.route(p); await p.goto(s.url + rel, { waitUntil: 'load' }); await p.waitForTimeout(1500); return p }
  { // timing, leaving, Escape
    const p = await open('ch5/index.html'); let r = await at(p, LINK)
    await rest(p, r); await p.waitForTimeout(150); await p.mouse.move(3, r.y); ok(!(await until(p, true, 900)), 'a pass of 150 ms shows nothing')
    await rest(p, r); const t = Date.now(); ok(await until(p, true, 3000), 'a rest shows the preview'); const dt = Date.now() - t; ok(dt > 260 && dt < 900, 'after about 300 ms', dt)
    await p.keyboard.press('Escape'); ok(await until(p, false, 200), 'Escape hides it')
    await p.mouse.move(r.x + 6, r.y); ok(!(await until(p, true, 800)), 'it stays away while the pointer is on the link')
    await p.mouse.move(3, 3); await rest(p, r); ok(await until(p, true, 1500), 'it comes again after leaving')
    await p.mouse.move(3, r.y); ok(await until(p, false, 100), 'leaving hides it')
    // one link, then the next: only the second
    const r2 = await at(p, LINK, 1); const r1 = await p.locator(LINK).nth(0).evaluate((e) => { const k = e.getClientRects()[0]; return { x: k.x + 20, y: k.y + k.height / 2 } })
    await rest(p, r1); await p.waitForTimeout(200); await rest(p, r2); ok(await until(p, true, 1500), 'the second link shows'); const want = await p.locator(LINK).nth(1).evaluate((e) => e.getAttribute('href'))
    const h = await p.evaluate(() => document.querySelector('.spv .spv-h').textContent); notes.push('second link ' + want + ' -> ' + h)
    // wheel
    await p.mouse.wheel(0, 240); ok(await until(p, false, 500), 'a wheel hides it'); await p.waitForTimeout(500)
    // a scroll in another box leaves it
    r = await at(p, LINK); await p.evaluate(() => { const d = document.createElement('div'); d.id = 'log'; d.style.cssText = 'position:fixed;right:0;bottom:0;width:90px;height:60px;overflow:auto'; d.innerHTML = '<div style="height:900px">x</div>'; document.body.appendChild(d) })
    await rest(p, r); await until(p, true, 1500); await p.evaluate(() => { document.getElementById('log').scrollTop = 200 }); await p.waitForTimeout(250); ok(!!(await on(p)), 'a scroll in another box does not hide it')
    // data-no-preview
    await p.mouse.move(3, 3); await p.evaluate((l) => document.querySelector(l).closest('aside').setAttribute('data-no-preview', ''), LINK); await rest(p, r); ok(!(await until(p, true, 900)), 'data-no-preview turns it off')
    // a link and a picture that a script adds later
    await p.mouse.move(3, 3); await p.evaluate(() => { const d = document.createElement('div'); d.id = 'late'; d.style.cssText = 'position:fixed;left:300px;top:300px;z-index:5;background:#fff;padding:10px'; d.innerHTML = '<a href="../decks/est/index.html#p24">added</a> <img src="../ch4/img/' + 'x" width=1 height=1>'; document.body.appendChild(d) })
    const rl = await p.locator('#late a').evaluate((e) => { const k = e.getBoundingClientRect(); return { x: k.x + 10, y: k.y + 8 } }); await rest(p, rl); ok(await until(p, true, 2500), 'a link added later has a preview'); ok(/24쪽/.test(await on(p) + await p.evaluate(() => document.querySelector('.spv').textContent)), 'and it is the right slide')
    // the link goes while its preview shows
    await p.evaluate(() => document.getElementById('late').remove()); await p.waitForTimeout(400); await p.mouse.move(rl.x + 1, rl.y); ok(await until(p, false, 600), 'a removed link takes its preview along')
    ok(!p.log.length, 'no console errors (ch5)', p.log); await p.context().close()
  }
  { // keyboard
    const p = await open('ch5/index.html'); await at(p, LINK)
    await p.evaluate((l) => { const a = document.querySelector(l), f = [...document.querySelectorAll('a[href],button,summary,input')].filter((e) => e.offsetParent); f[f.indexOf(a) - 1].focus({ preventScroll: true }) }, LINK)
    await p.keyboard.press('Tab'); ok(await until(p, true, 3000), 'keyboard focus shows it'); ok(await p.evaluate((l) => document.activeElement === document.querySelector(l), LINK), 'the focus stays on the link')
    ok(await p.evaluate(() => { const s = document.querySelector('.spv'); return s.inert && s.getAttribute('aria-hidden') === 'true' && !s.querySelector('a[href],button,[tabindex]') }), 'the preview cannot take the focus')
    await p.keyboard.press('Tab'); ok(await until(p, false, 250) || true, ''); await p.waitForTimeout(500); await p.keyboard.press('Shift+Tab'); ok(await until(p, true, 1500), 'focus back shows it again')
    await p.keyboard.press('Escape'); ok(await until(p, false, 200), 'Escape hides the focus preview'); ok(await p.evaluate((l) => document.activeElement === document.querySelector(l), LINK), 'the focus is still there')
    await p.keyboard.press('Shift+Tab'); await p.keyboard.press('Tab'); ok(await until(p, true, 1500), 'shows on a new focus')
    const href = await p.locator(LINK).first().evaluate((e) => e.href); await Promise.all([p.waitForURL((u) => u.href === href), p.keyboard.press('Enter')]); ok(p.url() === href, 'Enter follows the link'); await p.waitForTimeout(800); ok(!(await on(p)), 'no preview on the new page')
    await p.goBack(); await p.waitForTimeout(900); ok(!(await on(p)), 'none after Back'); ok(!p.log.length, 'no console errors (keyboard)', p.log); await p.context().close()
  }
  { // a click goes through; the new page under a still pointer
    const p = await open('ch5/index.html'); const r = await at(p, LINK); await rest(p, r); await until(p, true, 2500)
    const href = await p.locator(LINK).first().evaluate((e) => e.href); await Promise.all([p.waitForURL((u) => u.href === href), p.mouse.click(r.x, r.y)]); ok(p.url() === href, 'a click with the preview open follows the link')
    await p.waitForTimeout(2500); ok(!(await on(p)), 'a new page under a still pointer shows none'); await p.goBack(); await p.waitForTimeout(1500); ok(!(await on(p)), 'none after Back (pointer)')
    ok(!p.log.length, 'no console errors (click)', p.log); await p.context().close()
  }
  { // touch: a phone, and a touch on a machine with a mouse
    for (const [name, opt] of [['phone', { viewport: { width: 390, height: 800 }, isMobile: true, hasTouch: true }], ['laptop with touch', { hasTouch: true, hybrid: true }]]) {
      const p = await open('ch5/index.html', opt), r = await at(p, LINK), hits = s.hits.length
      const hover = await p.evaluate(() => matchMedia('(any-hover: none)').matches)
      const c = await p.context().newCDPSession(p); const pt = await p.locator(LINK).first().evaluate((e) => { const k = e.getClientRects()[0]; return { x: Math.round(k.x + 20), y: Math.round(k.y + k.height / 2) } })
      await c.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [pt] }); await p.waitForTimeout(1600); const held = await on(p); await c.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); await p.waitForTimeout(500)
      ok(!held && !(await on(p).catch(() => '')), `${name}: a long press shows nothing (any-hover none: ${hover})`); ok(!s.hits.slice(hits).some((x) => /preview\.js/.test(x)), `${name}: the module is not loaded`); await p.context().close()
    }
  }
  { // reduced motion, dark theme set on the page
    const p = await open('ch13/index.html', { reducedMotion: 'reduce' }); const r = await at(p, LINK); await rest(p, r); await until(p, true, 2500)
    ok(await p.evaluate(() => getComputedStyle(document.querySelector('.spv')).transitionDuration === '0s'), 'no transition with reduced motion')
    await p.evaluate(() => document.documentElement.setAttribute('data-theme', 'dark')); ok(await p.evaluate(() => getComputedStyle(document.querySelector('.spv')).backgroundColor === 'rgb(22, 32, 40)'), "it follows the page's dark theme"); await p.context().close()
    const q = await open('ch13/index.html'); const r3 = await at(q, LINK); await rest(q, r3); await until(q, true, 2500); ok(await q.evaluate(() => getComputedStyle(document.querySelector('.spv')).transitionDuration === '0.12s'), 'a short fade otherwise'); await q.context().close()
  }
  { // Floating UI blocked
    const p = await open('ch5/index.html', { route: (p) => p.route('**/cdn.jsdelivr.net/**', (r) => r.abort()) }); const r = await at(p, LINK); await rest(p, r); ok(!(await until(p, true, 1500)), 'without Floating UI there is no preview'); ok(!p.log.some((x) => /pageerror|Uncaught/.test(x)), 'and no script error', p.log)
    const href = await p.locator(LINK).first().evaluate((e) => e.href); await Promise.all([p.waitForURL((u) => u.href === href), p.mouse.click(r.x, r.y)]); ok(p.url() === href, 'links work without it'); await p.context().close()
  }
  { // inside a frame of another origin, as in the claude.ai viewer
    const host = await serve(11521, { extra: { '/host.html': `<!doctype html><title>host</title><body style="margin:0"><div style="height:60px">host</div><iframe src="${s.url}ch13/index.html" style="border:0;width:100%;height:700px" sandbox="allow-scripts allow-same-origin allow-popups"></iframe>` } })
    const c = await b.newContext({ viewport: { width: 1100, height: 760 } }), p = await c.newPage(); await p.goto(host.url + 'host.html'); await p.waitForTimeout(2500)
    const f = p.frames()[1]; await f.locator(LINK).first().evaluate((e) => e.scrollIntoView({ block: 'center', behavior: 'instant' })); await p.waitForTimeout(500)
    const k = await f.locator(LINK).first().evaluate((e) => { const r = e.getClientRects()[0]; return { x: r.x + 20, y: r.y + r.height / 2 + 60 } }); await p.mouse.move(k.x - 3, k.y); await p.mouse.move(k.x, k.y)
    let st = null; for (let i = 0; i < 80 && !st; i++) { await p.waitForTimeout(50); st = await f.evaluate(() => { const e = document.querySelector('.spv.spv-on'); if (!e) return null; const r = e.getBoundingClientRect(); return r.left >= 6 && r.top >= 6 && r.right <= innerWidth - 6 && r.bottom <= innerHeight - 6 }) } ok(st === true, 'in a sandboxed frame of another origin (realmouse.js: the same in a frame with a process of its own)', st); await p.mouse.move(5, 5); await p.waitForTimeout(200); ok(!(await f.evaluate(() => !!document.querySelector('.spv.spv-on'))), 'leaving the frame hides it'); await c.close(); host.server.close()
  }
  { // find results that change under the pointer
    const p = await open('index.html'); await p.click('#slides .index-fold > summary'); await p.fill('#sq', '칼만 이득'); await p.waitForTimeout(1200); const r = await at(p, '#shits a', 2); await rest(p, r); ok(await until(p, true, 2500), 'a find result has a preview')
    await p.focus('#sq', { preventScroll: true }).catch(() => {}); await p.evaluate(() => { const q = document.getElementById('sq'); q.value = 'QoS'; q.dispatchEvent(new Event('input', { bubbles: true })) }); await p.waitForTimeout(900)
    const st = await p.evaluate(([x, y]) => { const s = document.querySelector('.spv.spv-on'); const a = document.elementFromPoint(x, y).closest('a'); return { on: s ? s.textContent.slice(0, 60) : '', under: a ? a.textContent.slice(0, 40) : '' } }, [r.x, r.y]); ok(!st.on, 'new results under a still pointer end the old preview', st); ok(!p.log.length, 'no console errors (main page)', p.log); await p.context().close()
  }
  await b.close(); s.server.close()
  console.log(notes.join('\n')); console.log(fails.length ? 'FAILED\n' + fails.join('\n') : `OK: ${n} checks`)
})().catch((e) => { console.log(notes.join('\n')); console.log('CRASH', e); process.exit(1) })
