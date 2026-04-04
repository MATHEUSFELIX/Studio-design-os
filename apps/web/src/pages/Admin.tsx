import { useEffect, useState } from 'react'
import api from '@/services/api'

interface UserInfo {
  user_id: string
  user_name: string
  email: string
  role: string
  created_at: string
}

export default function Admin() {
  const [users, setUsers] = useState<UserInfo[]>([])
  const [stats, setStats] = useState<Record<string, unknown>>({})
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([
      api.get('/api/v1/admin/users').catch(() => ({ data: { data: [] } })),
      api.get('/api/v1/admin/stats').catch(() => ({ data: { data: {} } })),
    ]).then(([usersRes, statsRes]) => {
      setUsers(usersRes.data.data || [])
      setStats(statsRes.data.data || {})
      setLoading(false)
    })
  }, [])

  if (loading) return <div className="animate-pulse text-gray-400">Loading...</div>

  const roleColors: Record<string, string> = {
    admin: 'bg-red-100 text-red-700',
    designer: 'bg-blue-100 text-blue-700',
    product_manager: 'bg-green-100 text-green-700',
    commercial: 'bg-orange-100 text-orange-700',
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Admin Console</h1>

      <div className="grid grid-cols-2 gap-8">
        {/* Users */}
        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <h2 className="font-semibold mb-4">User Management</h2>
          <div className="space-y-3">
            {users.map((u) => (
              <div key={u.user_id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div>
                  <div className="font-medium text-sm">{u.user_name}</div>
                  <div className="text-xs text-gray-500">{u.email}</div>
                </div>
                <span className={`text-xs px-2 py-1 rounded-full font-medium ${roleColors[u.role] || 'bg-gray-100'}`}>
                  {u.role}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Stats & Settings */}
        <div className="space-y-6">
          <div className="bg-white rounded-xl border border-gray-200 p-6">
            <h2 className="font-semibold mb-4">Platform Statistics</h2>
            <div className="space-y-3">
              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Total Designs</span>
                <span className="font-semibold">{(stats.total_designs as number) || 0}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Total Users</span>
                <span className="font-semibold">{(stats.total_users as number) || 0}</span>
              </div>
              {stats.designs_by_status && Object.entries(stats.designs_by_status as Record<string, number>).map(([status, count]) => (
                <div key={status} className="flex justify-between text-sm">
                  <span className="text-gray-500 capitalize">{status.replace('_', ' ')}</span>
                  <span>{count}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="bg-white rounded-xl border border-gray-200 p-6">
            <h2 className="font-semibold mb-4">Model Governance</h2>
            <div className="space-y-3 text-sm">
              <div className="flex justify-between">
                <span className="text-gray-600">Scoring Model</span>
                <span className="font-mono text-xs bg-gray-100 px-2 py-1 rounded">brainagent-mock-v1.0</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Render Model</span>
                <span className="font-mono text-xs bg-gray-100 px-2 py-1 rounded">mock-v1.0</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">LoRA Training</span>
                <span className="font-mono text-xs bg-gray-100 px-2 py-1 rounded">lora-mock-v1.0</span>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-xl border border-gray-200 p-6">
            <h2 className="font-semibold mb-4">API Info</h2>
            <div className="text-sm text-gray-600 space-y-1">
              <p><strong>Base URL:</strong> /api/v1/</p>
              <p><strong>Docs:</strong> <a href="/docs" className="text-brand-600 hover:underline">/docs</a></p>
              <p><strong>Health:</strong> <a href="/health" className="text-brand-600 hover:underline">/health</a></p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
