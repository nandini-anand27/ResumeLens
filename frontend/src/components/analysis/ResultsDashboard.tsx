import { useRef } from 'react'
import { motion } from 'framer-motion'
import { Download, RotateCcw, TrendingUp, Target, BookOpen, Award } from 'lucide-react'
import toast from 'react-hot-toast'
import { ScoreGauge } from '../ui/ScoreGauge'
import { RadarChart } from '../ui/RadarChart'
import { KeywordChips } from './KeywordChips'
import { SuggestionsPanel } from './SuggestionsPanel'
import type { AnalyzeResponse, SuggestResponse } from '../../types'
import { cn, scoreColor, scoreBgClass } from '../../utils/helpers'

interface Props {
  result: AnalyzeResponse
  suggestions: SuggestResponse | null
  onReset: () => void
}

function SectionBar({ label, score, icon: Icon }: { label: string; score: number; icon: typeof TrendingUp }) {
  return (
    <div className="flex items-center gap-3">
      <Icon size={15} className="text-slate-400 flex-shrink-0" />
      <div className="flex-1">
        <div className="flex justify-between mb-1">
          <span className="text-xs font-medium text-slate-600 dark:text-slate-300">{label}</span>
          <span className={cn('text-xs font-bold', scoreColor(score))}>{Math.round(score)}</span>
        </div>
        <div className="h-1.5 rounded-full bg-slate-100 dark:bg-slate-700 overflow-hidden">
          <motion.div
            className={cn(
              'h-full rounded-full',
              score >= 75 ? 'bg-emerald-500' : score >= 50 ? 'bg-amber-500' : 'bg-red-500'
            )}
            initial={{ width: 0 }}
            animate={{ width: `${score}%` }}
            transition={{ duration: 0.8, ease: 'easeOut', delay: 0.3 }}
          />
        </div>
      </div>
    </div>
  )
}

export function ResultsDashboard({ result, suggestions, onReset }: Props) {
  const dashboardRef = useRef<HTMLDivElement>(null)

  const handleDownload = async () => {
    const toastId = toast.loading('Generating PDF…')
    try {
      const { default: jsPDF } = await import('jspdf')
      const { default: html2canvas } = await import('html2canvas')
      if (!dashboardRef.current) return
      const canvas = await html2canvas(dashboardRef.current, { scale: 1.5 })
      const img = canvas.toDataURL('image/png')
      const pdf = new jsPDF({ orientation: 'portrait', unit: 'px', format: [canvas.width, canvas.height] })
      pdf.addImage(img, 'PNG', 0, 0, canvas.width, canvas.height)
      pdf.save(`resumelens-report-${result.analysis_id.slice(0, 8)}.pdf`)
      toast.success('Report downloaded!', { id: toastId })
    } catch {
      toast.error('Could not generate PDF', { id: toastId })
    }
  }

  const missing = result.keywords.filter((k) => k.status === 'missing').slice(0, 10)

  return (
    <div ref={dashboardRef} className="space-y-6">
      {/* Header row */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="font-display text-2xl font-bold text-slate-900 dark:text-white">
            Analysis Results
          </h2>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-0.5">
            ID: <code className="font-mono">{result.analysis_id.slice(0, 12)}…</code>
          </p>
        </div>
        <div className="flex gap-2">
          <button onClick={handleDownload} className="btn-secondary text-xs">
            <Download size={14} />
            Download PDF
          </button>
          <button onClick={onReset} className="btn-secondary text-xs">
            <RotateCcw size={14} />
            New Analysis
          </button>
        </div>
      </div>

      {/* Score + Radar */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Score gauge */}
        <div className={cn('card p-6 flex flex-col items-center gap-6 border', scoreBgClass(result.overall_score))}>
          <ScoreGauge score={result.overall_score} />
          <div className="w-full space-y-3">
            <SectionBar label="Skills" score={result.section_scores.skills} icon={Award} />
            <SectionBar label="Experience" score={result.section_scores.experience} icon={TrendingUp} />
            <SectionBar label="Education" score={result.section_scores.education} icon={BookOpen} />
            <SectionBar label="Keywords" score={result.section_scores.keywords} icon={Target} />
          </div>
        </div>

        {/* Radar chart */}
        <div className="card p-6">
          <h3 className="font-display font-semibold text-slate-700 dark:text-slate-200 mb-4">Section Breakdown</h3>
          <RadarChart scores={result.section_scores} />
          {/* Component scores */}
          <div className="grid grid-cols-3 gap-2 mt-4 pt-4 border-t border-slate-100 dark:border-slate-700">
            {[
              { label: 'TF-IDF', value: result.component_scores.tfidf },
              { label: 'Semantic', value: result.component_scores.semantic },
              { label: 'Skills Cov.', value: result.component_scores.skills_coverage },
            ].map(({ label, value }) => (
              <div key={label} className="text-center">
                <p className={cn('text-lg font-bold font-display', scoreColor(value))}>
                  {Math.round(value)}
                </p>
                <p className="text-xs text-slate-400 dark:text-slate-500">{label}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Keyword summary */}
      <div className="grid grid-cols-3 gap-3">
        {[
          { label: 'Matched', count: result.matched_count, cls: 'text-emerald-600 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-900/20 border-emerald-200 dark:border-emerald-700/50' },
          { label: 'Missing', count: result.missing_count, cls: 'text-red-600 dark:text-red-400 bg-red-50 dark:bg-red-900/20 border-red-200 dark:border-red-700/50' },
          { label: 'Partial', count: result.partial_count, cls: 'text-amber-600 dark:text-amber-400 bg-amber-50 dark:bg-amber-900/20 border-amber-200 dark:border-amber-700/50' },
        ].map(({ label, count, cls }) => (
          <div key={label} className={cn('rounded-xl border p-4 text-center', cls)}>
            <p className="text-2xl font-display font-bold">{count}</p>
            <p className="text-xs font-medium mt-0.5">{label}</p>
          </div>
        ))}
      </div>

      {/* Keyword chips */}
      <div className="card p-6">
        <h3 className="font-display font-semibold text-slate-900 dark:text-white mb-4">Keyword Gap Analysis</h3>
        <KeywordChips keywords={result.keywords} />
      </div>

      {/* Actionable checklist for missing keywords */}
      {missing.length > 0 && (
        <div className="card p-6">
          <h3 className="font-display font-semibold text-slate-900 dark:text-white mb-4">
            Action Checklist — Top Missing Keywords
          </h3>
          <ul className="space-y-2">
            {missing.map((kw) => (
              <li key={kw.term} className="flex items-start gap-3 group">
                <input
                  type="checkbox"
                  id={`check-${kw.term}`}
                  className="mt-0.5 w-4 h-4 rounded accent-indigo-600 cursor-pointer"
                />
                <label
                  htmlFor={`check-${kw.term}`}
                  className="text-sm text-slate-700 dark:text-slate-200 cursor-pointer group-has-[:checked]:line-through group-has-[:checked]:text-slate-400"
                >
                  Add <strong>"{kw.term}"</strong> to your resume
                  {kw.jd_context[0] && (
                    <span className="text-slate-400 dark:text-slate-500">
                      {' '}— mentioned in JD: "…{kw.jd_context[0].slice(0, 80)}…"
                    </span>
                  )}
                </label>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Suggestions */}
      {suggestions && (
        <div className="card p-6">
          <SuggestionsPanel
            suggestions={suggestions.suggestions}
            llmUsed={suggestions.llm_used}
          />
        </div>
      )}
    </div>
  )
}
