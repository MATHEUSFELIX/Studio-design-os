import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '@/services/api'
import type { Design } from '@/types/design'

export default function Dashboard() {
  const [designs, setDesigns] = useState<Design[]>([])
  const [stats, setStats] = useState<Record<string, number>>({})
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([
      api.get('/api/v1/designs', { params: { limit: 6 } }),
      api.get('/api/v1/admin/stats').catch(() => ({ data: { data: {} } })),
    ]).then(([designsRes, statsRes]) => {
      setDesigns(designsRes.data.data?.designs || [])
      setStats(statsRes.data.data || {})
      setLoading(false)
    })
  }, [])

  const statusColors: Record<string, string> = {
    sketch: 'bg-gray-100 text-gray-700',
    render_generated: 'bg-blue-100 text-blue-700',
    scored: 'bg-purple-100 text-purple-700',
    approved: 'bg-green-100 text-green-700',
    in_production: 'bg-yellow-100 text-yellow-700',
    launched: 'bg-emerald-100 text-emerald-700',
  }

  if (loading) return <div className="animate-pulse text-gray-400">Loading...</div>

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Dashboard</h1>

      {/* Stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4 mb-8">
        {[
          { label: 'Total Designs', value: stats.total_designs || 0, color: 'bg-brand-50 text-brand-700' },
          { label: 'Scored', value: stats.designs_by_status?.scored || 0, color: 'bg-purple-50 text-purple-700' },
          { label: 'Approved', value: stats.designs_by_status?.approved || 0, color: 'bg-green-50 text-green-700' },
          { label: 'Users', value: stats.total_users || 0, color: 'bg-orange-50 text-orange-700' },
        ].map((stat) => (
          <div key={stat.label} className={`p-5 rounded-xl ${stat.color}`}>
            <div className="text-2xl font-bold">{stat.value}</div>
            <div className="text-sm opacity-70">{stat.label}</div>
          </div>
        ))}
      </div>

      {/* Quick actions */}
      <div className="flex flex-wrap gap-3 mb-8">
        <Link
          to="/studio"
          className="px-5 py-2.5 bg-brand-600 text-white rounded-lg font-medium hover:bg-brand-700 transition-colors"
        >
          + New Design
        </Link>
        <Link
          to="/collection"
          className="px-5 py-2.5 bg-gray-200 text-gray-700 rounded-lg font-medium hover:bg-gray-300 transition-colors"
        >
          View Collection
        </Link>
      </div>

      {/* Recent designs */}
      <h2 className="text-lg font-semibold mb-4">Recent Designs</h2>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {designs.map((d) => (
          <Link
            key={d.design_id}
            to={`/designs/${d.design_id}`}
            className="bg-white rounded-xl border border-gray-200 overflow-hidden hover:shadow-lg transition-shadow"
          >
            <div className="h-48 bg-gray-100 flex items-center justify-center text-gray-400">
              {d.render_url ? (
                <img src={`/uploads/${d.render_url}`} alt="" className="h-full w-full object-cover" />
              ) : d.sketch_url ? (
                <img src={`/uploads/${d.sketch_url}`} alt="" className="h-full w-full object-cover" />
              ) : (
                'No preview'
              )}
            </div>
            <div className="p-4">
              <div className="flex items-center justify-between mb-2">
                <span className={`text-xs px-2 py-1 rounded-full font-medium ${statusColors[d.status] || 'bg-gray-100'}`}>
                  {d.status}
                </span>
                <span className="text-xs text-gray-400">
                  {new Date(d.created_at).toLocaleDateString()}
                </span>
              </div>
              <div className="text-sm text-gray-600">
                {d.attributes?.categoria || 'Uncategorized'} — {d.attributes?.silhueta || ''}
              </div>
            </div>
          </Link>
        ))}
      </div>
    </div>
  )
}
