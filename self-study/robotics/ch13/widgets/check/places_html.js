// The markup of one exercise place on the chapter page, from its fields in places.json.
// make_places.js writes the result into places.json ("html"), and test_widgets.js checks that they agree.
const esc = (str) => str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

export function renderPlace(p) {
  return [
    `<div class="widget ch13w" data-widget="${p.key}" id="w-${p.key}">`,
    `<div class="w-head"><b>${esc(p.title)}</b><span>${esc(p.sub)}</span></div>`,
    '<ol class="w-steps">',
    ...p.steps.map((step) => `<li>${step}</li>`),
    '</ol>',
    `<p class="w-fallback">${esc(p.fallback)}</p>`,
    '</div>',
  ].join('\n');
}
