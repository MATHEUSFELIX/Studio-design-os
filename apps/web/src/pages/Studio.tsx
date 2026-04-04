import { useState, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '@/stores/authStore'
import api from '@/services/api'
import type { JobStatus } from '@/types/design'

export default function Studio() {
  const [file, setFile] = useState<File | null>(null)
  const [preview, setPreview] = useState<string | null>(null)
  const [designId, setDesignId] = useState<string | null>(null)
  const [renderUrl, setRenderUrl] = useState<string | null>(null)
  const [prompt, setPrompt] = useState('professional photoshoot, elegant fashion design, premium')
  const [rendering, setRendering] = useState(false)
  const [progress, setProgress] = useState(0)
  const [step, setStep] = useState('')
  const [attributes, setAttributes] = useState({
    categoria: 'dresses',
    silhueta: 'A-line',
    tecido_primario: 'silk',
    cor_hex: '#e74c3c',
    sazonalidade: 'spring/summer',
  })
  const fileRef = useRef<HTMLInputElement>(null)
  const user = useAuthStore((s) => s.user)
  const navigate = useNavigate()

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0]
    if (f) {
      setFile(f)
      const reader = new FileReader()
      reader.onload = () => setPreview(reader.result as string)
      reader.readAsDataURL(f)
    }
  }

  const handleUpload = async () => {
    if (!file || !user) return
    const formData = new FormData()
    formData.append('file', file)
    formData.append('brand_id', user.brand_id)
    formData.append('user_notes', prompt)
    formData.append('attributes', JSON.stringify(attributes))
    const res = await api.post('/api/v1/designs/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    setDesignId(res.data.data.design_id)
  }

  const handleRender = async () => {
    if (!designId) return
    setRendering(true)
    setProgress(0)

    const res = await api.post(`/api/v1/designs/${designId}/render`, { prompt })
    const jobId = res.data.data.job_id

    const poll = setInterval(async () => {
      const jobRes = await api.get(`/api/v1/jobs/${jobId}`)
      const job: JobStatus = jobRes.data.data
      setProgress(job.progress_percent || 0)
      setStep(job.current_step || '')

      if (job.status === 'completed') {
        clearInterval(poll)
        setRendering(false)
        const result = job.result as { render_url?: string }
        if (result?.render_url) setRenderUrl(result.render_url)
      } else if (job.status === 'failed') {
        clearInterval(poll)
        setRendering(false)
      }
    }, 1000)
  }

  const handleScore = async () => {
    if (!designId) return
    await api.post(`/api/v1/designs/${designId}/score`)
    navigate(`/designs/${designId}`)
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Design Studio</h1>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 lg:gap-8">
        {/* Left: Upload & Controls */}
        <div className="space-y-6">
          {/* Upload */}
          <div className="bg-white rounded-xl border border-gray-200 p-6">
            <h2 className="font-semibold mb-4">Upload Sketch</h2>
            <div
              onClick={() => fileRef.current?.click()}
              className="border-2 border-dashed border-gray-300 rounded-xl p-8 text-center cursor-pointer hover:border-brand-400 transition-colors"
            >
              {preview ? (
                <img src={preview} alt="Preview" className="max-h-64 mx-auto rounded-lg" />
              ) : (
                <div className="text-gray-400">
                  <p className="text-lg mb-1">Click or drag to upload</p>
                  <p className="text-sm">JPG, PNG (max 20MB)</p>
                </div>
              )}
            </div>
            <input ref={fileRef} type="file" accept="image/jpeg,image/png" onChange={handleFileChange} className="hidden" />

            {file && !designId && (
              <button onClick={handleUpload} className="mt-4 w-full py-2.5 bg-brand-600 text-white rounded-lg font-medium hover:bg-brand-700">
                Upload Sketch
              </button>
            )}
            {designId && <p className="mt-3 text-sm text-green-600">Sketch uploaded! ID: {designId.slice(0, 8)}...</p>}
          </div>

          {/* Attributes */}
          <div className="bg-white rounded-xl border border-gray-200 p-6">
            <h2 className="font-semibold mb-4">Design Attributes</h2>
            <div className="grid grid-cols-2 gap-3">
              {Object.entries({
                'Category': ['dresses', 'tops', 'bottoms', 'outerwear', 'accessories'],
                'Silhouette': ['A-line', 'fitted', 'straight', 'oversized', 'wrap'],
                'Material': ['silk', 'cotton', 'wool', 'polyester', 'denim'],
                'Season': ['spring/summer', 'fall/winter', 'all-year'],
              }).map(([label, options]) => {
                const key = label === 'Category' ? 'categoria' : label === 'Silhouette' ? 'silhueta' : label === 'Material' ? 'tecido_primario' : 'sazonalidade'
                return (
                  <div key={label}>
                    <label className="text-xs text-gray-500">{label}</label>
                    <select
                      value={(attributes as Record<string, string>)[key]}
                      onChange={(e) => setAttributes({ ...attributes, [key]: e.target.value })}
                      className="w-full mt-1 px-3 py-2 border rounded-lg text-sm"
                    >
                      {options.map((o) => <option key={o} value={o}>{o}</option>)}
                    </select>
                  </div>
                )
              })}
            </div>
          </div>

          {/* Prompt */}
          <div className="bg-white rounded-xl border border-gray-200 p-6">
            <h2 className="font-semibold mb-4">Generation Prompt</h2>
            <textarea
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              className="w-full px-3 py-2 border rounded-lg text-sm h-20 resize-none"
              placeholder="Describe the design..."
            />
            <button
              onClick={handleRender}
              disabled={!designId || rendering}
              className="mt-3 w-full py-2.5 bg-purple-600 text-white rounded-lg font-medium hover:bg-purple-700 disabled:opacity-50"
            >
              {rendering ? `Rendering... ${progress}%` : 'Generate Render'}
            </button>
            {step && <p className="mt-2 text-xs text-gray-500">{step}</p>}
          </div>
        </div>

        {/* Right: Preview */}
        <div className="space-y-6">
          <div className="bg-white rounded-xl border border-gray-200 p-6">
            <h2 className="font-semibold mb-4">Render Preview</h2>
            <div className="aspect-square bg-gray-100 rounded-xl flex items-center justify-center overflow-hidden">
              {renderUrl ? (
                <img src={`/uploads/${renderUrl}`} alt="Render" className="w-full h-full object-cover" />
              ) : rendering ? (
                <div className="text-center">
                  <div className="w-16 h-16 border-4 border-brand-600 border-t-transparent rounded-full animate-spin mx-auto mb-4" />
                  <p className="text-gray-500">{progress}% — {step}</p>
                </div>
              ) : (
                <p className="text-gray-400">Upload a sketch and generate a render</p>
              )}
            </div>

            {renderUrl && (
              <div className="mt-4 flex gap-3">
                <button
                  onClick={handleScore}
                  className="flex-1 py-2.5 bg-green-600 text-white rounded-lg font-medium hover:bg-green-700"
                >
                  Score This Design
                </button>
                <button className="flex-1 py-2.5 bg-gray-200 text-gray-700 rounded-lg font-medium hover:bg-gray-300">
                  Generate Variations
                </button>
              </div>
            )}
          </div>

          {rendering && (
            <div className="bg-white rounded-xl border border-gray-200 p-6">
              <h3 className="font-medium text-sm mb-3">Progress</h3>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div
                  className="bg-brand-600 h-2 rounded-full transition-all duration-500"
                  style={{ width: `${progress}%` }}
                />
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
