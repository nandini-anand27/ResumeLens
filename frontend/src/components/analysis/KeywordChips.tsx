import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { CheckCircle2, XCircle, AlertCircle, ChevronDown, ChevronUp } from 'lucide-react'
import type { KeywordResult, KeywordStatus } from '../../types'
import { cn } from '../../utils/helpers'

interface Props {
  keywords: KeywordResult[]
}

const STATUS_CONFIG: Record<KeywordStatus, { label: string; icon: typeof CheckCircle2; className: string }> = {
  matched: { label: 'Matched',  icon: CheckCircle2, className: 'badge-matched' },
  missing: { label: 'Missing',  icon: XCircle,      className: 'badge-missing' },
  partial: { label: 'Partial',  icon: AlertCircle,  className: 'badge-partial' },
}

type Filter = 'all' | KeywordStatus

export function KeywordChips({ keywords }: Props) {
  const [filter, setFilter] = useState<Filter>('all')
  const [expanded, setExpanded] = useState<string | null>(null)
  const [showAll, setShowAll] = useState(false)

  const filtered = filter === 'all' ? keywords : keywords.filter((k) => k.status === filter)
  const visible = showAll ? filtered : filtered.slice(0, 30)

  const counts = {
    matched: keywords.filter((k) => k.status === 'matched').length,
    missing: keywords.filter((k) => k.status === 'missing').length,
    partial: keywords.filter((k) => k.status === 'partial').length,
  }

  return (
    <div className="space-y-4">
      {/* Filter tabs */}
      <div className="flex flex-wrap gap-2">
        {(['all', 'missing', 'partial', 'matched'] as const).map((f) => (
          <button
            key={f}
            onClick={() => setFilter(f)}
            className={cn(
              'px-3 py-1.5 rounded-lg text-xs font-semibold transition-all duration-150',
              filter === f
                ? 'bg-indigo-600 text-white shadow-sm shadow-indigo-500/30'
                : 'bg-slate-100 dark:bg-slate-700 text-slate-600 dark:text-slate-300 hover:bg-slate-200 dark:hover:bg-slate-600'
            )}
          >
            {f === 'all' ? `All (${keywords.length})` : `${STATUS_CONFIG[f].label} (${counts[f]})`}
          </button>
        ))}
      </div>

      {/* Chips */}
      <div className="flex flex-wrap gap-2">
        <AnimatePresence mode="popLayout">
          {visible.map((kw) => {
            const { icon: Icon, className } = STATUS_CONFIG[kw.status]
            const isOpen = expanded === kw.term
            return (
              <motion.div
                key={kw.term}
                layout
                initial={{ opacity: 0, scale: 0.8 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.8 }}
                transition={{ duration: 0.15 }}
                className="relative"
              >
                <button
                  onClick={() => setExpanded(isOpen ? null : kw.term)}
                  className={cn(className, 'cursor-pointer hover:opacity-80 transition-opacity')}
                  title={kw.jd_context[0] ?? kw.term}
                >
                  <Icon size={11} />
                  <span>{kw.term}</span>
                  {kw.matched_as && (
                    <span className="opacity-60 ml-0.5">→ {kw.matched_as}</span>
                  )}
                </button>

                {/* Context popover */}
                <AnimatePresence>
                  {isOpen && kw.jd_context.length > 0 && (
                    <motion.div
                      initial={{ opacity: 0, y: -6, scale: 0.95 }}
                      animate={{ opacity: 1, y: 0, scale: 1 }}
                      exit={{ opacity: 0, y: -6, scale: 0.95 }}
                      className="absolute bottom-full left-0 mb-2 z-20 w-72 card p-3 shadow-xl"
                    >
                      <p className="text-xs font-semibold text-slate-500 dark:text-slate-400 mb-2">
                        In the job description:
                      </p>
                      {kw.jd_context.map((ctx, i) => (
                        <p key={i} className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed">
                          "…{ctx}…"
                        </p>
                      ))}
                    </motion.div>
                  )}
                </AnimatePresence>
              </motion.div>
            )
          })}
        </AnimatePresence>
      </div>

      {filtered.length > 30 && (
        <button
          onClick={() => setShowAll(!showAll)}
          className="flex items-center gap-1 text-xs text-indigo-600 dark:text-indigo-400 font-medium hover:underline"
        >
          {showAll ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
          {showAll ? 'Show less' : `Show ${filtered.length - 30} more`}
        </button>
      )}
    </div>
  )
}
