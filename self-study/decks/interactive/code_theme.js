// A shared palette for the editor, the terminal shadow tree and overflow text.
// ANSI order is black, red, green, yellow, blue, magenta, cyan, white, then
// their bright variants. Use readable neutrals at both ends of the scale.
export const palettes = {
  light: {
    name: "light",
    background: "#ffffff",
    foreground: "#14202a",
    gutter: "#eef2f4",
    muted: "#4b5a66",
    rule: "#c9d3d9",
    activeLine: "#e8f4fa",
    accent: "#0f607f",
    cursor: "#005f99",
    selection: "#bdddf5",
    selectionInactive: "#d4e3ee",
    error: "#a21d35",
    ansi: [
      "#14202a",
      "#992139",
      "#145631",
      "#734505",
      "#184b97",
      "#733581",
      "#005963",
      "#384853",
      "#4b5a66",
      "#aa1929",
      "#005a44",
      "#8a3900",
      "#2345ae",
      "#87305e",
      "#005577",
      "#2a3a45",
    ],
  },
  dark: {
    name: "dark",
    background: "#0e151a",
    foreground: "#e5ecf0",
    gutter: "#162028",
    muted: "#aabcc7",
    rule: "#33424d",
    activeLine: "#182a35",
    accent: "#5cc2e0",
    cursor: "#73ddf7",
    selection: "#24475d",
    selectionInactive: "#293942",
    error: "#ffaaa5",
    ansi: [
      "#aabcc7",
      "#ffaaa5",
      "#9cdb9c",
      "#f2cf7b",
      "#92c5ff",
      "#dbaff8",
      "#7bddd5",
      "#e5ecf0",
      "#bbced8",
      "#ffb9bb",
      "#b6efad",
      "#ffba87",
      "#a9d8ff",
      "#f3b6de",
      "#a2f2ee",
      "#ffffff",
    ],
  },
  black: {
    name: "black",
    background: "#000000",
    foreground: "#f5f5f5",
    gutter: "#101010",
    muted: "#bdbdbd",
    rule: "#414141",
    activeLine: "#121e25",
    accent: "#7dd3fc",
    cursor: "#78e5ff",
    selection: "#174763",
    selectionInactive: "#20333e",
    error: "#ff989e",
    ansi: [
      "#bdbdbd",
      "#ff989e",
      "#8cfaab",
      "#ffda72",
      "#91caff",
      "#e6acff",
      "#60e8db",
      "#f5f5f5",
      "#d2d2d2",
      "#ffb3be",
      "#afffcc",
      "#ffbc88",
      "#b0dcff",
      "#ffb2e9",
      "#9efbff",
      "#ffffff",
    ],
  },
  catppuccin: {
    name: "catppuccin",
    background: "#1e1e2e",
    foreground: "#cdd6f4",
    gutter: "#181825",
    muted: "#bac2de",
    rule: "#585b70",
    activeLine: "#29293e",
    accent: "#cba6f7",
    cursor: "#f5e0dc",
    selection: "#3b3958",
    selectionInactive: "#36364e",
    error: "#f38ba8",
    ansi: [
      "#bac2de",
      "#f38ba8",
      "#a6e3a1",
      "#f9e2af",
      "#89b4fa",
      "#cba6f7",
      "#94e2d5",
      "#cdd6f4",
      "#a6adc8",
      "#eba0ac",
      "#b3f5b1",
      "#fab387",
      "#b4befe",
      "#f5c2e7",
      "#89dceb",
      "#f5e0dc",
    ],
  },
}

// The site stamps Black and Catppuccin as dark for legacy components.
// An unstamped page follows the OS, including live changes to its appearance.
export function resolvePalette({ theme, palette }, prefersDark) {
  if (theme === "dark" && (palette === "black" || palette === "catppuccin"))
    return palettes[palette]
  return theme === "dark" || (theme !== "light" && prefersDark)
    ? palettes.dark
    : palettes.light
}

const subscribers = new Set()
let scheme, previous

export function currentPalette() {
  scheme ??= matchMedia("(prefers-color-scheme: dark)")
  return resolvePalette(document.documentElement.dataset, scheme.matches)
}

function refresh() {
  const next = currentPalette()
  if (next === previous) return
  previous = next
  for (const update of subscribers) update(next)
}

export function watchPalette(update) {
  if (!subscribers.size) {
    previous = currentPalette()
    scheme.addEventListener("change", refresh)
    new MutationObserver(refresh).observe(document.documentElement, {
      attributeFilter: ["data-theme", "data-palette"],
    })
  }
  subscribers.add(update)
}
