import axios from 'axios'
import type {
  AnalyzeResponse,
  ExtractResponse,
  HistoryResponse,
  SuggestResponse,
} from '../types'

// API base: same-origin '/api' by default (Docker/nginx/dev proxy).
// On static hosts (Netlify/Cloudflare/Render static sites) there is no
// reverse proxy, so set VITE_API_BASE=https://<api-host>/api at build time.
const API_BASE = (import.meta.env.VITE_API_BASE as string | undefined) ?? '/api'

const api = axios.create({
  baseURL: API_BASE,
  timeout: 180_000,  // 3 min — allows for Render free-tier cold start + model load
})

api.interceptors.response.use(
  (res) => res,
  (err) => {
    const message =
      err.response?.data?.detail ||
      err.message ||
      'An unexpected error occurred'
    return Promise.reject(new Error(message))
  }
)

export async function extractFile(file: File): Promise<ExtractResponse> {
  const form = new FormData()
  form.append('file', file)
  const { data } = await api.post<ExtractResponse>('/extract', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data
}

export async function analyzeTexts(
  resumeText: string,
  jdText: string
): Promise<AnalyzeResponse> {
  const { data } = await api.post<AnalyzeResponse>('/analyze', {
    resume_text: resumeText,
    jd_text: jdText,
  })
  return data
}

export async function getSuggestions(
  resumeText: string,
  jdText: string,
  missingKeywords: string[],
  analysisId?: string
): Promise<SuggestResponse> {
  const { data } = await api.post<SuggestResponse>('/suggest', {
    resume_text: resumeText,
    jd_text: jdText,
    missing_keywords: missingKeywords,
    analysis_id: analysisId,
  })
  return data
}

export async function getHistory(skip = 0, limit = 20): Promise<HistoryResponse> {
  const { data } = await api.get<HistoryResponse>('/history', {
    params: { skip, limit },
  })
  return data
}

export async function getAnalysisById(id: string): Promise<AnalyzeResponse> {
  const { data } = await api.get<AnalyzeResponse>(`/history/${id}`)
  return data
}

export async function deleteAnalysis(id: string): Promise<void> {
  await api.delete(`/history/${id}`)
}

export async function checkHealth() {
  const { data } = await api.get('/health')
  return data
}
