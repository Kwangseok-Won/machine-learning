// Element screenshots of every figure, desktop and phone (light), for a look at the layout, and a search for text
// drawn smaller than 12 px. usage (from the depth folder): node check/drive.js depth.html <empty scratch folder> check/look.js
module.exports = async (api) => {
  for (const [name, w, h, mobile] of [['d', 1280, 900, false], ['p', 400, 860, true]]) {
    await api.view(w, h, mobile, false);
    const figs = await api.ev('[...document.querySelectorAll("[data-fig]")].map((e) => e.dataset.fig)');
    for (const f of figs) await api.shotOf(`[data-fig="${f}"]`, `${name}_${f}`);
    api.note(name + ' sizes', await api.ev('[...document.querySelectorAll(".fig svg")].map((s) => s.getAttribute("viewBox")).join(" | ")'));
    api.note(name + ' small text', await api.ev(`(() => { const bad = []; for (const e of document.querySelectorAll('main *')) { if (!e.childNodes.length) continue; const own = [...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()); if (!own) continue; const fs = parseFloat(getComputedStyle(e).fontSize); const r = e.getBoundingClientRect(); const vb = e.ownerSVGElement ? e.ownerSVGElement.viewBox.baseVal.width / e.ownerSVGElement.getBoundingClientRect().width : 1; if (fs / vb < 11.95 && r.width > 0 && !e.closest('mjx-container')) bad.push(e.tagName + '.' + (e.getAttribute('class') || '') + ':' + (fs / vb).toFixed(1) + ':' + e.textContent.trim().slice(0, 12)); } return bad.slice(0, 12); })()`));
  }
};
