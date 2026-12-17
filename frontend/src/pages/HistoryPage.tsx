import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { Link } from 'react-router-dom'
import { Trash2, ExternalLink, Clock, TrendingUp, Loader2, Database } from 'lucide-react'
import toast from 'react-hot-toast'
import { getHistory, deleteAnalysis } from '../utils/api'
import type { HistoryItem } from '../types'
import { cn, formatDate, scoreColor, truncate } from '../utils/helpers'

export default function HistoryPage() {
  const [items, setItems] = useState<HistoryItem[]>([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(0)
  const limit = 10

  const load = async (skip: number) => {
    setLoading(true)
    try {
      const data = await getHistory(skip, limit)
      setItems(data.items)
      setTotal(data.total)
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Failed to load history'
      toast.error(msg)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load(page * limit) }, [page])

  const handleDelete = async (id: string) => {
    try {
      await deleteAnalysis(id)
      toast.success('Analysis deleted.')
      load(page * limit)
    } catch {
      toast.error('Could not delete analysis.')
    }
  }

  return (
    <main className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-display text-3xl font-bold text-slate-900 dark:text-white">
            Analysis History
          </h1>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
            {total} total {total === 1 ? 'analysis' : 'analyses'} stored in SQLite
          </p>
        </div>
        <Database size={22} className="text-slate-300 dark:text-slate-600" />
      </div>

      {loading ? (
        <div className="flex items-center justify-center py-20">
          <Loader2 size={28} className="text-indigo-500 animate-spin" />
        </div>
      ) : items.length === 0 ? (
        <div className="card p-16 text-center space-y-3">
          <TrendingUp size={40} className="mx-auto text-slate-200 dark:text-slate-700" />
          <p className="font-display font-semibold text-slate-500 dark:text-slate-400">No analyses yet.</p>
          <Link to="/analyze" className="btn-primary inline-flex">
            Run your first analysis
          </Link>
        </div>
      ) : (
        <div className="space-y-3">
          {items.map((item, i) => (
            <motion.div
              key={item.analysis_id}
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.05 }}
              className="card p-5 flex flex-col sm:flex-row sm:items-center gap-4"
            >
              {/* Score badge */}
              <div className={cn(
                'flex-shrink-0 w-16 h-16 rounded-2xl flex flex-col items-center justify-center border',
                item.overall_score >= 75
                  ? 'bg-emerald-50 dark:bg-emerald-900/20 border-emerald-200 dark:border-emerald-700/50'
                  : item.overall_score >= 50
                  ? 'bg-amber-50 dark:bg-amber-900/20 border-amber-200 dark:border-amber-700/50'
                  : 'bg-red-50 dark:bg-red-900/20 border-red-200 dark:border-red-700/50'
              )}>
                <span className={cn('text-2xl font-display font-bold', scoreColor(item.overall_score))}>
                  {Math.round(item.overall_score)}
                </span>
                <span className="text-xs text-slate-400">/100</span>
              </div>

              {/* Info */}
              <div className="flex-1 min-w-0 space-y-1">
                <p className="text-sm font-medium text-slate-700 dark:text-slate-200 truncate">
                  {truncate(item.jd_snippet, 80)}
                </p>
                <p className="text-xs text-slate-400 dark:text-slate-500 truncate">
                  Resume: {truncate(item.resume_snippet, 60)}
                </p>
                <div className="flex items-center gap-3 text-xs text-slate-400">
                  <span className="flex items-center gap-1"><Clock size={11} />{formatDate(item.created_at)}</span>
                  <span className="text-emerald-600 dark:text-emerald-400">{item.matched_count} matched</span>
                  <span className="text-red-600 dark:text-red-400">{item.missing_count} missing</span>
                </div>
              </div>

              {/* Actions */}
              <div className="flex items-center gap-2 flex-shrink-0">
                <Link
                  to={`/history/${item.analysis_id}`}
                  className="btn-secondary text-xs px-3 py-2"
                >
                  <ExternalLink size={13} />
                  View
                </Link>
                <button
                  onClick={() => handleDelete(item.analysis_id)}
                  className="p-2 rounded-lg text-slate-400 hover:text-red-500 hover:bg-red-50 dark:hover:bg-red-900/20 transition-colors"
                  aria-label="Delete analysis"
                >
                  <Trash2 size={15} />
                </button>
              </div>
            </motion.div>
          ))}
        </div>
      )}

      {/* Pagination */}
      {total > limit && (
        <div className="flex items-center justify-center gap-3">
          <button
            disabled={page === 0}
            onClick={() => setPage(page - 1)}
            className="btn-secondary text-sm disabled:opacity-40"
          >
            Previous
          </button>
          <span className="text-sm text-slate-500">
            Page {page + 1} of {Math.ceil(total / limit)}
          </span>
          <button
            disabled={(page + 1) * limit >= total}
            onClick={() => setPage(page + 1)}
            className="btn-secondary text-sm disabled:opacity-40"
          >
            Next
          </button>
        </div>
      )}
    </main>
  )
}
