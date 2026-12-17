import { useEffect } from 'react'
import { useSearchParams } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { Zap, FlaskConical } from 'lucide-react'
import toast from 'react-hot-toast'
import { FileDropzone } from '../components/ui/FileDropzone'
import { ProgressSteps } from '../components/ui/ProgressSteps'
import { SkeletonLoader } from '../components/ui/SkeletonLoader'
import { ResultsDashboard } from '../components/analysis/ResultsDashboard'
import { useAppStore } from '../store/appStore'
import { useAnalysis } from '../hooks/useAnalysis'
import { SAMPLE_RESUME, SAMPLE_JD } from '../utils/sampleData'

export default function AnalyzePage() {
  const [searchParams] = useSearchParams()
  const {
    resumeText, jdText, step, result, suggestions, errorMessage,
    setResumeText, setJdText, reset,
  } = useAppStore()
  const { run } = useAnalysis()

  // Auto-load demo if ?demo=true
  useEffect(() => {
    if (searchParams.get('demo') === 'true' && !resumeText && !jdText) {
      setResumeText(SAMPLE_RESUME)
      setJdText(SAMPLE_JD)
      toast.success('Sample data loaded! Click "Analyze" to run.')
    }
  }, []) // eslint-disable-line react-hooks/exhaustive-deps

  const loadSample = () => {
    setResumeText(SAMPLE_RESUME)
    setJdText(SAMPLE_JD)
    toast.success('Sample data loaded!')
  }

  const canAnalyze = resumeText.trim().length >= 50 && jdText.trim().length >= 50
  const isRunning = step === 'extracting' || step === 'matching' || step === 'generating'

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      <AnimatePresence mode="wait">
        {/* Input form */}
        {step === 'idle' || step === 'error' ? (
          <motion.div
            key="form"
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -16 }}
            className="space-y-6"
          >
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h1 className="font-display text-3xl font-bold text-slate-900 dark:text-white">
                  Analyze Your Resume
                </h1>
                <p className="text-slate-500 dark:text-slate-400 mt-1 text-sm">
                  Upload or paste your resume and the job description, then hit Analyze.
                </p>
              </div>
              <button onClick={loadSample} className="btn-secondary text-sm">
                <FlaskConical size={15} />
                Load Sample Data
              </button>
            </div>

            {step === 'error' && (
              <div className="rounded-xl bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-700/50 p-4 text-sm text-red-700 dark:text-red-300">
                {errorMessage}
              </div>
            )}

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <FileDropzone
                label="Your Resume"
                value={resumeText}
                onChange={setResumeText}
                placeholder="Paste your resume text here…"
              />
              <FileDropzone
                label="Job Description"
                value={jdText}
                onChange={setJdText}
                placeholder="Paste the job description here…"
              />
            </div>

            <div className="flex justify-center">
              <button
                onClick={() => run(resumeText, jdText)}
                disabled={!canAnalyze}
                className="btn-primary text-base px-10 py-4 disabled:opacity-40"
              >
                <Zap size={18} />
                Analyze Match
              </button>
            </div>

            {!canAnalyze && resumeText.length > 0 && jdText.length > 0 && (
              <p className="text-center text-xs text-slate-400">
                Both fields need at least 50 characters.
              </p>
            )}
          </motion.div>
        ) : isRunning ? (
          /* Progress steps */
          <motion.div
            key="progress"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="card p-8"
          >
            <ProgressSteps step={step} />
            <SkeletonLoader />
          </motion.div>
        ) : result ? (
          /* Results */
          <motion.div
            key="results"
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
          >
            <ResultsDashboard
              result={result}
              suggestions={suggestions}
              onReset={reset}
            />
          </motion.div>
        ) : null}
      </AnimatePresence>
    </main>
  )
}
