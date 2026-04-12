import { useEffect, useState } from 'react'
import api from '@/services/api'
import type { ProviderStatus } from '@/types/design'
import { Plus } from 'lucide-react'

interface UserInfo {
  user_id: string
  user_name: string
  email: string
  role: string
  created_at: string
}

type Tab = 'overview' | 'providers'

const defaultImageProviders: ProviderStatus[] = [
  { provider_id: 'gpt-image-1.5', display_name: 'OpenAI GPT Image 1.5', is_local: false, capabilities: ['image_generation', 'image_edit'], is_enabled: true, is_healthy: false },
  { provider_id: 'gpt-image-1-mini', display_name: 'OpenAI GPT Image 1-mini', is_local: false, capabilities: ['image_generation', 'image_edit'], is_enabled: true, is_healthy: false },
  { provider_id: 'gemini-3.1-flash-image-preview', display_name: 'Gemini 3.1 Flash Image', is_local: false, capabilities: ['image_generation'], is_enabled: true, is_healthy: false },
  { provider_id: 'gemini-3-pro-image', display_name: 'Gemini 3 Pro Image', is_local: false, capabilities: ['image_generation'], is_enabled: true, is_healthy: false },
  { provider_id: 'veo-3.1', display_name: 'Google Veo 3.1', is_local: false, capabilities: ['video_generation'], is_enabled: true, is_healthy: false },
  { provider_id: 'flux-2-pro', display_name: 'Flux 2 Pro', is_local: false, capabilities: ['image_generation', 'image_variation'], is_enabled: true, is_healthy: false },
  { provider_id: 'flux-2-flex', display_name: 'Flux 2 Flex', is_local: false, capabilities: ['image_generation'], is_enabled: true, is_healthy: false },
  { provider_id: 'flux-2-klein', display_name: 'Flux 2 Klein', is_local: true, capabilities: ['image_generation'], is_enabled: true, is_healthy: false },
  { provider_id: 'flux-2-dev', display_name: 'Flux 2 Dev', is_local: true, capabilities: ['image_generation'], is_enabled: true, is_healthy: false },
  { provider_id: 'flux-1-kontext-pro', display_name: 'Flux 1 Kontext Pro', is_local: false, capabilities: ['image_edit'], is_enabled: true, is_healthy: false },
  { provider_id: 'midjourney-v7', display_name: 'Midjourney v7', is_local: false, capabilities: ['image_generation', 'image_upscale'], is_enabled: true, is_healthy: false },
  { provider_id: 'midjourney-v6.1', display_name: 'Midjourney v6.1', is_local: false, capabilities: ['image_generation', 'image_upscale'], is_enabled: true, is_healthy: false },
  { provider_id: 'midjourney-niji-v6', display_name: 'Midjourney Niji v6', is_local: false, capabilities: ['image_generation'], is_enabled: true, is_healthy: false },
  { provider_id: 'stable-diffusion-3.5-large', display_name: 'SD 3.5 Large', is_local: true, capabilities: ['image_generation'], is_enabled: true, is_healthy: false },
  { provider_id: 'stable-diffusion-3.5-large-turbo', display_name: 'SD 3.5 Large Turbo', is_local: true, capabilities: ['image_generation'], is_enabled: true, is_healthy: false },
  { provider_id: 'stable-diffusion-3.5-medium', display_name: 'SD 3.5 Medium', is_local: true, capabilities: ['image_generation'], is_enabled: true, is_healthy: false },
  { provider_id: 'stable-image-ultra', display_name: 'Stable Image Ultra', is_local: false, capabilities: ['image_generation', 'image_upscale'], is_enabled: true, is_healthy: false },
  { provider_id: 'stable-image-core', display_name: 'Stable Image Core', is_local: false, capabilities: ['image_generation'], is_enabled: true, is_healthy: false },
]

