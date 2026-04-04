import { useEffect, useState } from 'react'
import api from '@/services/api'
import type { ProviderStatus } from '@/types/design'

interface UserInfo {
  user_id: string
  user_name: string
  email: string
  role: string
  created_at: string
}

type Tab = 'overview' | 'providers'

export default function Admin() {
  const [tab, setTab] = useState<Tab>('overview')
  const [users, setUsers] = useState<UserInfo[]>([])
  const [stats, setStats] = useState<Record<string, unknown>>({})
  const [imageProviders, setImageProviders] = useState<ProviderStatus[]>([])
  const [textProviders, setTextProviders] = useState<ProviderStatus[]>([])
  const [loading, setLoading] = useState(true)
  const [providersLoading, setProvidersLoading] = useState(false)
  const [configModal, setConfigModal] = useState<string | null>(null)
  const [configForm, setConfigForm] = useState({ api_key: '', api_base_url: '', default_model: '' })
  const [configSaving, setConfigSaving] = useState(false)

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

  const loadProviders = async () => {
    setProvidersLoading(true)
    try {
      const [imgRes, txtRes] = await Promise.all([
        api.get('/api/providers/image').catch(() => ({ data: [] })),
        api.get('/api/providers/text').catch(() => ({ data: [] })),
      ])
      setImageProviders(imgRes.data || [])
      setTextProviders(txtRes.data || [])
    } catch { /* ignore */ }
    setProvidersLoading(false)
  }

  useEffect(() => {
    if (tab === 'providers' && imageProviders.length === 0) {
      loadProviders()
    }
  }, [tab])

  const handleConfigure = async (providerId: string) => {
    setConfigSaving(true)
    try {
      await api.post('/api/providers/configure', {
        provider_id: providerId,
        ...configForm,
        is_enabled: true,
      })
      setConfigModal(null)
      setConfigForm({ api_key: '', api_base_url: '', default_model: '' })
      await loadProviders()
    } catch { /* ignore */ }
    setConfigSaving(false)
  }

  if (loading) return <div className="animate-pulse text-gray-400">Loading...</div>

  const roleColors: Record<string, string> = {
    admin: 'bg-red-100 text-red-700',
    designer: 'bg-blue-100 text-blue-700',
    product_manager: 'bg-green-100 text-green-700',
    commercial: 'bg-orange-100 text-orange-700',
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">Admin Console</h1>

      {/* Tabs */}
      <div className="flex gap-1 mb-6 bg-gray-100 rounded-lg p-1 w-fit">
        {([['overview', 'Overview'], ['providers', 'AI Providers']] as [Tab, string][]).map(([id, label]) => (
          <button
            key={id}
            onClick={() => setTab(id)}
            className={`px-4 py-2 text-sm font-medium rounded-md transition-colors ${
              tab === id ? 'bg-white text-gray-900 shadow-sm' : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {tab === 'overview' && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 lg:gap-8">
          {/* Users */}
          <div className="bg-white rounded-xl border border-gray-200 p-6">
            <h2 className="font-semibold mb-4">User Management</h2>
            <div className="space-y-3">
              {users.map((u) => (
                <div key={u.user_id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                  <div className="min-w-0">
                    <div className="font-medium text-sm truncate">{u.user_name}</div>
                    <div className="text-xs text-gray-500 truncate">{u.email}</div>
                  </div>
                  <span className={`text-xs px-2 py-1 rounded-full font-medium shrink-0 ml-2 ${roleColors[u.role] || 'bg-gray-100'}`}>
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
              <h2 className="font-semibold mb-4">API Info</h2>
              <div className="text-sm text-gray-600 space-y-1">
                <p><strong>Base URL:</strong> /api/v1/</p>
                <p><strong>Docs:</strong> <a href="/docs" className="text-brand-600 hover:underline">/docs</a></p>
                <p><strong>Health:</strong> <a href="/health" className="text-brand-600 hover:underline">/health</a></p>
              </div>
            </div>
          </div>
        </div>
      )}

      {tab === 'providers' && (
        <div className="space-y-8">
          {providersLoading ? (
            <div className="animate-pulse text-gray-400">Loading providers...</div>
          ) : (
            <>
              {/* Image Providers */}
              <div>
                <h2 className="font-semibold text-lg mb-4">Image Generation Providers</h2>
                <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
                  {imageProviders.map((p) => (
                    <ProviderCard
                      key={p.provider_id}
                      provider={p}
                      onConfigure={() => {
                        setConfigModal(p.provider_id)
                        setConfigForm({ api_key: '', api_base_url: '', default_model: '' })
                      }}
                    />
                  ))}
                </div>
              </div>

              {/* Text Providers */}
              <div>
                <h2 className="font-semibold text-lg mb-4">Text / LLM Providers</h2>
                <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
                  {textProviders.map((p) => (
                    <ProviderCard
                      key={p.provider_id}
                      provider={p}
                      onConfigure={() => {
                        setConfigModal(p.provider_id)
                        setConfigForm({ api_key: '', api_base_url: '', default_model: '' })
                      }}
                    />
                  ))}
                </div>
              </div>
            </>
          )}

          {/* Configuration Modal */}
          {configModal && (
            <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4" onClick={() => setConfigModal(null)}>
              <div className="bg-white rounded-xl p-6 w-full max-w-md" onClick={(e) => e.stopPropagation()}>
                <h3 className="font-semibold text-lg mb-4">Configure: {configModal}</h3>
                <div className="space-y-4">
                  <div>
                    <label className="text-sm text-gray-600">API Key</label>
                    <input
                      type="password"
                      value={configForm.api_key}
                      onChange={(e) => setConfigForm({ ...configForm, api_key: e.target.value })}
                      className="w-full mt-1 px-3 py-2 border rounded-lg text-sm"
                      placeholder="sk-..."
                    />
                  </div>
                  <div>
                    <label className="text-sm text-gray-600">Base URL (optional)</label>
                    <input
                      type="text"
                      value={configForm.api_base_url}
                      onChange={(e) => setConfigForm({ ...configForm, api_base_url: e.target.value })}
                      className="w-full mt-1 px-3 py-2 border rounded-lg text-sm"
                      placeholder="https://..."
                    />
                  </div>
                  <div>
                    <label className="text-sm text-gray-600">Default Model (optional)</label>
                    <input
                      type="text"
                      value={configForm.default_model}
                      onChange={(e) => setConfigForm({ ...configForm, default_model: e.target.value })}
                      className="w-full mt-1 px-3 py-2 border rounded-lg text-sm"
                      placeholder="model-name"
                    />
                  </div>
                  <div className="flex gap-3 pt-2">
                    <button
                      onClick={() => handleConfigure(configModal)}
                      disabled={configSaving}
                      className="flex-1 py-2.5 bg-brand-600 text-white rounded-lg font-medium hover:bg-brand-700 disabled:opacity-50"
                    >
                      {configSaving ? 'Saving...' : 'Save & Test'}
                    </button>
                    <button
                      onClick={() => setConfigModal(null)}
                      className="px-4 py-2.5 bg-gray-200 text-gray-700 rounded-lg font-medium hover:bg-gray-300"
                    >
                      Cancel
                    </button>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

function ProviderCard({ provider, onConfigure }: { provider: ProviderStatus; onConfigure: () => void }) {
  const capabilityLabels: Record<string, string> = {
    text_generation: 'Text',
    text_streaming: 'Stream',
    image_generation: 'Image Gen',
    image_edit: 'Edit',
    image_variation: 'Variation',
    image_upscale: 'Upscale',
    image_to_image: 'Img2Img',
    vision: 'Vision',
    embeddings: 'Embed',
    text_chat: 'Chat',
  }

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-5">
      <div className="flex items-start justify-between mb-3">
        <div>
          <h3 className="font-semibold text-sm">{provider.display_name}</h3>
          <span className="text-xs text-gray-400">{provider.is_local ? 'Local' : 'Cloud'}</span>
        </div>
        <div className="flex items-center gap-2">
          <span className={`w-2.5 h-2.5 rounded-full ${provider.is_healthy ? 'bg-green-500' : 'bg-gray-300'}`} />
          <span className="text-xs text-gray-500">{provider.is_healthy ? 'Online' : 'Offline'}</span>
        </div>
      </div>

      <div className="flex flex-wrap gap-1 mb-4">
        {provider.capabilities.map((cap) => (
          <span key={cap} className="text-xs px-1.5 py-0.5 bg-gray-100 text-gray-600 rounded">
            {capabilityLabels[cap] || cap}
          </span>
        ))}
      </div>

      <button
        onClick={onConfigure}
        className="w-full py-2 text-sm font-medium rounded-lg border border-gray-300 text-gray-700 hover:bg-gray-50 transition-colors"
      >
        Configure
      </button>
    </div>
  )
}
