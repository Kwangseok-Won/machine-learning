import { useEffect, useState } from "react"

export const themes = {
  system: "System",
  dark: "Dark",
  black: "Black",
  catppuccin: "Catppuccin",
  light: "Light",
}
type Theme = keyof typeof themes
const key = "robot-site-theme"
const brightnessKey = "robot-site-brightness"

function loadBrightness() {
  try {
    const level = Number(localStorage.getItem(brightnessKey))
    if (level >= 50 && level <= 125 && level % 5 === 0) return level
  } catch {
    // Storage may be unavailable in private browsing.
  }
  return 100
}

function choice(value: string | null): Theme {
  return value && Object.hasOwn(themes, value) ? (value as Theme) : "system"
}

// The dashboard, reader and same-origin course frame share one preference.
// Removing it must not resurrect an earlier portal-only choice.
function loadTheme(): Theme {
  try {
    const saved = localStorage.getItem(key)
    const legacy = localStorage.getItem("portal-theme")
    if (legacy === null) return choice(saved)
    const migrate = saved === null && (legacy === "dark" || legacy === "light")
    if (migrate) localStorage.setItem(key, legacy)
    localStorage.removeItem("portal-theme")
    return migrate ? legacy : choice(saved)
  } catch {
    return "system"
  }
}

export function useTheme() {
  const [theme, setTheme] = useState<Theme>("system")
  const [brightness, setBrightness] = useState(100)
  const [systemDark, setSystemDark] = useState(false)
  useEffect(() => {
    const media = window.matchMedia("(prefers-color-scheme: dark)")
    const syncScheme = () => setSystemDark(media.matches)
    const restore = () => {
      syncScheme()
      setTheme(loadTheme())
      setBrightness(loadBrightness())
    }
    const sync = (event: StorageEvent) => {
      if (event.key === key || event.key === null) setTheme(loadTheme())
      if (event.key === brightnessKey || event.key === null)
        setBrightness(loadBrightness())
    }
    const resume = (event: PageTransitionEvent) => {
      if (event.persisted) restore()
    }
    restore()
    media.addEventListener("change", syncScheme)
    window.addEventListener("storage", sync)
    window.addEventListener("pageshow", resume)
    return () => {
      media.removeEventListener("change", syncScheme)
      window.removeEventListener("storage", sync)
      window.removeEventListener("pageshow", resume)
    }
  }, [])
  useEffect(() => {
    if (brightness === 100) return
    const { style } = document.documentElement
    style.setProperty("--portal-brightness", `brightness(${brightness}%)`)
    return () => {
      style.removeProperty("--portal-brightness")
    }
  }, [brightness])
  function adjustBrightness(level: number) {
    setBrightness(level)
    try {
      if (level === 100) localStorage.removeItem(brightnessKey)
      else localStorage.setItem(brightnessKey, String(level))
    } catch {
      // Retain the selection for the current page.
    }
  }
  function choose(value: string) {
    const next = choice(value)
    setTheme(next)
    try {
      if (next === "system") localStorage.removeItem(key)
      else localStorage.setItem(key, next)
    } catch {
      // The current page can still change theme with storage disabled.
    }
  }
  return {
    theme,
    choose,
    brightness,
    adjustBrightness,
    dark: theme === "system" ? systemDark : theme !== "light",
    palette: theme === "black" || theme === "catppuccin" ? theme : undefined,
  }
}
