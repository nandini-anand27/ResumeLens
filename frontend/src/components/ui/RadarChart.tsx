import {
  Radar,
  RadarChart as RechartsRadar,
  PolarGrid,
  PolarAngleAxis,
  ResponsiveContainer,
  Tooltip,
} from 'recharts'
import type { SectionScores } from '../../types'

interface Props {
  scores: SectionScores
}

export function RadarChart({ scores }: Props) {
  const data = [
    { subject: 'Skills', value: Math.round(scores.skills) },
    { subject: 'Experience', value: Math.round(scores.experience) },
    { subject: 'Education', value: Math.round(scores.education) },
    { subject: 'Keywords', value: Math.round(scores.keywords) },
  ]

  return (
    <ResponsiveContainer width="100%" height={260}>
      <RechartsRadar data={data} cx="50%" cy="50%" outerRadius="75%">
        <PolarGrid
          gridType="polygon"
          stroke="currentColor"
          className="text-slate-200 dark:text-slate-700"
        />
        <PolarAngleAxis
          dataKey="subject"
          tick={{ fill: 'currentColor', fontSize: 12, fontWeight: 500 }}
          className="text-slate-500 dark:text-slate-400"
        />
        <Radar
          name="Score"
          dataKey="value"
          stroke="#6366f1"
          fill="#6366f1"
          fillOpacity={0.25}
          strokeWidth={2}
        />
        <Tooltip
          formatter={(v: number) => [`${v}`, 'Score']}
          contentStyle={{
            borderRadius: '12px',
            border: 'none',
            boxShadow: '0 8px 24px rgba(0,0,0,0.12)',
            fontSize: '13px',
          }}
        />
      </RechartsRadar>
    </ResponsiveContainer>
  )
}
