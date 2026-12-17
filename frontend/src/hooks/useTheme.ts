import { useEffect } from 'react'
import { useAppStore } from '../store/appStore'

/** Syncs the dark class on <html> with persisted store state on mount. */
export function useThemeSync() {
  const darkMode = useAppStore((s) => s.darkMode)
  useEffect(() => {
    document.documentElement.classList.toggle('dark', darkMode)
  }, [darkMode])
}
