import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { ChevronDown } from 'lucide-react'
import { cn } from '../../utils/helpers'

const FAQS = [
  {
    q: 'Is my resume data stored anywhere?',
    a: 'Your resume text is processed entirely in memory. The full text is never written to disk or stored. Only a 500-character preview snippet and your scores are saved to the local SQLite database for the history feature.',
  },
  {
    q: 'Do I need an AI API key?',
    a: 'No. ResumeLens works in NLP-only mode without any API key — you still get the full ATS score, keyword gap analysis, and rule-based tips. Add an OpenAI or Anthropic key to unlock AI-powered bullet rewrites, a tailored summary, and a cover letter opener.',
  },
  {
    q: 'What file formats are supported?',
    a: 'PDF, DOCX, and plain TXT files up to 5 MB. You can also paste text directly into either input field.',
  },
  {
    q: 'How is the ATS score calculated?',
    a: 'The score is a weighted blend: 40% TF-IDF cosine similarity (keyword overlap), 40% sentence-embedding cosine similarity (semantic meaning), and 20% skills coverage from a curated dictionary. Weights are configurable via .env.',
  },
  {
    q: 'Can I run this locally without Docker?',
    a: 'Yes. Run `uvicorn app.main:app --reload` in the backend/ directory and `npm run dev` in frontend/. See the README for full setup instructions.',
  },
]

export function FAQ() {
  const [open, setOpen] = useState<number | null>(null)

  return (
    <section className="py-20 bg-slate-50 dark:bg-slate-900/50">
      <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-12">
          <h2 className="font-display text-3xl font-bold text-slate-900 dark:text-white mb-2">
            Frequently asked questions
          </h2>
        </div>

        <div className="space-y-3">
          {FAQS.map(({ q, a }, i) => (
            <div key={i} className="card overflow-hidden">
              <button
                onClick={() => setOpen(open === i ? null : i)}
                className="w-full flex items-center justify-between gap-4 p-5 text-left hover:bg-slate-50 dark:hover:bg-slate-700/50 transition-colors"
                aria-expanded={open === i}
              >
                <span className="font-medium text-slate-900 dark:text-white text-sm">{q}</span>
                <ChevronDown
                  size={16}
                  className={cn(
                    'flex-shrink-0 text-slate-400 transition-transform duration-200',
                    open === i && 'rotate-180'
                  )}
                />
              </button>
              <AnimatePresence>
                {open === i && (
                  <motion.div
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: 'auto', opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    transition={{ duration: 0.2 }}
                    className="overflow-hidden"
                  >
                    <p className="px-5 pb-5 text-sm text-slate-500 dark:text-slate-400 leading-relaxed border-t border-slate-100 dark:border-slate-700 pt-3">
                      {a}
                    </p>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
