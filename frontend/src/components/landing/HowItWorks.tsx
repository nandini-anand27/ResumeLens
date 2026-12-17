import { motion } from 'framer-motion'
import { Upload, Cpu, Sparkles } from 'lucide-react'

const STEPS = [
  {
    icon: Upload,
    step: '01',
    title: 'Upload your resume & JD',
    description:
      'Drag-and-drop a PDF, DOCX, or TXT — or paste text directly. Add the job description the same way.',
    color: 'from-indigo-500 to-violet-500',
  },
  {
    icon: Cpu,
    step: '02',
    title: 'NLP analysis runs instantly',
    description:
      'spaCy extracts skills and entities. TF-IDF + sentence embeddings score keyword and semantic alignment.',
    color: 'from-violet-500 to-purple-600',
  },
  {
    icon: Sparkles,
    step: '03',
    title: 'Get actionable suggestions',
    description:
      'See your ATS score, missing keywords highlighted in context, and AI-written bullet rewrites tailored to the role.',
    color: 'from-purple-500 to-cyan-500',
  },
]

export function HowItWorks() {
  return (
    <section className="py-20 bg-slate-50 dark:bg-slate-900/50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-14">
          <h2 className="font-display text-3xl sm:text-4xl font-bold text-slate-900 dark:text-white mb-3">
            How it works
          </h2>
          <p className="text-slate-500 dark:text-slate-400 max-w-xl mx-auto">
            Three steps from resume to actionable feedback.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 relative">
          {/* Connecting line (desktop) */}
          <div className="hidden md:block absolute top-10 left-1/6 right-1/6 h-px bg-gradient-to-r from-indigo-200 via-violet-200 to-cyan-200 dark:from-indigo-800 dark:via-violet-800 dark:to-cyan-800" />

          {STEPS.map(({ icon: Icon, step, title, description, color }, i) => (
            <motion.div
              key={step}
              initial={{ opacity: 0, y: 24 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.5, delay: i * 0.15 }}
              className="card p-6 flex flex-col items-center text-center gap-4"
            >
              <div className={`w-14 h-14 rounded-2xl bg-gradient-to-br ${color} flex items-center justify-center shadow-lg`}>
                <Icon size={22} className="text-white" />
              </div>
              <div>
                <span className="text-xs font-bold text-indigo-400 dark:text-indigo-500 tracking-widest">STEP {step}</span>
                <h3 className="font-display font-bold text-lg text-slate-900 dark:text-white mt-1">{title}</h3>
                <p className="text-sm text-slate-500 dark:text-slate-400 mt-2 leading-relaxed">{description}</p>
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  )
}
