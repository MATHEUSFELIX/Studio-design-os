export interface DesignAttributes {
  silhueta?: string
  comprimento?: string
  decote?: string
  manga?: string
  tecido_primario?: string
  peso_tecido?: string
  textura?: string
  cor_hex?: string
  cor_pantone?: string
  cor_familia?: string
  categoria?: string
  ocasiao?: string[]
  sazonalidade?: string
  faixa_preco_min?: number
  faixa_preco_max?: number
}

export interface Design {
  design_id: string
  brand_id: string
  designer_id: string
  sketch_url?: string
  render_url?: string
  flat_drawing_url?: string
  status: string
  metadata_json?: Record<string, unknown>
  attributes?: DesignAttributes
  created_at: string
  updated_at: string
}

export interface Scores {
  creative_score: number
  commercial_score: number
  brand_fit_score: number
  risk_score: number
  marketability_score: number
  composite_score: number
}

export interface Recommendation {
  recommendation_id: string
  design_id: string
  recommendation_type: 'VOLUME' | 'CÁPSULA' | 'TEST' | 'REJECT'
  recommendation_depth?: number
  rationale?: string
  strengths?: string[]
  alerts?: string[]
  next_action?: string
  narrative?: string
  confidence_score?: number
}

export interface JobStatus {
  job_id: string
  status: 'queued' | 'processing' | 'completed' | 'failed'
  progress_percent?: number
  current_step?: string
  result?: unknown
  error?: string
}

// ── AI Provider Types ──

export interface ProviderStatus {
  provider_id: string
  display_name: string
  is_local: boolean
  capabilities: string[]
  is_enabled: boolean
  is_healthy: boolean
}

export interface ProviderModel {
  id: string
  name: string
  description: string
}

export interface ScenarioResult {
  name: string
  total_skus: number
  projected_margin_pct: number
  projected_hit_rate_pct: number
  projected_markdown_risk: number
  projected_revenue: number
  mix: { hero: number; core: number; test: number; editorial: number }
}
