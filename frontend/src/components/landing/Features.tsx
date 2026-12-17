import { motion } from 'framer-motion'
import { Target, Zap, BarChart3, Lightbulb, Shield, History } from 'lucide-react'

const FEATURES = [
  {
    icon: Target,
    title: 'ATS-Style Scoring',
    description: 'Weighted blend of TF-IDF, semantic similarity, and skills coverage gives you a single 0–100 score recruiters care about.',
    color: 'bg-indigo-50 dark:bg-indigo-900/20 text-indigo-600 dark:text-indigo-400',
  },
  {
    icon: Zap,
    title: 'Keyword Gap Analysis',
    description: 'Every keyword classified as matched (green), missing (red), or partial (amber) — ranked by importance so you fix what matters most.',
    color: 'bg-violet-50 dark:bg-violet-900/20 text-violet-600 dark:text-violet-400',
  },
  {
    icon: Lightbulb,
    title: 'AI Bullet Rewrites',
    description: 'Weak bullet points rewritten in STAR/impact format, aligned to the specific JD. Powered by GPT-4o-mini or Claude Haiku.',
    color: 'bg-amber-50 dark:bg-amber-900/20 text-amber-600 dark:text-amber-400',
  },
  {
    icon: BarChart3,
    title: 'Visual Dashboard',
    description: 'Animated score gauge, radar chart across four dimensions, and filterable keyword chips with JD context on hover.',
    color: 'bg-emerald-50 dark:bg-emerald-900/20 text-emerald-600 dark:text-emerald-400',
  },
  {
    icon: History,
    title: 'Analysis History',
    description: 'Every run is persisted to SQLite. Revisit past analyses, compare scores over time, and track your improvements.',
    color: 'bg-cyan-50 dark:bg-cyan-900/20 text-cyan-600 dark:text-cyan-400',
  },
  {
    icon: Shield,
    title: 'Privacy First',
    description: 'Resumes are processed in memory and never stored as files. Only a 500-character snippet is saved for display purposes.',
    color: 'bg-rose-50 dark:bg-rose-900/20 text-rose-600 dark:text-rose-400',
  },
]

export function Features() {
  return (
    <section className="py-20">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-14">
          <h2 className="font-display text-3xl sm:text-4xl font-bold text-slate-900 dark:text-white mb-3">
            Everything you need to land the role
          </h2>
          <p className="text-slate-500 dark:text-slate-400 max-w-xl mx-auto">
            ResumeLens combines classical NLP with modern AI to give you precise, actionable feedback.
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {FEATURES.map(({ icon: Icon, title, description, color }, i) => (
            <motion.div
              key={title}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.4, delay: i * 0.08 }}
              className="card p-6 group hover:shadow-md transition-shadow"
            >
              <div className={`w-10 h-10 rounded-xl ${color} flex items-center justify-center mb-4`}>
                <Icon size={18} />
              </div>
              <h3 className="font-display font-semibold text-slate-900 dark:text-white mb-2">{title}</h3>
              <p className="text-sm text-slate-500 dark:text-slate-400 leading-relaxed">{description}</p>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  )
}
