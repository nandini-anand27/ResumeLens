import { motion } from 'framer-motion'
import { Check, FileSearch, Cpu, Sparkles } from 'lucide-react'
import type { AnalysisStep } from '../../types'
import { cn } from '../../utils/helpers'

const STEPS = [
  { id: 'extracting', label: 'Extracting',  sublabel: 'Cleaning text',          icon: FileSearch },
  { id: 'matching',   label: 'Analysing',   sublabel: 'NLP + embeddings',        icon: Cpu },
  { id: 'generating', label: 'Generating',  sublabel: 'AI suggestions',          icon: Sparkles },
] as const

function stepIndex(step: AnalysisStep): number {
  const map: Record<string, number> = {
    extracting: 0, matching: 1, generating: 2, done: 3,
  }
  return map[step] ?? -1
}

export function ProgressSteps({ step }: { step: AnalysisStep }) {
  const current = stepIndex(step)

  const statusText: Partial<Record<AnalysisStep, string>> = {
    extracting: 'Cleaning and preprocessing your text…',
    matching:   'Computing TF-IDF and semantic similarity…',
    generating: 'Calling AI for tailored suggestions…',
  }

  return (
    <div className="flex flex-col items-center gap-10 py-10">

      {/* Step row — each step is a fixed-width column so labels never overlap */}
      <div className="flex items-start justify-center gap-0 w-full max-w-sm">
        {STEPS.map(({ id, label, sublabel, icon: Icon }, i) => {
          const done   = current > i
          const active = current === i

          return (
            <div key={id} className="flex flex-col items-center flex-1">

              {/* Circle + connector row */}
              <div className="relative flex items-center w-full justify-center">
                {/* Left connector */}
                {i > 0 && (
                  <div className={cn(
                    'absolute right-1/2 top-5 h-0.5 w-1/2',
                    current > i - 1
                      ? 'bg-indigo-500'
                      : 'bg-slate-200 dark:bg-slate-700'
                  )} />
                )}
                {/* Right connector */}
                {i < STEPS.length - 1 && (
                  <div className={cn(
                    'absolute left-1/2 top-5 h-0.5 w-1/2',
                    done ? 'bg-indigo-500' : 'bg-slate-200 dark:bg-slate-700'
                  )} />
                )}

                {/* Circle */}
                <motion.div
                  className={cn(
                    'relative z-10 w-10 h-10 rounded-full flex items-center justify-center border-2 transition-all duration-300',
                    done
                      ? 'bg-indigo-600 border-indigo-600 text-white shadow-md shadow-indigo-500/30'
                      : active
                      ? 'bg-white dark:bg-slate-800 border-indigo-500 text-indigo-600 dark:text-indigo-400'
                      : 'bg-white dark:bg-slate-800 border-slate-200 dark:border-slate-700 text-slate-400'
                  )}
                  animate={active ? { scale: [1, 1.12, 1] } : {}}
                  transition={{ repeat: Infinity, duration: 1.4, ease: 'easeInOut' }}
                >
                  {done ? <Check size={15} /> : <Icon size={15} />}
                </motion.div>
              </div>

              {/* Labels below circle — fixed block so they don't overflow */}
              <div className="mt-2 text-center px-1">
                <p className={cn(
                  'text-xs font-semibold leading-tight',
                  active
                    ? 'text-indigo-600 dark:text-indigo-400'
                    : done
                    ? 'text-slate-600 dark:text-slate-300'
                    : 'text-slate-400 dark:text-slate-500'
                )}>
                  {label}
                </p>
                <p className="text-[10px] text-slate-400 dark:text-slate-500 leading-tight mt-0.5">
                  {sublabel}
                </p>
              </div>
            </div>
          )
        })}
      </div>

      {/* Animated status line */}
      <motion.p
        key={step}
        initial={{ opacity: 0, y: 5 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3 }}
        className="text-sm text-slate-500 dark:text-slate-400 text-center"
      >
        {statusText[step] ?? ''}
      </motion.p>
    </div>
  )
}
