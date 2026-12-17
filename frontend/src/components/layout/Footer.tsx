import { Shield } from 'lucide-react'

export function Footer() {
  return (
    <footer className="border-t border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 mt-auto">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-2 text-sm text-slate-500 dark:text-slate-400">
            <Shield size={14} className="text-emerald-500" />
            <span>Resumes are processed in memory and never stored as files.</span>
          </div>
          <p className="text-sm text-slate-400 dark:text-slate-500">
            © {new Date().getFullYear()} ResumeLens. Built with FastAPI + React.
          </p>
        </div>
      </div>
    </footer>
  )
}
