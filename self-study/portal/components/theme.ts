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
  const [systemDark, setSystemDark] = useState(false)
  useEffect(() => {
    const media = window.matchMedia("(prefers-color-scheme: dark)")
    const syncScheme = () => setSystemDark(media.matches)
    const restore = () => {
      syncScheme()
      setTheme(loadTheme())
    }
    const sync = (event: StorageEvent) => {
      if (event.key === key || event.key === null) restore()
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
    dark: theme === "system" ? systemDark : theme !== "light",
    palette: theme === "black" || theme === "catppuccin" ? theme : undefined,
  }
}
