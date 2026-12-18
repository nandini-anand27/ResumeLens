import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Sparkles, ChevronDown, ArrowRight, FileText, User, Mail, Lightbulb } from 'lucide-react'
import type { SuggestionItem, SuggestionType } from '../../types'
import { cn } from '../../utils/helpers'

interface Props {
  suggestions: SuggestionItem[]
  llmUsed: boolean
}

const TYPE_CONFIG: Record<SuggestionType, { label: string; icon: typeof Sparkles; color: string }> = {
  keyword_tip:    { label: 'Keyword Tip',       icon: Lightbulb,  color: 'text-amber-500' },
  bullet_rewrite: { label: 'Bullet Rewrite',    icon: ArrowRight, color: 'text-indigo-500' },
  summary:        { label: 'Professional Summary', icon: User,    color: 'text-violet-500' },
  cover_letter:   { label: 'Cover Letter Opener', icon: Mail,     color: 'text-cyan-500' },
}

function SuggestionCard({ item }: { item: SuggestionItem }) {
  const [open, setOpen] = useState(false)
  const { label, icon: Icon, color } = TYPE_CONFIG[item.suggestion_type]

  return (
    <motion.div
      layout
      className="card overflow-hidden"
    >
      <button
        onClick={() => setOpen(!open)}
        className="w-full flex items-start gap-3 p-4 text-left hover:bg-slate-50 dark:hover:bg-slate-700/50 transition-colors"
      >
        <div className={cn('mt-0.5 flex-shrink-0', color)}>
          <Icon size={16} />
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-1">
            <span className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wide">
              {label}
            </span>
            {item.keyword && (
              <span className="badge-missing text-xs py-0.5">{item.keyword}</span>
            )}
          </div>
          <p className="text-sm text-slate-700 dark:text-slate-200 line-clamp-2">
            {item.suggested_text}
          </p>
        </div>
        <ChevronDown
          size={14}
          className={cn(
            'flex-shrink-0 mt-1 text-slate-400 transition-transform duration-200',
            open && 'rotate-180'
          )}
        />
      </button>

      <AnimatePresence>
        {open && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.2 }}
            className="overflow-hidden"
          >
            <div className="px-4 pb-4 border-t border-slate-100 dark:border-slate-700 pt-3 space-y-3">
              {item.original_text && (
                <div>
                  <p className="text-xs font-semibold text-slate-400 uppercase mb-1">Original</p>
                  <p className="text-sm text-slate-500 dark:text-slate-400 italic bg-slate-50 dark:bg-slate-700/50 rounded-lg p-3">
                    {item.original_text}
                  </p>
                </div>
              )}
              <div>
                <p className="text-xs font-semibold text-indigo-500 uppercase mb-1">Suggested</p>
                <p className="text-sm text-slate-700 dark:text-slate-200 bg-indigo-50 dark:bg-indigo-900/20 rounded-lg p-3 leading-relaxed">
                  {item.suggested_text}
                </p>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  )
}

export function SuggestionsPanel({ suggestions, llmUsed }: Props) {
  const groups: Partial<Record<SuggestionType, SuggestionItem[]>> = {}
  for (const s of suggestions) {
    if (!groups[s.suggestion_type]) groups[s.suggestion_type] = []
    groups[s.suggestion_type]!.push(s)
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-2">
        <Sparkles size={18} className="text-violet-500" />
        <h3 className="font-display font-semibold text-slate-900 dark:text-white">
          AI-Powered Suggestions
        </h3>
        {!llmUsed && (
          <span className="ml-2 text-xs bg-amber-100 dark:bg-amber-900/30 text-amber-700 dark:text-amber-300 px-2 py-0.5 rounded-full border border-amber-200 dark:border-amber-700/50">
            NLP-only mode
          </span>
        )}
      </div>

      {!llmUsed && (
        <div className="rounded-xl bg-amber-50 dark:bg-amber-900/20 border border-amber-200 dark:border-amber-700/50 p-4 text-sm text-amber-700 dark:text-amber-300">
          Add a free <a href="https://console.groq.com" target="_blank" rel="noopener noreferrer" className="underline font-semibold">Groq API key</a> and set{' '}
          <code className="font-mono bg-amber-100 dark:bg-amber-900/30 px-1 rounded">LLM_PROVIDER=groq</code> for AI-powered bullet rewrites, a tailored summary, and a cover letter opener.
          Groq is free and responds in under a second.
        </div>
      )}

      {(Object.keys(TYPE_CONFIG) as SuggestionType[]).map((type) => {
        const items = groups[type]
        if (!items?.length) return null
        return (
          <div key={type} className="space-y-2">
            <h4 className="text-xs font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider px-1">
              {TYPE_CONFIG[type].label}
            </h4>
            {items.map((item, i) => (
              <SuggestionCard key={i} item={item} />
            ))}
          </div>
        )
      })}

      {suggestions.length === 0 && (
        <div className="text-center py-8 text-slate-400 dark:text-slate-500">
          <FileText size={32} className="mx-auto mb-2 opacity-40" />
          <p>No suggestions generated.</p>
        </div>
      )}
    </div>
  )
}
