import { useCallback } from 'react'
import toast from 'react-hot-toast'
import { analyzeTexts, getSuggestions } from '../utils/api'
import { useAppStore } from '../store/appStore'

export function useAnalysis() {
  const { setStep, setResult, setSuggestions, setError } = useAppStore()

  const run = useCallback(async (resumeText: string, jdText: string) => {
    try {
      // Step 1: extracting (UI feedback only – text already extracted)
      setStep('extracting')
      await new Promise((r) => setTimeout(r, 600))

      // Step 2: matching
      setStep('matching')
      const result = await analyzeTexts(resumeText, jdText)
      setResult(result)

      // Step 3: generating suggestions
      setStep('generating')
      const missingKeywords = result.keywords
        .filter((k) => k.status === 'missing')
        .slice(0, 10)
        .map((k) => k.term)

      const suggestions = await getSuggestions(
        resumeText,
        jdText,
        missingKeywords,
        result.analysis_id
      )
      setSuggestions(suggestions)

      setStep('done')
      toast.success('Analysis complete!')
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Analysis failed'
      setError(msg)
      toast.error(msg)
    }
  }, [setStep, setResult, setSuggestions, setError])

  return { run }
}
