// Draw every figure of redrawn/<id>.json in Chromium and compare it with the part of the page picture it stands for.
// usage: node figcheck.js <deck id> <folder with p<n>.png of the pages, 1920 px wide> <out dir>
// Prints the figures that differ most: the share of the pixels whose blurred gray differs by more than 40 levels.
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
(async () => {
  const [id, pages, out] = process.argv.slice(2);
  const data = JSON.parse(fs.readFileSync(process.env.RD || path.join(__dirname, '..', 'redrawn', id + '.json'), 'utf8')); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 2000, height: 1200 } });
  await p.setContent('<body style="margin:0;background:#fff"></body>'); const rows = [];
  const K = 1920 / 960;
  for (const pg of data.pages) {
    const svgs = pg.html.match(/<svg .*?<\/svg>/gs) || []; if (!svgs.length) continue;
    const png = path.join(pages, `p${pg.n}.png`); if (!fs.existsSync(png)) continue;
    const src = 'data:image/png;base64,' + fs.readFileSync(png).toString('base64');
    for (let k = 0; k < svgs.length; k++) {
      const [x0, y0, x1, y1] = pg.boxes[k].map((v) => v * K); const w = Math.round(x1 - x0), h = Math.round(y1 - y0); if (w < 4 || h < 4) continue;
      const svg = svgs[k].replace('<svg ', `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" `).replace('<g class="tx">', '<g fill="#1c2629" font-family="IBM Plex Sans KR, Noto Sans CJK KR, sans-serif">').replace(/aria-label="[^"]*"/, '');
      const r = await p.evaluate(async ({ svg, src, x0, y0, w, h }) => {
        const load = (u) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = u; });
        const a = await load(src), s = await load('data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg));
        const f = 0.5, W = Math.max(2, Math.round(w * f)), H = Math.max(2, Math.round(h * f));
        const px = (draw) => { const c = new OffscreenCanvas(W, H), g = c.getContext('2d', { willReadFrequently: true }); g.fillStyle = '#fff'; g.fillRect(0, 0, W, H); g.filter = 'blur(1.6px)'; draw(g); return g.getImageData(0, 0, W, H).data; };
        const A = px((g) => g.drawImage(a, x0, y0, w, h, 0, 0, W, H)), S = px((g) => g.drawImage(s, 0, 0, W, H));
        let bad = 0, sum = 0; for (let i = 0; i < A.length; i += 4) { const d = Math.max(Math.abs(A[i] - S[i]), Math.abs(A[i + 1] - S[i + 1]), Math.abs(A[i + 2] - S[i + 2])); sum += d; if (d > 40) bad++; }
        return { bad: bad / (A.length / 4), mean: sum / (A.length / 4) };
      }, { svg, src, x0, y0, w, h });
      rows.push({ n: pg.n, k, w: Math.round(w / K), h: Math.round(h / K), photo: pg.photo, bad: +r.bad.toFixed(4), mean: +r.mean.toFixed(1), kb: Math.round(svgs[k].length / 1024) });
    }
  }
  rows.sort((a, c) => c.bad - a.bad); fs.writeFileSync(path.join(out, id + '.json'), JSON.stringify(rows));
  const q = (f) => rows.map((r) => r.bad).sort((a, c) => a - c)[Math.floor(f * (rows.length - 1))];
  console.log(`${id}: ${rows.length} figures, differing share: median ${q(0.5)}, 90% ${q(0.9)}, worst ${rows.slice(0, 8).map((r) => `p${r.n}#${r.k} ${r.bad}`).join(', ')}`);
  await b.close();
})();
