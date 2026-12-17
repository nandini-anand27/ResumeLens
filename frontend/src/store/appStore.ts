import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import type { AnalyzeResponse, AnalysisStep, SuggestResponse } from '../types'

interface AppState {
  // Theme
  darkMode: boolean
  toggleDarkMode: () => void

  // Input
  resumeText: string
  jdText: string
  setResumeText: (t: string) => void
  setJdText: (t: string) => void

  // Analysis flow
  step: AnalysisStep
  setStep: (s: AnalysisStep) => void
  errorMessage: string
  setError: (msg: string) => void

  // Results
  result: AnalyzeResponse | null
  setResult: (r: AnalyzeResponse | null) => void
  suggestions: SuggestResponse | null
  setSuggestions: (s: SuggestResponse | null) => void

  // Reset
  reset: () => void
}

export const useAppStore = create<AppState>()(
  persist(
    (set) => ({
      darkMode: false,
      toggleDarkMode: () =>
        set((s) => {
          const next = !s.darkMode
          document.documentElement.classList.toggle('dark', next)
          return { darkMode: next }
        }),

      resumeText: '',
      jdText: '',
      setResumeText: (t) => set({ resumeText: t }),
      setJdText: (t) => set({ jdText: t }),

      step: 'idle',
      setStep: (step) => set({ step }),
      errorMessage: '',
      setError: (errorMessage) => set({ errorMessage, step: 'error' }),

      result: null,
      setResult: (result) => set({ result }),
      suggestions: null,
      setSuggestions: (suggestions) => set({ suggestions }),

      reset: () =>
        set({
          step: 'idle',
          result: null,
          suggestions: null,
          errorMessage: '',
          resumeText: '',
          jdText: '',
        }),
    }),
    {
      name: 'resumelens-state',
      partialize: (s) => ({ darkMode: s.darkMode }),
    }
  )
)
