import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Trash2 } from 'lucide-react'
import api from '@/services/api'
import type { Design } from '@/types/design'

export default function CollectionBoard() {
  const [designs, setDesigns] = useState<Design[]>([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(true)
  const [statusFilter, setStatusFilter] = useState('')
  const [searchQuery, setSearchQuery] = useState('')

  const fetchDesigns = async () => {
    setLoading(true)
    try {
      const params: Record<string, string> = { limit: '50' }
      if (statusFilter) params.status = statusFilter
      const res = await api.get('/api/v1/designs', { params })
      setDesigns(res.data.data?.designs || [])
      setTotal(res.data.data?.total || 0)
    } finally {
      setLoading(false)
    }
  }

  const handleDelete = async (e: React.MouseEvent, designId: string) => {
    e.preventDefault(); // Prevent navigating to the design detail page
    e.stopPropagation();
    if (!window.confirm('Tem certeza que deseja excluir este design?')) return;
    
    try {
      await api.delete(`/api/v1/designs/${designId}`)
      setDesigns(prev => prev.filter(d => d.design_id !== designId))
      setTotal(prev => prev - 1)
    } catch (err) {
      alert('Erro ao excluir o design.')
    }
  }

  useEffect(() => { fetchDesigns() }, [statusFilter])

  const filtered = searchQuery
    ? designs.filter(
        (d) =>
          d.attributes?.categoria?.toLowerCase().includes(searchQuery.toLowerCase()) ||
          d.attributes?.silhueta?.toLowerCase().includes(searchQuery.toLowerCase()) ||
          d.attributes?.cor_familia?.toLowerCase().includes(searchQuery.toLowerCase())
      )
    : designs

  const statuses = ['', 'sketch', 'render_generated', 'scored', 'approved', 'in_production', 'launched']
  const statusLabels: Record<string, string> = {
    '': 'All', sketch: 'Sketch', render_generated: 'Rendered', scored: 'Scored',
    approved: 'Approved', in_production: 'In Production', launched: 'Launched',
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Collection Board</h1>

      {/* Filters */}
      <div className="flex gap-4 mb-6">
        <input
          type="text"
          placeholder="Search designs..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          className="flex-1 px-4 py-2 border rounded-lg text-sm"
        />
        <div className="flex gap-1">
          {statuses.map((s) => (
            <button
              key={s}
              onClick={() => setStatusFilter(s)}
              className={`px-3 py-2 rounded-lg text-xs font-medium transition-colors ${
                statusFilter === s ? 'bg-brand-600 text-white' : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
              }`}
            >
              {statusLabels[s]}
            </button>
          ))}
        </div>
      </div>

      <p className="text-sm text-gray-500 mb-4">{total} designs total</p>

      {loading ? (
        <div className="text-gray-400 animate-pulse">Loading...</div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
          {filtered.map((d) => (
            <Link
              key={d.design_id}
              to={`/designs/${d.design_id}`}
              className="bg-white rounded-xl border border-gray-200 overflow-hidden hover:shadow-lg transition-shadow"
            >
              <div className="h-40 bg-gray-100 flex items-center justify-center">
                {d.render_url ? (
                  <img src={`/uploads/${d.render_url}`} alt="" className="h-full w-full object-cover" />
                ) : (
                  <span className="text-gray-300 text-sm">No render</span>
                )}
              </div>
              <div className="p-3">
                <div className="flex items-center justify-between">
                  <span className="text-xs px-2 py-0.5 rounded-full bg-gray-100 text-gray-600">{d.status}</span>
                  {d.attributes?.cor_hex && (
                    <span className="w-4 h-4 rounded-full border" style={{ backgroundColor: d.attributes.cor_hex }} />
                  )}
                </div>
                <div className="flex items-end justify-between mt-1">
                  <div>
                    <p className="text-sm text-gray-700 font-medium">
                      {d.attributes?.categoria || '—'} / {d.attributes?.silhueta || '—'}
                    </p>
                    <p className="text-xs text-gray-400 mt-0.5">{d.attributes?.tecido_primario || ''}</p>
                  </div>
                  <button 
                    onClick={(e) => handleDelete(e, d.design_id)}
                    className="p-1.5 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded-md transition-colors"
                  >
                    <Trash2 size={16} />
                  </button>
                </div>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  )
}
