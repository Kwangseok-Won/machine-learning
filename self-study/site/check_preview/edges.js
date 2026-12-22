// Links at the top, middle and bottom of windows of several sizes: the preview stays inside, off its link, and wide.
const { serve, launch } = require('./lib.js')
;(async () => {
  const s = await serve(11540), b = await launch(); const bad = []; let n = 0; const stat = {}
  const jobs = []
  for (const [w, h] of JSON.parse(process.env.SIZES || '[[1280,800],[890,600],[400,800],[400,480],[1000,380],[330,640]]')) for (const rel of ['ch13/index.html', 'team/index.html', 'hbkb/index.html', 'index.html']) jobs.push([w, h, rel])
  await Promise.all(Array.from({ length: 5 }, async () => { while (jobs.length) {
    const [w, h, rel] = jobs.shift(); const c = await b.newContext({ viewport: { width: w, height: h } }), p = await c.newPage(); await p.goto(s.url + rel, { waitUntil: 'load' }); await p.waitForTimeout(1500)
    await p.evaluate(async () => { for (let y = 0; y < document.documentElement.scrollHeight; y += innerHeight * 0.8) { scrollTo({ top: y, behavior: 'instant' }); await new Promise((r) => setTimeout(r, 20)) } }); await p.waitForTimeout(700)
    const k = await p.evaluate(() => { const l = [...document.querySelectorAll('a[href]')].filter((a) => a.offsetParent && !a.closest('nav,.snav,.spages,.sfam,.sdeck,.snav-anchor,.lab-file,.sslide-list,details:not([open])') && a.getClientRects().length); const o = []; for (let i = 0; i < 9; i++) { const a = l[Math.floor((i + 0.5) * l.length / 9)]; a.setAttribute('data-e', i); o.push(i) } return o })
    for (const i of k) for (const at of ['top', 'mid', 'end']) {
      await p.mouse.move(1, 1)
      const r = await p.evaluate(async ([i, at]) => { const a = document.querySelector(`[data-e="${i}"]`); for (let q = 0; q < 6; q++) { const r = a.getBoundingClientRect(); const want = at === 'top' ? 70 : at === 'mid' ? innerHeight / 2 : innerHeight - r.height - 12; scrollBy({ top: r.top - want, behavior: 'instant' }); await new Promise((z) => setTimeout(z, 60)) } const e = [...a.getClientRects()].filter((x) => x.width > 2)[0]; const x = e.x + Math.min(e.width / 2, 20), y = e.y + e.height / 2, t = document.elementFromPoint(x, y); return { x, y, hit: !!t && (t === a || a.contains(t)) } }, [i, at])
      if (!r.hit) continue
      await p.mouse.move(r.x - 2, r.y); await p.mouse.move(r.x, r.y)
      let on = false; for (let q = 0; q < 60 && !on; q++) { await p.waitForTimeout(30); on = await p.evaluate(() => !!document.querySelector('.spv.spv-on')) } if (!on) { stat.none = (stat.none || 0) + 1; continue }
      await p.waitForTimeout(60)
      const m = await p.evaluate((i) => { const q = document.querySelector('.spv'), r = q.getBoundingClientRect(), a = document.querySelector(`[data-e="${i}"]`); const rs = [...a.getClientRects()].filter((x) => x.width > 1); return { x: r.x, y: r.y, w: r.width, h: r.height, vw: document.documentElement.clientWidth, vh: innerHeight, cut: q.scrollHeight - q.clientHeight, over: rs.some((k) => Math.min(k.right, r.right) - Math.max(k.left, r.left) > 0.5 && Math.min(k.bottom, r.bottom) - Math.max(k.top, r.top) > 0.5), side: r.top >= Math.max(...rs.map((k) => k.bottom)) - 1 ? 'below' : r.bottom <= Math.min(...rs.map((k) => k.top)) + 1 ? 'above' : 'beside', text: a.textContent.slice(0, 30) } }, i)
      n++; stat[m.side] = (stat[m.side] || 0) + 1; if (m.cut > 1) bad.push([w, h, rel, at, 'cut in the middle of a line', m]); if (m.w < 200) stat.narrow = (stat.narrow || 0) + 1
      if (m.x < 7 || m.y < 7 || m.x + m.w > m.vw - 7 || m.y + m.h > m.vh - 7) bad.push([w, h, rel, at, 'outside', m]); if (m.over) bad.push([w, h, rel, at, 'over the link', m])
    }
    await c.close()
  } }))
  console.log(n, 'previews', JSON.stringify(stat), bad.length, 'problems'); bad.slice(0, 20).forEach((x) => console.log(JSON.stringify(x))); await b.close(); s.server.close()
})()
