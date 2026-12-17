import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function scoreColor(score: number): string {
  if (score >= 75) return 'text-emerald-600 dark:text-emerald-400'
  if (score >= 50) return 'text-amber-600 dark:text-amber-400'
  return 'text-red-600 dark:text-red-400'
}

export function scoreRingColor(score: number): string {
  if (score >= 75) return '#10b981'   // emerald-500
  if (score >= 50) return '#f59e0b'   // amber-500
  return '#ef4444'                     // red-500
}

export function scoreLabel(score: number): string {
  if (score >= 85) return 'Excellent Match'
  if (score >= 70) return 'Strong Match'
  if (score >= 55) return 'Moderate Match'
  if (score >= 40) return 'Weak Match'
  return 'Poor Match'
}

export function scoreBgClass(score: number): string {
  if (score >= 75) return 'bg-emerald-50 dark:bg-emerald-900/20 border-emerald-200 dark:border-emerald-700/50'
  if (score >= 50) return 'bg-amber-50 dark:bg-amber-900/20 border-amber-200 dark:border-amber-700/50'
  return 'bg-red-50 dark:bg-red-900/20 border-red-200 dark:border-red-700/50'
}

export function formatDate(iso: string): string {
  return new Date(iso).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

export function truncate(text: string, maxLen = 120): string {
  if (text.length <= maxLen) return text
  return text.slice(0, maxLen).trimEnd() + '…'
}

/** Convert a 0-100 score to a stroke-dashoffset for a circular SVG gauge. */
export function scoreToDashOffset(score: number, circumference: number): number {
  return circumference * (1 - score / 100)
}
