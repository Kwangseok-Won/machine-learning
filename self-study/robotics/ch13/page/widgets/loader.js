// Mounts the chapter 13 exercises when the reader comes near them. The page holds one place per exercise,
// <div class="widget ch13w" data-widget="<key>"> with a heading, the numbered steps and a fallback paragraph;
// this script loads <key>.js only when its place is within about one screen of the view, so nothing of an
// exercise (script or data) loads before the reader reaches it.
const KEYS = new Set(['forces', 'search', 'trapezoid', 'timing', 'rule']);
const base = new URL('./', import.meta.url);

async function mount(place) {
  const key = place.dataset.widget;
  if (!KEYS.has(key) || place.dataset.mounted) return;
  place.dataset.mounted = 'loading';
  place.setAttribute('aria-busy', 'true');
  try {
    const ui = await import(new URL('ui.js', base).href);
    ui.injectStyle();
    const module = await import(new URL(`${key}.js`, base).href);
    await module.mount(place, { base });
    place.dataset.mounted = 'true';
  } catch (err) {
    place.dataset.mounted = 'failed';
    const note = place.querySelector('.w-fallback');
    if (note) note.textContent = '실습을 불러오지 못했습니다. 페이지를 새로 고쳐 보십시오.';
    console.error(`ch13 exercise ${key}:`, err);
  } finally {
    place.removeAttribute('aria-busy');
  }
}

const places = [...document.querySelectorAll('.widget[data-widget]')].filter((p) => KEYS.has(p.dataset.widget));
if ('IntersectionObserver' in window) {
  const watcher = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        watcher.unobserve(entry.target);
        mount(entry.target);
      }
    },
    { rootMargin: '600px 0px' },
  );
  for (const place of places) watcher.observe(place);
} else {
  for (const place of places) mount(place);
}
