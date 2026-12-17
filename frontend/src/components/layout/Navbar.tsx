import { Link, useLocation } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Moon, Sun, History, Home, Zap } from 'lucide-react'
import { useAppStore } from '../../store/appStore'
import { cn } from '../../utils/helpers'

export function Navbar() {
  const { darkMode, toggleDarkMode } = useAppStore()
  const location = useLocation()

  const links = [
    { to: '/', label: 'Home', icon: Home },
    { to: '/analyze', label: 'Analyze', icon: Zap },
    { to: '/history', label: 'History', icon: History },
  ]

  return (
    <header className="sticky top-0 z-50 w-full border-b border-slate-200/60 dark:border-slate-700/60 bg-white/80 dark:bg-slate-900/80 backdrop-blur-xl">
      <nav className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        {/* Logo */}
        <Link to="/" className="flex items-center gap-2 group">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-indigo-500 to-violet-600 flex items-center justify-center shadow-md group-hover:shadow-indigo-500/40 transition-shadow">
            <span className="text-white font-bold text-sm">RL</span>
          </div>
          <span className="font-display font-bold text-lg text-slate-900 dark:text-white">
            Resume<span className="text-gradient dark:text-gradient-dark">Lens</span>
          </span>
        </Link>

        {/* Nav links */}
        <div className="hidden sm:flex items-center gap-1">
          {links.map(({ to, label, icon: Icon }) => {
            const active = location.pathname === to
            return (
              <Link
                key={to}
                to={to}
                className={cn(
                  'flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-sm font-medium transition-all duration-150',
                  active
                    ? 'bg-indigo-50 dark:bg-indigo-900/30 text-indigo-600 dark:text-indigo-400'
                    : 'text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 hover:text-slate-900 dark:hover:text-slate-100'
                )}
              >
                <Icon size={15} />
                {label}
              </Link>
            )
          })}
        </div>

        {/* Theme toggle */}
        <motion.button
          whileTap={{ scale: 0.9 }}
          onClick={toggleDarkMode}
          aria-label="Toggle dark mode"
          className="p-2 rounded-lg text-slate-500 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
        >
          {darkMode ? <Sun size={18} /> : <Moon size={18} />}
        </motion.button>
      </nav>
    </header>
  )
}
