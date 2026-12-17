import { motion } from 'framer-motion'
import { Check, FileSearch, Cpu, Sparkles } from 'lucide-react'
import type { AnalysisStep } from '../../types'
import { cn } from '../../utils/helpers'

const STEPS = [
  { id: 'extracting', label: 'Extracting text', icon: FileSearch },
  { id: 'matching',   label: 'Running NLP analysis', icon: Cpu },
  { id: 'generating', label: 'Generating suggestions', icon: Sparkles },
] as const

function stepIndex(step: AnalysisStep): number {
  const map: Record<string, number> = {
    extracting: 0, matching: 1, generating: 2, done: 3,
  }
  return map[step] ?? -1
}

export function ProgressSteps({ step }: { step: AnalysisStep }) {
  const current = stepIndex(step)

  return (
    <div className="flex flex-col items-center gap-8 py-12">
      <div className="relative flex flex-col sm:flex-row items-start sm:items-center gap-6 sm:gap-0">
        {STEPS.map(({ id, label, icon: Icon }, i) => {
          const done = current > i
          const active = current === i
          return (
            <div key={id} className="flex sm:flex-col items-center gap-3 sm:gap-2 relative">
              {/* Connector line */}
              {i < STEPS.length - 1 && (
                <div className="hidden sm:block absolute left-1/2 top-5 w-full h-0.5 bg-slate-200 dark:bg-slate-700" />
              )}

              {/* Circle */}
              <motion.div
                className={cn(
                  'relative z-10 w-10 h-10 rounded-full flex items-center justify-center border-2 transition-all duration-300',
                  done
                    ? 'bg-indigo-600 border-indigo-600 text-white'
                    : active
                    ? 'bg-white dark:bg-slate-800 border-indigo-500 text-indigo-600 dark:text-indigo-400'
                    : 'bg-white dark:bg-slate-800 border-slate-200 dark:border-slate-700 text-slate-400'
                )}
                animate={active ? { scale: [1, 1.1, 1] } : {}}
                transition={{ repeat: Infinity, duration: 1.5 }}
              >
                {done ? <Check size={16} /> : <Icon size={16} />}
              </motion.div>

              {/* Label */}
              <span
                className={cn(
                  'text-sm font-medium whitespace-nowrap sm:absolute sm:top-12 sm:-translate-x-1/2 sm:left-1/2',
                  active ? 'text-indigo-600 dark:text-indigo-400' : 'text-slate-500 dark:text-slate-400'
                )}
              >
                {label}
              </span>
            </div>
          )
        })}
      </div>

      {/* Animated status text */}
      <motion.p
        key={step}
        initial={{ opacity: 0, y: 6 }}
        animate={{ opacity: 1, y: 0 }}
        className="text-slate-500 dark:text-slate-400 text-sm mt-4"
      >
        {step === 'extracting' && 'Cleaning and preprocessing text…'}
        {step === 'matching' && 'Computing TF-IDF and semantic similarity…'}
        {step === 'generating' && 'Calling AI for tailored suggestions…'}
      </motion.p>
    </div>
  )
}
