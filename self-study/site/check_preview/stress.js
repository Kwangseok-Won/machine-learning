// Random quick moves, wheels, keys and rests over many links: never two previews, none stuck, always the right one.
const { serve, launch } = require('./lib.js')
const seed = +(process.argv[2] || 7); let s0 = seed; const rnd = () => (s0 = (s0 * 16807) % 2147483647) / 2147483647
;(async () => {
  const s = await serve(11545 + (seed % 5)), b = await launch(); const bad = []; let rests = 0, shown = 0
  for (const rel of ['ch13/index.html', 'team/index.html', 'hbkb/index.html', 'index.html', 'ch11/index.html']) {
    const c = await b.newContext({ viewport: { width: 1280, height: 800 } }), p = await c.newPage(), log = []; p.on('pageerror', (e) => log.push(String(e))); await p.goto(s.url + rel, { waitUntil: 'load' }); await p.waitForTimeout(1500)
    const H = await p.evaluate(() => document.documentElement.scrollHeight)
    for (let round = 0; round < 10; round++) {
      await p.evaluate((y) => scrollTo({ top: y, behavior: 'instant' }), Math.floor(rnd() * (H - 900))); await p.waitForTimeout(300)
      const pts = await p.evaluate(() => [...document.querySelectorAll('a[href], img')].filter((a) => a.offsetParent).map((a) => { const r = a.getClientRects()[0]; return r && { x: r.x + r.width / 2, y: r.y + r.height / 2 } }).filter((r) => r && r.x > 5 && r.y > 5 && r.x < innerWidth - 5 && r.y < innerHeight - 5))
      if (!pts.length) continue
      for (let k = 0; k < 12; k++) {
        const q = pts[Math.floor(rnd() * pts.length)], a = rnd()
        if (a < 0.7) await p.mouse.move(q.x + rnd() * 6 - 3, q.y + rnd() * 4 - 2, { steps: 1 + Math.floor(rnd() * 4) })
        else if (a < 0.78) await p.mouse.wheel(0, rnd() * 300 - 150)
        else if (a < 0.86) await p.keyboard.press('Tab')
        else if (a < 0.92) await p.keyboard.press('Escape')
        else await p.mouse.move(rnd() * 1270 + 3, rnd() * 790 + 3)
        await p.waitForTimeout(Math.floor(rnd() * 420))
        const m = await p.evaluate(() => ({ n: document.querySelectorAll('.spv').length, st: [...document.querySelectorAll('style')].filter((x) => x.textContent.startsWith('.spv{')).length })); if (m.n > 1 || m.st > 1) bad.push([rel, round, 'two previews', m])
      }
      // rest: come from an empty corner to a link and wait
      await p.mouse.move(2, 400); await p.waitForTimeout(350); const now = await p.evaluate(() => [...document.querySelectorAll('main a[href], main img, .salso a, .skb a, section a[href]')].filter((a) => a.offsetParent && !a.closest('nav,.snav,.sfam,.spages,.snav-anchor,.lab-file,.sdeck')).map((a) => { const r = a.getClientRects()[0]; return r && { x: r.x + r.width / 2, y: r.y + r.height / 2, a } }).filter((r) => r && r.x > 5 && r.y > 60 && r.x < innerWidth - 5 && r.y < innerHeight - 5 && (() => { const t = document.elementFromPoint(r.x, r.y); return t && (t === r.a || r.a.contains(t)) })()).map((r) => ({ x: r.x, y: r.y }))); if (!now.length) continue; const q = now[Math.floor(rnd() * now.length)]; await p.mouse.move(q.x - 2, q.y); await p.mouse.move(q.x, q.y); await p.waitForTimeout(1100); rests++
      const m = await p.evaluate(([x, y]) => { const t = document.elementFromPoint(x, y), e = t && (t.closest('a[href]') || (t.tagName === 'IMG' ? t : null)), q = document.querySelector('.spv.spv-on'); const r = q && q.getBoundingClientRect(); const rs = e ? [...e.getClientRects()] : []; const near = q && rs.length && (Math.abs(r.top - Math.max(...rs.map((k) => k.bottom)) - 8) < 1.5 || Math.abs(Math.min(...rs.map((k) => k.top)) - r.bottom - 8) < 1.5 || Math.abs(r.left - Math.max(...rs.map((k) => k.right)) - 8) < 1.5 || Math.abs(Math.min(...rs.map((k) => k.left)) - r.right - 8) < 1.5); return { on: !!q, pic: q && q.classList.contains('spv-pic'), link: e ? e.textContent.trim().slice(0, 30) : null, near, stash: document.querySelectorAll('[data-spv-title]').length } }, [q.x, q.y])
      if (m.on) shown++; if (m.on && m.link === null) bad.push([rel, round, 'a preview over no link', m]); if (m.on && !m.pic && !m.near) bad.push([rel, round, 'not beside its link', m]); if (m.stash > (m.on ? 1 : 0)) bad.push([rel, round, 'titles taken', m])
      await p.mouse.move(2, 400); await p.waitForTimeout(150); const z = await p.evaluate(() => ({ on: !!document.querySelector('.spv.spv-on'), stash: document.querySelectorAll('[data-spv-title]').length, act: document.activeElement.tagName })); if (z.on || z.stash) bad.push([rel, round, 'left behind', z])
    }
    if (log.length) bad.push([rel, log.slice(0, 3)]); await c.close()
  }
  console.log(`seed ${seed}: ${rests} rests, ${shown} previews, ${bad.length} problems`); bad.slice(0, 12).forEach((x) => console.log(JSON.stringify(x))); await b.close(); s.server.close()
})()
