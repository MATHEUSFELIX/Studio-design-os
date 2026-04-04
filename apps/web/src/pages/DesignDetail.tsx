import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import api from '@/services/api'
import type { Design, Scores, Recommendation } from '@/types/design'

function ScoreBar({ label, value, color }: { label: string; value: number; color: string }) {
  return (
    <div>
      <div className="flex justify-between text-sm mb-1">
        <span className="text-gray-600">{label}</span>
        <span className="font-semibold">{value.toFixed(0)}</span>
      </div>
      <div className="w-full bg-gray-200 rounded-full h-2.5">
        <div className={`h-2.5 rounded-full ${color}`} style={{ width: `${Math.min(value, 100)}%` }} />
      </div>
    </div>
  )
}

const recColors: Record<string, string> = {
  VOLUME: 'bg-green-100 text-green-800 border-green-300',
  'CÁPSULA': 'bg-blue-100 text-blue-800 border-blue-300',
  TEST: 'bg-yellow-100 text-yellow-800 border-yellow-300',
  REJECT: 'bg-red-100 text-red-800 border-red-300',
}

export default function DesignDetail() {
  const { id } = useParams<{ id: string }>()
  const [design, setDesign] = useState<Design | null>(null)
  const [scores, setScores] = useState<Scores | null>(null)
  const [recommendation, setRecommendation] = useState<Recommendation | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!id) return
    setLoading(true)
    Promise.all([
      api.get(`/api/v1/designs/${id}`),
      api.get(`/api/v1/designs/${id}/scores`).catch(() => null),
      api.get(`/api/v1/designs/${id}/recommendations`).catch(() => null),
    ]).then(([designRes, scoresRes, recRes]) => {
      setDesign(designRes.data.data)
      if (scoresRes) setScores(scoresRes.data.data?.scores)
      if (recRes) setRecommendation(recRes.data.data)
      setLoading(false)
    })
  }, [id])

  if (loading) return <div className="animate-pulse text-gray-400">Loading...</div>
  if (!design) return <div className="text-red-500">Design not found</div>

  return (
    <div>
      <div className="flex items-center gap-3 mb-6">
        <Link to="/" className="text-gray-400 hover:text-gray-600">&larr;</Link>
        <h1 className="text-2xl font-bold">Design Detail</h1>
        <span className="text-xs px-3 py-1 rounded-full bg-gray-100 text-gray-600 font-medium">{design.status}</span>
      </div>

      <div className="grid grid-cols-3 gap-6">
        {/* Left: Render */}
        <div className="col-span-1">
          <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
            <div className="aspect-square bg-gray-100 flex items-center justify-center">
              {design.render_url ? (
                <img src={`/uploads/${design.render_url}`} alt="Render" className="w-full h-full object-cover" />
              ) : design.sketch_url ? (
                <img src={`/uploads/${design.sketch_url}`} alt="Sketch" className="w-full h-full object-cover" />
              ) : (
                <span className="text-gray-400">No image</span>
              )}
            </div>
            <div className="p-4 text-sm text-gray-600">
              <p><strong>Category:</strong> {design.attributes?.categoria || '—'}</p>
              <p><strong>Silhouette:</strong> {design.attributes?.silhueta || '—'}</p>
              <p><strong>Material:</strong> {design.attributes?.tecido_primario || '—'}</p>
              <p><strong>Color:</strong> {design.attributes?.cor_hex || '—'}
                {design.attributes?.cor_hex && (
                  <span className="inline-block w-4 h-4 rounded-full ml-2 align-middle border" style={{ backgroundColor: design.attributes.cor_hex }} />
                )}
              </p>
              <p><strong>Season:</strong> {design.attributes?.sazonalidade || '—'}</p>
            </div>
          </div>
        </div>

        {/* Center + Right: Scores & Recommendation */}
        <div className="col-span-2 space-y-6">
          {/* Scores */}
          {scores ? (
            <div className="bg-white rounded-xl border border-gray-200 p-6">
              <div className="flex items-center justify-between mb-6">
                <h2 className="font-semibold text-lg">BrainAgent Scores</h2>
                <div className="text-center">
                  <div className="text-3xl font-bold text-brand-600">{scores.composite_score.toFixed(0)}</div>
                  <div className="text-xs text-gray-400">Composite</div>
                </div>
              </div>

              <div className="space-y-4">
                <ScoreBar label="Creative" value={scores.creative_score} color="bg-purple-500" />
                <ScoreBar label="Commercial" value={scores.commercial_score} color="bg-blue-500" />
                <ScoreBar label="Brand Fit" value={scores.brand_fit_score} color="bg-teal-500" />
                <ScoreBar label="Risk (lower = better)" value={scores.risk_score} color="bg-red-500" />
                <ScoreBar label="Marketability" value={scores.marketability_score} color="bg-orange-500" />
              </div>
            </div>
          ) : (
            <div className="bg-white rounded-xl border border-gray-200 p-6 text-center text-gray-400">
              No scores yet. Score this design from the Studio.
            </div>
          )}

          {/* Recommendation */}
          {recommendation && (
            <div className={`rounded-xl border p-6 ${recColors[recommendation.recommendation_type] || 'bg-gray-50'}`}>
              <div className="flex items-center justify-between mb-4">
                <div>
                  <div className="text-2xl font-bold">{recommendation.recommendation_type}</div>
                  {recommendation.recommendation_depth != null && recommendation.recommendation_depth > 0 && (
                    <div className="text-sm opacity-70">{recommendation.recommendation_depth} units recommended</div>
                  )}
                </div>
                {recommendation.confidence_score != null && (
                  <div className="text-right">
                    <div className="text-lg font-semibold">{recommendation.confidence_score.toFixed(0)}%</div>
                    <div className="text-xs opacity-60">Confidence</div>
                  </div>
                )}
              </div>

              {recommendation.rationale && (
                <p className="text-sm mb-4">{recommendation.rationale}</p>
              )}

              <div className="grid grid-cols-2 gap-4">
                {recommendation.strengths && recommendation.strengths.length > 0 && (
                  <div>
                    <h4 className="text-xs font-semibold uppercase tracking-wide mb-2 opacity-60">Strengths</h4>
                    <ul className="text-sm space-y-1">
                      {recommendation.strengths.map((s, i) => (
                        <li key={i} className="flex items-start gap-1.5">
                          <span className="text-green-500 mt-0.5">+</span> {s}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
                {recommendation.alerts && recommendation.alerts.length > 0 && (
                  <div>
                    <h4 className="text-xs font-semibold uppercase tracking-wide mb-2 opacity-60">Alerts</h4>
                    <ul className="text-sm space-y-1">
                      {recommendation.alerts.map((a, i) => (
                        <li key={i} className="flex items-start gap-1.5">
                          <span className="text-red-500 mt-0.5">!</span> {a}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>

              {recommendation.next_action && (
                <div className="mt-4 pt-4 border-t border-current/10 text-sm font-medium">
                  Next: {recommendation.next_action}
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
