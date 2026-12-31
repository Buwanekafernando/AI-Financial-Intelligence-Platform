import { createContext, useContext, useLayoutEffect, useState, useSyncExternalStore, type ReactNode } from 'react'
import { Moon, Sun, Monitor } from 'lucide-react'

const options = { Light: Sun, Dark: Moon, System: Monitor }
type Choice = 'light' | 'dark' | 'system'
const key = 'fintrix.theme'
function initial(): Choice {
  try {
    const saved = localStorage.getItem(key)
    if (saved === 'light' || saved === 'dark') return saved
  } catch { /* Storage is optional. */ }
  return 'system'
}
const media = window.matchMedia?.('(prefers-color-scheme: dark)')
function subscribe(update: () => void) {
  media?.addEventListener('change', update)
  return () => media?.removeEventListener('change', update)
}
const Theme = createContext({ choice: initial(), dark: false, select: (() => {}) as (choice: Choice) => void })

export function ThemeProvider({ children }: { children: ReactNode }) {
  const [choice, setChoice] = useState(initial)
  const prefersDark = useSyncExternalStore(subscribe, () => media?.matches ?? false)
  const dark = choice === 'system' ? prefersDark : choice === 'dark'
  useLayoutEffect(() => {
    document.documentElement.dataset.theme = dark ? 'dark' : 'light'
  }, [dark])
  function select(value: Choice) {
    setChoice(value)
    try { localStorage.setItem(key, value) } catch { /* Keep in memory. */ }
  }
  return <Theme.Provider value={{ choice, dark, select }}>{children}</Theme.Provider>
}

export function useTheme() { return useContext(Theme) }

export function ThemeToggle() {
  const { choice, select } = useTheme()
  return <div className="theme" role="group" aria-label="Appearance">
    {Object.entries(options).map(([label, Icon]) => {
      const value = label.toLowerCase() as Choice
      return <button key={label} aria-label={label} title={label} aria-pressed={choice === value}
        onClick={() => select(value)}><Icon size={17} aria-hidden /><span className="hidden sm:inline">{label}</span></button>
    })}
  </div>
}

