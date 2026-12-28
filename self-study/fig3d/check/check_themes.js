// Check actual WebGL pixels and the neighbouring axes in the built study pages.
// Run node check/check_themes.js [site URL]. With no URL, serve site/out or OUT.
'use strict';
const assert = require('node:assert/strict');
const { serve, launch } = require('../../site/check_preview/lib.js');

const pages = { dwa: 'score3d', cone: 'cone3d', ch13: 'potcut' };
const colors = {
  light: { paper: '#eef2f4', muted: '#4b5a66', ink: '#14202a' },
  dark: { paper: '#0e151a', muted: '#a2b1bb', ink: '#e5ecf0' },
  black: { paper: '#000000', muted: '#bdbdbd', ink: '#f5f5f5' },
  catppuccin: { paper: '#1e1e2e', muted: '#bac2de', ink: '#cdd6f4' },
};

// Read one corner of the canvas, including alpha. An empty buffer must not pass as Black.
function checkColors({ name, expected }) {
  const view = window.__fig3d.views[name];
  const pixel = document.createElement('canvas');
  pixel.width = pixel.height = 1;
  const context = pixel.getContext('2d');
  context.drawImage(view.canvas, 0, 0, 1, 1, 0, 0, 1, 1);
  const rgba = context.getImageData(0, 0, 1, 1).data;
  const hex = '#' + Array.from(rgba, (n) => n.toString(16).padStart(2, '0')).join('');
  if (hex !== expected.paper + 'ff') return false;
  const tick = view.el.querySelector('.fig3d-label.is-tick');
  context.fillStyle = getComputedStyle(tick).color;
  if (context.fillStyle !== expected.muted || getComputedStyle(tick).backgroundColor === 'rgba(0, 0, 0, 0)') return false;
  context.fillStyle = getComputedStyle(view.el.querySelector('.fig3d-label:not(.is-tick)')).color;
  if (context.fillStyle !== expected.ink) return false;
  const axis = document.querySelector(name === 'potcut' ? '#w-forces rect.frame' : '.fig .axis');
  if (!axis) return false;
  context.strokeStyle = getComputedStyle(axis).stroke;
  return context.strokeStyle === expected.muted;
}

async function check(browser, base, folder, name) {
  const page = await browser.newPage({ colorScheme: 'light', reducedMotion: 'reduce' });
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.addInitScript(() => { window.__FIG3D_TEST__ = true; });
  await page.goto(new URL(folder + '/', base).href, { waitUntil: 'domcontentloaded' });
  const figure = page.locator('.fig3d[data-fig="' + name + '"]');
  await figure.scrollIntoViewIfNeeded();
  await page.waitForFunction((key) => {
    const view = window.__fig3d?.views[key];
    return view?.ready && view.api.state?.().camera;
  }, name, { timeout: 60000 });
  const stage = figure.locator('.fig3d-stage');
  const canvas = await stage.locator('canvas').elementHandle();
  const camera = () => page.evaluate((key) => window.__fig3d.views[key].api.state().camera, name);
  const home = await camera();
  await stage.press('ArrowRight');
  const turned = await camera();
  assert.notDeepEqual(turned, home, name + ' keyboard rotation');

  // Keep the figure in view. An off-screen scene pauses its render loop.
  for (const mode of ['dark', 'black', 'catppuccin', 'light', 'system']) {
    await page.locator('.snav-theme select').selectOption(mode);
    for (const scheme of mode === 'system' ? ['dark', 'light'] : [mode]) {
      if (mode === 'system') await page.emulateMedia({ colorScheme: scheme });
      await stage.scrollIntoViewIfNeeded();
      await page.waitForFunction(checkColors, { name, expected: colors[scheme] }, { timeout: 10000 });
      assert.ok(await canvas.evaluate((el) => el.isConnected), name + ' canvas replaced');
      assert.deepEqual(await camera(), turned, name + ' camera changed in ' + mode);
      console.log(name, mode, scheme, 'OK');
    }
  }
  assert.deepEqual(errors, [], name + ' page errors');
  await page.close();
}

async function main() {
  const browser = await launch();
  const site = process.argv[2] ? { url: process.argv[2].replace(/\/?$/, '/') } : await serve(Number(process.env.PORT || 11487));
  try {
    for (const [folder, name] of Object.entries(pages)) await check(browser, site.url, folder, name);
  } finally {
    site.server?.close();
    await browser.close();
  }
}
main().catch((error) => { console.error(error); process.exitCode = 1; });
