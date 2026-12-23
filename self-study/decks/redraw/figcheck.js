// Draw every figure of redrawn/<id>.json in Chromium and compare it with the part of the page picture it stands for.
// usage: node figcheck.js <deck id> <folder with p<n>.png of the pages, 1920 px wide> <out dir>
// Prints the figures that differ most (the share of the pixels whose blurred gray differs by more than 40 levels) and those
// that lost the most (the share of what the page draws with nothing drawn near it in the figure: thin curves weigh little in
// the first number and count in full in the second).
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
        // lost: the share of the plainly drawn pixels of the page (other than its ground) with nothing drawn, however faint,
        // within 2 px in the figure
        const ink = (P, least) => { const n = {}; for (let i = 0; i < P.length; i += 4) { const k = (P[i] >> 4) << 8 | (P[i + 1] >> 4) << 4 | P[i + 2] >> 4; n[k] = (n[k] || 0) + 1; }
          const k = +Object.keys(n).reduce((x, y) => n[x] >= n[y] ? x : y), g = [(k >> 8 & 15) * 16 + 8, (k >> 4 & 15) * 16 + 8, (k & 15) * 16 + 8];
          const m = new Uint8Array(P.length / 4); for (let i = 0; i < m.length; i++) m[i] = Math.max(Math.abs(P[4 * i] - g[0]), Math.abs(P[4 * i + 1] - g[1]), Math.abs(P[4 * i + 2] - g[2])) > least ? 1 : 0; return m; };
        const IA = ink(A, 60), IS = ink(S, 16); let all = 0, lost = 0;
        for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { if (!IA[y * W + x]) continue; all++; let hit = 0;
          for (let v = Math.max(0, y - 2); v <= Math.min(H - 1, y + 2) && !hit; v++) for (let u = Math.max(0, x - 2); u <= Math.min(W - 1, x + 2); u++) if (IS[v * W + u]) { hit = 1; break; }
          if (!hit) lost++; }
        return { bad: bad / (A.length / 4), mean: sum / (A.length / 4), lost: all ? lost / all : 0 };
      }, { svg, src, x0, y0, w, h });
      rows.push({ n: pg.n, k, w: Math.round(w / K), h: Math.round(h / K), photo: pg.photo, bad: +r.bad.toFixed(4), mean: +r.mean.toFixed(1), lost: +r.lost.toFixed(3), kb: Math.round(svgs[k].length / 1024) });
    }
  }
  rows.sort((a, c) => c.bad - a.bad); fs.writeFileSync(path.join(out, id + '.json'), JSON.stringify(rows));
  const q = (f) => rows.map((r) => r.bad).sort((a, c) => a - c)[Math.floor(f * (rows.length - 1))];
  console.log(`${id}: ${rows.length} figures, differing share: median ${q(0.5)}, 90% ${q(0.9)}, worst ${rows.slice(0, 8).map((r) => `p${r.n}#${r.k} ${r.bad}`).join(', ')}`);
  const gone = [...rows].sort((a, c) => c.lost - a.lost).filter((r) => r.lost > 0.1).slice(0, 8);
  if (gone.length) console.log(`${id}: lost more than a tenth: ${gone.map((r) => `p${r.n}#${r.k} ${r.lost}`).join(', ')}`);
  await b.close();
})();