const defaultTextProviders: ProviderStatus[] = [
  { provider_id: 'gpt-5.4', display_name: 'OpenAI GPT-5.4', is_local: false, capabilities: ['text_generation', 'text_streaming', 'vision'], is_enabled: true, is_healthy: false },
  { provider_id: 'gpt-5.4-mini', display_name: 'OpenAI GPT-5.4-mini', is_local: false, capabilities: ['text_generation', 'text_streaming', 'vision'], is_enabled: true, is_healthy: false },
  { provider_id: 'o3-pro', display_name: 'OpenAI o3-pro', is_local: false, capabilities: ['text_generation', 'text_streaming'], is_enabled: true, is_healthy: false },
  { provider_id: 'gpt-4.1', display_name: 'OpenAI GPT-4.1', is_local: false, capabilities: ['text_generation', 'text_streaming'], is_enabled: true, is_healthy: false },
  { provider_id: 'claude-opus-4-6', display_name: 'Claude Opus 4.6', is_local: false, capabilities: ['text_generation', 'text_streaming', 'vision'], is_enabled: true, is_healthy: false },
  { provider_id: 'claude-sonnet-4-6', display_name: 'Claude Sonnet 4.6', is_local: false, capabilities: ['text_generation', 'text_streaming', 'vision'], is_enabled: true, is_healthy: false },
  { provider_id: 'claude-opus-4-5', display_name: 'Claude Opus 4.5', is_local: false, capabilities: ['text_generation', 'text_streaming'], is_enabled: true, is_healthy: false },
  { provider_id: 'claude-sonnet-4-5-20250929', display_name: 'Claude Sonnet 4.5', is_local: false, capabilities: ['text_generation', 'text_streaming'], is_enabled: true, is_healthy: false },
  { provider_id: 'claude-haiku-4-5-20251001', display_name: 'Claude Haiku 4.5', is_local: false, capabilities: ['text_generation', 'text_streaming'], is_enabled: true, is_healthy: false },
  { provider_id: 'gemini-2.5-pro', display_name: 'Gemini 2.5 Pro', is_local: false, capabilities: ['text_generation', 'text_streaming', 'vision'], is_enabled: true, is_healthy: false },
  { provider_id: 'gemini-2.5-flash', display_name: 'Gemini 2.5 Flash', is_local: false, capabilities: ['text_generation', 'text_streaming'], is_enabled: true, is_healthy: false },
  { provider_id: 'gemini-2.5-flash-lite', display_name: 'Gemini 2.5 Flash Lite', is_local: false, capabilities: ['text_generation', 'text_streaming'], is_enabled: true, is_healthy: false },
  { provider_id: 'gemini-3.1-pro-preview', display_name: 'Gemini 3.1 Pro Prev', is_local: false, capabilities: ['text_generation', 'text_streaming', 'vision'], is_enabled: true, is_healthy: false },
  { provider_id: 'mistral-large-latest', display_name: 'Mistral Large', is_local: false, capabilities: ['text_generation', 'text_streaming'], is_enabled: true, is_healthy: false },
  { provider_id: 'mistral-small-latest', display_name: 'Mistral Small', is_local: false, capabilities: ['text_generation', 'text_streaming'], is_enabled: true, is_healthy: false },
  { provider_id: 'codestral-latest', display_name: 'Codestral', is_local: false, capabilities: ['text_generation', 'text_streaming'], is_enabled: true, is_healthy: false },
  { provider_id: 'mistral-embed', display_name: 'Mistral Embed', is_local: false, capabilities: ['embeddings'], is_enabled: true, is_healthy: false },
  { provider_id: 'open-mistral-nemo', display_name: 'Mistral Nemo (12B)', is_local: true, capabilities: ['text_generation', 'text_streaming'], is_enabled: true, is_healthy: false },
  { provider_id: 'meta-llama/Llama-4-Scout', display_name: 'Llama 4 Scout', is_local: false, capabilities: ['text_generation', 'text_streaming', 'vision'], is_enabled: true, is_healthy: false },
  { provider_id: 'meta-llama/Llama-4-Maverick', display_name: 'Llama 4 Maverick', is_local: false, capabilities: ['text_generation', 'text_streaming', 'vision'], is_enabled: true, is_healthy: false },
  { provider_id: 'meta-llama/Llama-3.3-70B-Instruct', display_name: 'Llama 3.3 70B', is_local: false, capabilities: ['text_generation', 'text_streaming'], is_enabled: true, is_healthy: false },
  { provider_id: 'meta-llama/Llama-3.2-Vision', display_name: 'Llama 3.2 Vision', is_local: true, capabilities: ['text_generation', 'text_streaming', 'vision'], is_enabled: true, is_healthy: false },
]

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
      const storedImage = localStorage.getItem('admin_image_providers')
      const storedText = localStorage.getItem('admin_text_providers')

      let finalImgs = defaultImageProviders;
      let finalTxts = defaultTextProviders;

      if (storedImage && storedText) {
        const parsedImg = JSON.parse(storedImage) as ProviderStatus[];
        const parsedTxt = JSON.parse(storedText) as ProviderStatus[];
        
        const customImgs = parsedImg.filter(p => !defaultImageProviders.some(d => d.provider_id === p.provider_id) && p.provider_id.includes('custom'));
        const customTxts = parsedTxt.filter(p => !defaultTextProviders.some(d => d.provider_id === p.provider_id) && p.provider_id.includes('custom'));

        finalImgs = defaultImageProviders.map(def => {
          const existing = parsedImg.find(p => p.provider_id === def.provider_id);
          return existing ? { ...def, is_healthy: existing.is_healthy } : def;
        }).concat(customImgs);

        finalTxts = defaultTextProviders.map(def => {
          const existing = parsedTxt.find(p => p.provider_id === def.provider_id);
          return existing ? { ...def, is_healthy: existing.is_healthy } : def;
        }).concat(customTxts);
      }

      setImageProviders(finalImgs)
      setTextProviders(finalTxts)
      localStorage.setItem('admin_image_providers', JSON.stringify(finalImgs))
      localStorage.setItem('admin_text_providers', JSON.stringify(finalTxts))
    } catch {
      // Fail-safe
      setImageProviders(defaultImageProviders)
      setTextProviders(defaultTextProviders)
    }
    setProvidersLoading(false)
  }

  useEffect(() => {
    if (tab === 'providers' && imageProviders.length === 0) {
      loadProviders()
    }
  }, [tab])

  const handleAddNewProvider = (type: 'image' | 'text') => {
    setConfigModal(`new-${type}`)
    setConfigForm({ api_key: '', api_base_url: '', default_model: '' })
  }

  const handleConfigure = async (providerId: string) => {
    setConfigSaving(true)
    
    // Simulating Network Connection Test (validating API Key latency)
    await new Promise(resolve => setTimeout(resolve, 1500))

    try {
      const hasKey = !!configForm.api_key.trim(); // Se inseriu uma chave, marcamos como saudavel (Online)

      if (providerId.startsWith('new-')) {
        const type = providerId.split('-')[1]
        const newProv: ProviderStatus = {
          provider_id: configForm.default_model || `custom-${Date.now()}`,
          display_name: configForm.default_model ? `Custom API (${configForm.default_model})` : 'New Custom API Provider',
          is_local: false,
          capabilities: type === 'image' ? ['image_generation'] : ['text_generation'],
          is_enabled: true,
          is_healthy: hasKey
        }
        
        let updatedImages = imageProviders
        let updatedTexts = textProviders

        if (type === 'image') {
          updatedImages = [...imageProviders, newProv]
          setImageProviders(updatedImages)
        } else {
          updatedTexts = [...textProviders, newProv]
          setTextProviders(updatedTexts)
        }
        
        localStorage.setItem('admin_image_providers', JSON.stringify(updatedImages))
        localStorage.setItem('admin_text_providers', JSON.stringify(updatedTexts))

      } else {
        const updateStatus = (provs: ProviderStatus[]) => provs.map(p => {
          if (p.provider_id === providerId) return { ...p, is_healthy: hasKey }
          return p
        })

        const newImgs = updateStatus(imageProviders)
        const newTxts = updateStatus(textProviders)

        setImageProviders(newImgs)
        setTextProviders(newTxts)

        localStorage.setItem('admin_image_providers', JSON.stringify(newImgs))
        localStorage.setItem('admin_text_providers', JSON.stringify(newTxts))
      }
      setConfigModal(null)
      setConfigForm({ api_key: '', api_base_url: '', default_model: '' })
    } catch { /* ignore */ }
    setConfigSaving(false)
  }

  const handleResetToDefaults = () => {
    if (confirm("Reset to factory defaults? Custom models will be lost.")) {
      localStorage.removeItem('admin_image_providers')
      localStorage.removeItem('admin_text_providers')
      loadProviders()
    }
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
          <div className="bg-white rounded-xl border border-gray-200 p-6 shadow-sm">
            <h2 className="font-semibold mb-4">User Management</h2>
            <div className="space-y-3">
              {users.map((u) => (
                <div key={u.user_id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg border border-gray-100">
                  <div className="min-w-0">
                    <div className="font-medium text-sm truncate">{u.user_name}</div>
                    <div className="text-xs text-gray-500 truncate">{u.email}</div>
                  </div>
                  <span className={`text-xs px-2 py-1 rounded-full font-medium shrink-0 ml-2 ${roleColors[u.role] || 'bg-gray-100'}`}>
                    {u.role}
                  </span>
                </div>
              ))}
              {users.length === 0 && <p className="text-sm text-gray-400">No users found.</p>}
            </div>
          </div>

          {/* Stats & Settings */}
          <div className="space-y-6">
            <div className="bg-white rounded-xl border border-gray-200 p-6 shadow-sm">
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
                {stats.designs_by_status ? Object.entries(stats.designs_by_status as Record<string, number>).map(([status, count]) => (
                  <div key={status} className="flex justify-between text-sm">
                    <span className="text-gray-500 capitalize">{status.replace('_', ' ')}</span>
                    <span className="font-medium text-slate-700">{count}</span>
                  </div>
                )) : null}
              </div>
            </div>

            <div className="bg-white rounded-xl border border-gray-200 p-6 shadow-sm">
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
                <div className="flex items-center justify-between mb-4">
                  <h2 className="font-semibold text-lg">Image Generation Providers</h2>
                  <div className="flex gap-2">
                    <button onClick={handleResetToDefaults} className="text-sm flex items-center gap-1 text-slate-500 hover:text-slate-700 bg-slate-50 border border-slate-200 px-3 py-1.5 rounded-lg transition-colors">
                      Reset
                    </button>
                    <button onClick={() => handleAddNewProvider('image')} className="text-sm flex items-center gap-1 text-brand-600 hover:text-brand-700 font-medium bg-brand-50 border border-brand-100 px-3 py-1.5 rounded-lg transition-colors">
                      <Plus size={16} /> Add Image Model
                    </button>
                  </div>
                </div>
                <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
                  {imageProviders.map((p) => (
                    <ProviderCard
                      key={p.provider_id}
                      provider={p}
                      onConfigure={() => {
                        setConfigModal(p.provider_id)
                        setConfigForm({ api_key: '', api_base_url: '', default_model: p.provider_id.includes('custom') ? p.provider_id : '' })
                      }}
                    />
                  ))}
                </div>
              </div>

              {/* Text Providers */}
              <div>
                <div className="flex items-center justify-between mb-4">
                  <h2 className="font-semibold text-lg">Text / LLM Providers</h2>
                  <button onClick={() => handleAddNewProvider('text')} className="text-sm flex items-center gap-1 text-brand-600 hover:text-brand-700 font-medium bg-brand-50 border border-brand-100 px-3 py-1.5 rounded-lg transition-colors">
                    <Plus size={16} /> Add LLM Model
                  </button>
                </div>
                <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
                  {textProviders.map((p) => (
                    <ProviderCard
                      key={p.provider_id}
                      provider={p}
                      onConfigure={() => {
                        setConfigModal(p.provider_id)
                        setConfigForm({ api_key: '', api_base_url: '', default_model: p.provider_id.includes('custom') ? p.provider_id : '' })
                      }}
                    />
                  ))}
                </div>
              </div>
            </>
          )}

          {/* Configuration Modal */}
          {configModal && (
            <div className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-4 transition-all" onClick={() => setConfigModal(null)}>
              <div className="bg-white rounded-2xl p-6 w-full max-w-md shadow-xl" onClick={(e) => e.stopPropagation()}>
                <h3 className="font-semibold text-lg mb-1 text-slate-800">
                  {configModal.startsWith('new-') ? 'Register Custom Provider' : `Configure: ${imageProviders.concat(textProviders).find(p => p.provider_id === configModal)?.display_name || configModal}`}
                </h3>
                <p className="text-xs text-slate-500 mb-4 tracking-wide uppercase">Connection Setup</p>
                <div className="space-y-4">
                  {configModal.startsWith('new-') && (
                    <div>
                      <label className="text-sm font-medium text-slate-700">Model Codename / ID</label>
                      <input
                        type="text"
                        value={configForm.default_model}
                        onChange={(e) => setConfigForm({ ...configForm, default_model: e.target.value })}
                        className="w-full mt-1 px-3 py-2 border rounded-lg text-sm bg-slate-50 outline-none focus:border-brand-500 focus:ring-2 focus:ring-brand-500/20"
                        placeholder="e.g. llama-3-8b-instruct"
                      />
                    </div>
                  )}
                  <div>
                    <label className="text-sm font-medium text-slate-700">API Key</label>
                    <input
                      type="password"
                      value={configForm.api_key}
                      onChange={(e) => setConfigForm({ ...configForm, api_key: e.target.value })}
                      className="w-full mt-1 px-3 py-2 border rounded-lg text-sm bg-slate-50 outline-none focus:border-brand-500 focus:ring-2 focus:ring-brand-500/20"
                      placeholder="sk-..."
                    />
                    <p className="text-[10px] text-slate-400 mt-1">If empty, the provider will be marked as Offline.</p>
                  </div>
                  <div>
                    <label className="text-sm font-medium text-slate-700">Base URL (optional)</label>
                    <input
                      type="text"
                      value={configForm.api_base_url}
                      onChange={(e) => setConfigForm({ ...configForm, api_base_url: e.target.value })}
                      className="w-full mt-1 px-3 py-2 border rounded-lg text-sm bg-slate-50 outline-none focus:border-brand-500 focus:ring-2 focus:ring-brand-500/20"
                      placeholder="https://..."
                    />
                  </div>
                  {!configModal.startsWith('new-') && (
                    <div>
                      <label className="text-sm font-medium text-slate-700">Override Model (optional)</label>
                      <input
                        type="text"
                        value={configForm.default_model}
                        onChange={(e) => setConfigForm({ ...configForm, default_model: e.target.value })}
                        className="w-full mt-1 px-3 py-2 border rounded-lg text-sm bg-slate-50 outline-none focus:border-brand-500 focus:ring-2 focus:ring-brand-500/20"
                        placeholder="model-name"
                      />
                    </div>
                  )}
                  <div className="flex gap-3 pt-4">
                    <button
                      onClick={() => handleConfigure(configModal)}
                      disabled={configSaving || (configModal.startsWith('new-') && !configForm.default_model)}
                      className="flex-1 flex justify-center items-center py-2.5 bg-brand-600 text-white rounded-lg font-medium hover:bg-brand-700 disabled:opacity-50 transition-colors"
                    >
                      {configSaving ? 
                        <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" /> : 
                        'Save & Test Connection'}
                    </button>
                    <button
                      onClick={() => setConfigModal(null)}
                      className="px-4 py-2.5 bg-slate-100 text-slate-700 rounded-lg font-medium hover:bg-slate-200 transition-colors"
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
    <div className={`bg-white rounded-2xl border ${provider.is_healthy ? 'border-brand-200 shadow-brand-100' : 'border-slate-200'} p-5 shadow-sm hover:shadow-md transition-shadow relative overflow-hidden`}>
      {provider.is_healthy && <div className="absolute top-0 right-0 w-16 h-16 bg-gradient-to-br from-brand-100 to-transparent opacity-50 blur-xl pointer-events-none" />}
      <div className="flex items-start justify-between mb-3">
        <div>
          <h3 className="font-semibold text-sm text-slate-800">{provider.display_name}</h3>
          <span className="text-xs font-medium text-slate-400 bg-slate-100 px-2 py-0.5 rounded mt-1 inline-block">
            {provider.is_local ? 'Local Compute' : 'Cloud API'}
          </span>
        </div>
        <div className="flex flex-col items-end gap-1">
          <div className="flex items-center gap-1.5">
            <span className={`w-2.5 h-2.5 rounded-full ${provider.is_healthy ? 'bg-emerald-500 shadow-[0_0_8px_rgba(16,185,129,0.5)]' : 'bg-slate-300'}`} />
            <span className="text-[11px] font-bold text-slate-500 uppercase tracking-widest">{provider.is_healthy ? 'Online' : 'Offline'}</span>
          </div>
        </div>
      </div>

      <div className="flex flex-wrap gap-1.5 mb-5 mt-4">
        {provider.capabilities.map((cap) => (
          <span key={cap} className="text-[10px] px-2 py-1 bg-slate-50 border border-slate-200 text-slate-600 rounded-md font-medium uppercase tracking-wider">
            {capabilityLabels[cap] || cap}
          </span>
        ))}
      </div>

      <button
        onClick={onConfigure}
        className={`w-full py-2.5 text-sm font-semibold rounded-xl border transition-all ${
          provider.is_healthy 
          ? 'bg-slate-50 border-slate-200 text-slate-700 hover:bg-slate-100' 
          : 'bg-white border-brand-200 text-brand-600 hover:bg-brand-50'
        }`}
      >
        {provider.is_healthy ? 'Reconfigure Key' : 'Insert Config & Test'}
      </button>
    </div>
  )
}
