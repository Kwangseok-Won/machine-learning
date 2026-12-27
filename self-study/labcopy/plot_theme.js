// Site-only view adapter for the classroom archive. Keep the simulation, plot
// data, legend hit boxes, camera and playback clock under the lab's control.
(() => {
  'use strict';
  const root = document.documentElement;
  const scheme = matchMedia('(prefers-color-scheme: dark)');
  const surfaces = new WeakSet();
  const labels = new WeakMap();
  const originalColors = new WeakMap();

  // Keys are the CSS colors used by plot.js, auto.js and the four live scenes.
  // Keep the hue of a series consistent across the line, notes and 3D label.
  const series = {
    //             Light      Dark       Black      Catppuccin
    '#0E6B70': ['#086369', '#5FD5CB', '#64E5D8', '#94E2D5'],
    '#B07800': ['#855500', '#F5C969', '#FFD45B', '#F9E2AF'],
    '#3D6FB6': ['#2A58A3', '#83B3FF', '#85BEFF', '#89B4FA'],
    '#B23A48': ['#AA283F', '#FF8995', '#FF909B', '#F38BA8'],
    '#5B8C3A': ['#406B27', '#A4D68A', '#AEED89', '#A6E3A1'],
    '#7B2D8E': ['#732B8B', '#D5A3F2', '#E1ACFF', '#CBA6F7'],
    '#D9822B': ['#9B4713', '#FFA870', '#FFB380', '#FAB387'],
    '#2A9D8F': ['#006D52', '#75E3AB', '#70FABB', '#74C7EC'],
    '#8E5A2B': ['#834F26', '#E4B69A', '#F1BB95', '#F2CDCD'],
    '#C2185B': ['#A61353', '#FD95C4', '#FF99D3', '#F5C2E7'],
    '#1F4E79': ['#1F4E79', '#9BCEEC', '#AAD9FF', '#B4BEFE'],
  };

  function palette() {
    const css = getComputedStyle(root);
    const token = name => css.getPropertyValue('--snav-' + name).trim();
    const dark = root.dataset.theme ? root.dataset.theme === 'dark' : scheme.matches;
    const index = root.dataset.palette === 'catppuccin' ? 3 :
      root.dataset.palette === 'black' ? 2 : dark ? 1 : 0;
    const paper = token('soft'), ink = token('ink'), ticks = token('muted');
    const grid = ['#C4CFD5', '#364853', '#303337', '#494A61'][index];
    const colors = new Map([
      ['#F2F5F4', paper], ['#1C2629', ink], ['#fff', paper],
      ['#56656A', ticks], ['#9AA0A6', ticks], ['#D99', series['#B23A48'][index]],
      ['#E3E6E5', grid], ['#E0E4E3', grid],
      ['rgba(255,255,255,0.85)', paper], ['rgba(255,255,255,0.9)', paper],
      ['rgba(28,38,41,0.35)', ticks + 'B8'],
      ['rgba(14,107,112,0.08)', series['#0E6B70'][index] + '1A'],
    ]);
    for (const [name, values] of Object.entries(series)) colors.set(name, values[index]);
    return { paper, ink, ticks, grid, color: value => colors.get(value) ?? value };
  }
  let paint = palette();

  // Only the 2D contexts returned to the lab's plot and overlay renderers are
  // adapted. Do not patch browser prototypes or process each pixel per frame.
  function bindCanvas(canvas) {
    if (surfaces.has(canvas)) return;
    const context = canvas.getContext('2d');
    for (const key of ['fillStyle', 'strokeStyle']) {
      const native = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(context), key);
      if (!native?.set) continue;
      Object.defineProperty(context, key, {
        configurable: true,
        get: () => native.get.call(context),
        set: value => native.set.call(context, paint.color(value)),
      });
    }
    if (canvas.closest('#plots')) {
      // The archive positions titles at the left edge of the plotting area.
      // Use the full card width when the original title would be cut off.
      const drawText = context.fillText.bind(context);
      context.fillText = (text, x, y, ...rest) => {
        if (text && text === canvas._lastOpt?.title && x + context.measureText(text).width > canvas.clientWidth) {
          drawText(text, 6, y, Math.max(1, canvas.clientWidth - 12));
        } else drawText(text, x, y, ...rest);
      };
    }
    surfaces.add(canvas);
  }

  function updateExtra(item) {
    const label = labels.get(item);
    if (label) {
      // Repaint the existing sprite texture. The archive already measured its font and scale.
      const texture = item.material.map;
      const canvas = texture.image;
      const g = canvas.getContext('2d');
      g.clearRect(0, 0, canvas.width, canvas.height);
      g.fillStyle = paint.paper;
      g.beginPath();
      g.roundRect(4, 4, canvas.width - 8, canvas.height - 8, 24);
      g.fill();
      g.fillStyle = paint.color(label.color);
      g.fillText(label.text, canvas.width / 2, canvas.height / 2 + 4);
      texture.needsUpdate = true;
    } else if (item.isLine || item.material?.isMeshBasicMaterial) {
      // Spring, reference rods and vertical marks. Leave the MuJoCo model alone.
      const color = item.material.color;
      if (!originalColors.has(item)) originalColors.set(item, '#' + color.getHexString().toUpperCase());
      color.set(paint.color(originalColors.get(item)));
    }
  }

  function updateWorld(viewer, THREE) {
    viewer.scene.background.set(paint.paper);
    for (const helper of viewer.scene.children) {
      if (helper.type === 'AxesHelper') {
        helper.setColors(paint.color('#B23A48'), paint.color('#5B8C3A'), paint.color('#3D6FB6'));
      } else if (helper.type === 'GridHelper') {
        // GridHelper stores pairs of endpoints in local XZ space, before the floor rotation.
        const { position, color } = helper.geometry.attributes;
        const minor = new THREE.Color(paint.grid), major = new THREE.Color(paint.ticks);
        for (let i = 0; i < position.count; i += 2) {
          const center = (position.getX(i) === 0 && position.getX(i + 1) === 0) ||
            (position.getZ(i) === 0 && position.getZ(i + 1) === 0);
          const c = center ? major : minor;
          color.setXYZ(i, c.r, c.g, c.b);
          color.setXYZ(i + 1, c.r, c.g, c.b);
        }
        color.needsUpdate = true;
      }
    }
    viewer.extras.children.forEach(updateExtra);
  }

  function followTheme(viewer, THREE) {
    function refresh() {
      paint = palette();
      if (!viewer.extras || !viewer.scene?.background?.isColor) return;
      updateWorld(viewer, THREE);
      // Paused simulations have no next frame to redraw their plots.
      const state = window.__app;
      if (!state?.result || state.viewer !== viewer) return;
      const { scene, result, view, t, mujoco } = state;
      if (view?.cv) scene.view.frame(viewer, mujoco, result, view, t);
      scene.view.plots(document.getElementById('plots'), result, view, t);
    }
    viewer.extras?.addEventListener('childadded', event => updateExtra(event.child));
    new MutationObserver(refresh).observe(root, {
      attributes: true, attributeFilter: ['data-theme', 'data-palette'],
    });
    scheme.addEventListener('change', refresh);
    refresh();
  }

  window.courseLabView = (path, mod) => {
    if (path === 'plot.js' && mod.drawPlot) {
      return { ...mod, drawPlot(canvas, options) {
        bindCanvas(canvas);
        return mod.drawPlot(canvas, options);
      }};
    }
    if (path !== 'engine.js' || !mod.Viewer || !mod.THREE) return mod;
    return {
      ...mod,
      Viewer: class extends mod.Viewer {
        constructor(container) {
          super(container);
          followTheme(this, mod.THREE);
        }
        overlay() {
          const canvas = super.overlay();
          bindCanvas(canvas);
          return canvas;
        }
      },
      makeLabel(text, color = '#1C2629', scale) {
        const label = mod.makeLabel(text, color, scale);
        labels.set(label, {text, color});
        return label;
      },
    };
  };
})();
