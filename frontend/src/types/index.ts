export type KeywordStatus = 'matched' | 'missing' | 'partial'
export type SuggestionType = 'bullet_rewrite' | 'summary' | 'keyword_tip' | 'cover_letter'

export interface KeywordResult {
  term: string
  status: KeywordStatus
  importance: number
  jd_context: string[]
  matched_as: string | null
}

export interface SectionScores {
  skills: number
  experience: number
  education: number
  keywords: number
}

export interface ComponentScores {
  tfidf: number
  semantic: number
  skills_coverage: number
}

export interface AnalyzeResponse {
  analysis_id: string
  overall_score: number
  section_scores: SectionScores
  component_scores: ComponentScores
  keywords: KeywordResult[]
  matched_count: number
  missing_count: number
  partial_count: number
  llm_enabled: boolean
  created_at: string
}

export interface SuggestionItem {
  suggestion_type: SuggestionType
  keyword: string | null
  original_text: string | null
  suggested_text: string
}

export interface SuggestResponse {
  analysis_id: string | null
  suggestions: SuggestionItem[]
  llm_used: boolean
}

export interface ExtractResponse {
  text: string
  char_count: number
  word_count: number
  source: string
}

export interface HistoryItem {
  analysis_id: string
  created_at: string
  overall_score: number
  matched_count: number
  missing_count: number
  resume_snippet: string
  jd_snippet: string
}

export interface HistoryResponse {
  items: HistoryItem[]
  total: number
}

export type AnalysisStep = 'idle' | 'extracting' | 'matching' | 'generating' | 'done' | 'error'
