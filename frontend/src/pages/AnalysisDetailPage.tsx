import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { ArrowLeft, Loader2 } from 'lucide-react'
import { getAnalysisById } from '../utils/api'
import type { AnalyzeResponse } from '../types'
import { ResultsDashboard } from '../components/analysis/ResultsDashboard'
import { useAppStore } from '../store/appStore'

export default function AnalysisDetailPage() {
  const { id } = useParams<{ id: string }>()
  const [result, setResult] = useState<AnalyzeResponse | null>(null)
  const [error, setError] = useState('')
  const { reset } = useAppStore()

  useEffect(() => {
    if (!id) return
    getAnalysisById(id)
      .then(setResult)
      .catch((e) => setError(e.message))
  }, [id])

  if (error) {
    return (
      <div className="max-w-2xl mx-auto px-4 py-20 text-center space-y-4">
        <p className="text-red-500 font-medium">{error}</p>
        <Link to="/history" className="btn-secondary inline-flex">
          <ArrowLeft size={14} />
          Back to History
        </Link>
      </div>
    )
  }

  if (!result) {
    return (
      <div className="flex items-center justify-center py-32">
        <Loader2 size={32} className="text-indigo-500 animate-spin" />
      </div>
    )
  }

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-6">
      <Link to="/history" className="inline-flex items-center gap-2 text-sm text-slate-500 hover:text-slate-900 dark:hover:text-white transition-colors">
        <ArrowLeft size={15} />
        Back to History
      </Link>
      <ResultsDashboard result={result} suggestions={null} onReset={reset} />
    </main>
  )
}
