import { motion } from 'framer-motion'
import { Link } from 'react-router-dom'
import { ArrowRight, Zap } from 'lucide-react'
import { ScoreGauge } from '../ui/ScoreGauge'

export function Hero() {
  return (
    <section className="relative overflow-hidden py-20 sm:py-32">
      {/* Background blobs */}
      <div className="absolute inset-0 -z-10 overflow-hidden">
        <div className="absolute -top-40 -right-32 w-96 h-96 rounded-full bg-indigo-200/40 dark:bg-indigo-900/20 blur-3xl" />
        <div className="absolute -bottom-20 -left-20 w-80 h-80 rounded-full bg-violet-200/40 dark:bg-violet-900/20 blur-3xl" />
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-64 h-64 rounded-full bg-cyan-100/30 dark:bg-cyan-900/10 blur-3xl" />
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
          {/* Copy */}
          <motion.div
            initial={{ opacity: 0, x: -30 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.7, ease: 'easeOut' }}
            className="space-y-6"
          >
            <div className="inline-flex items-center gap-2 bg-indigo-50 dark:bg-indigo-900/30 border border-indigo-200 dark:border-indigo-700/50 text-indigo-700 dark:text-indigo-300 text-sm font-medium px-3 py-1.5 rounded-full">
              <Zap size={13} />
              NLP + Generative AI powered
            </div>

            <h1 className="font-display text-5xl sm:text-6xl font-extrabold leading-tight text-slate-900 dark:text-white">
              Know exactly how well your resume{' '}
              <span className="text-gradient dark:text-gradient-dark">fits the job.</span>
            </h1>

            <p className="text-lg text-slate-600 dark:text-slate-300 leading-relaxed max-w-lg">
              ResumeLens scores your resume against any job description, pinpoints missing keywords,
              and generates AI-tailored suggestions — in seconds.
            </p>

            <div className="flex flex-wrap gap-3">
              <Link to="/analyze" className="btn-primary text-base px-8 py-4">
                Analyze Your Resume
                <ArrowRight size={18} />
              </Link>
              <Link to="/analyze?demo=true" className="btn-secondary text-base px-8 py-4">
                Try Demo
              </Link>
            </div>

            <p className="text-xs text-slate-400 dark:text-slate-500">
              Your resume is processed in memory and never stored as a file.
            </p>
          </motion.div>

          {/* Animated mock score gauge */}
          <motion.div
            initial={{ opacity: 0, scale: 0.85 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.8, ease: 'easeOut', delay: 0.2 }}
            className="flex justify-center"
          >
            <div className="card-glass p-10 shadow-2xl shadow-indigo-500/10 dark:shadow-indigo-900/30 animate-float">
              <ScoreGauge score={82} size={200} />
              <div className="mt-6 space-y-3 w-56">
                {[
                  { label: 'Skills match', pct: 88 },
                  { label: 'Keyword coverage', pct: 76 },
                  { label: 'Semantic fit', pct: 83 },
                ].map(({ label, pct }) => (
                  <div key={label}>
                    <div className="flex justify-between text-xs mb-1">
                      <span className="text-slate-500 dark:text-slate-400">{label}</span>
                      <span className="font-bold text-indigo-600 dark:text-indigo-400">{pct}%</span>
                    </div>
                    <div className="h-1.5 rounded-full bg-slate-100 dark:bg-slate-700">
                      <motion.div
                        className="h-full rounded-full bg-gradient-to-r from-indigo-500 to-violet-500"
                        initial={{ width: 0 }}
                        animate={{ width: `${pct}%` }}
                        transition={{ duration: 1.2, ease: 'easeOut', delay: 0.5 }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </motion.div>
        </div>
      </div>
    </section>
  )
}
