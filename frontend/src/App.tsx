import { Routes, Route, useLocation } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { useEffect } from 'react'
import { Navbar } from './components/layout/Navbar'
import { Footer } from './components/layout/Footer'
import LandingPage from './pages/LandingPage'
import AnalyzePage from './pages/AnalyzePage'
import HistoryPage from './pages/HistoryPage'
import AnalysisDetailPage from './pages/AnalysisDetailPage'
import { useThemeSync } from './hooks/useTheme'
import { checkHealth, analyzeTexts } from './utils/api'

function AnimatedRoutes() {
  const location = useLocation()
  return (
    <AnimatePresence mode="wait">
      <motion.div
        key={location.pathname}
        initial={{ opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
        exit={{ opacity: 0, y: -8 }}
        transition={{ duration: 0.25, ease: 'easeOut' }}
      >
        <Routes location={location}>
          <Route path="/" element={<LandingPage />} />
          <Route path="/analyze" element={<AnalyzePage />} />
          <Route path="/history" element={<HistoryPage />} />
          <Route path="/history/:id" element={<AnalysisDetailPage />} />
        </Routes>
      </motion.div>
    </AnimatePresence>
  )
}

export default function App() {
  useThemeSync()

  // Wake up the Render free-tier backend AND warm the embedding model
  // the moment anyone opens the app — by the time they fill the form it's ready.
  useEffect(() => {
    const warmup = async () => {
      try {
        await checkHealth()
        // Also trigger a minimal analyze to load the embedding model into memory
        await analyzeTexts(
          'Python developer with experience in FastAPI and Docker.',
          'Looking for a Python developer with FastAPI skills.'
        )
      } catch {
        // Silent — this is best-effort warmup only
      }
    }
    warmup()
  }, [])

  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />
      <div className="flex-1">
        <AnimatedRoutes />
      </div>
      <Footer />
    </div>
  )
}
