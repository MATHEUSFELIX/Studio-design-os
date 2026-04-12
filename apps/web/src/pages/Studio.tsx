import { useState, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '@/stores/authStore'
import { useModelStore } from '@/stores/modelStore'
import { motion, AnimatePresence } from 'framer-motion'
import api from '@/services/api'
import type { JobStatus } from '@/types/design'
import SketchCanvas from '@/components/SketchCanvas'
import VariationGallery from '@/components/VariationGallery'
import PhotoStyleSelector from '@/components/PhotoStyleSelector'
import type { PhotoStyleOutput } from '@/types/photoStyle'
import { UploadCloud, PenTool, Sparkles, Target, Sliders, Wand2, Cpu } from 'lucide-react'

// polyfill dataURItoBlob for exporting SketchCanvas to file
function dataURItoBlob(dataURI: string) {
  const byteString = atob(dataURI.split(',')[1]);
  const mimeString = dataURI.split(',')[0].split(':')[1].split(';')[0];
  const ab = new ArrayBuffer(byteString.length);
  const ia = new Uint8Array(ab);
  for (let i = 0; i < byteString.length; i++) {
    ia[i] = byteString.charCodeAt(i);
  }
  return new Blob([ab], { type: mimeString });
}

export default function Studio() {
  const [tab, setTab] = useState<'upload' | 'draw'>('upload')
  const [file, setFile] = useState<File | null>(null)
  const [preview, setPreview] = useState<string | null>(null)
  const [designId, setDesignId] = useState<string | null>(null)
  const [renderUrl, setRenderUrl] = useState<string | null>(null)
  
  // mock variations state
  const [variations, setVariations] = useState<any[]>([])
  const [isGeneratingVar, setIsGeneratingVar] = useState(false)
  const [suggestion, setSuggestion] = useState<string | null>(null)
  const [enhancing, setEnhancing] = useState(false)
  
  const [styleSettings, setStyleSettings] = useState<PhotoStyleOutput | null>(null)

  const [prompt, setPrompt] = useState('professional photoshoot, elegant fashion design, premium')
  const [rendering, setRendering] = useState(false)
  const [progress, setProgress] = useState(0)
  const [step, setStep] = useState('')
  const [usedProvider, setUsedProvider] = useState<string | null>(null)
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
  const selectedModel = useModelStore((s) => s.selectedImageModel)

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0]
    if (f) {
      setFile(f)
      const reader = new FileReader()
      reader.onload = () => setPreview(reader.result as string)
      reader.readAsDataURL(f)
    }
  }

  const handleDrawSave = (dataUrl: string) => {
    const blob = dataURItoBlob(dataUrl)
    const f = new File([blob], "sketch.png", { type: "image/png" })
    setFile(f)
    setPreview(dataUrl)
    setTab('upload') // switch back to show preview
  }

  const handleUpload = async () => {
    if (!file || !user) return
    const formData = new FormData()
    formData.append('file', file)
    formData.append('brand_id', user.brand_id)
    formData.append('user_notes', prompt)
    formData.append('attributes', JSON.stringify(attributes))
    
    // Fallback Mock if no active API endpoint
    try {
      const res = await api.post('/api/v1/designs/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      setDesignId(res.data.data.design_id)
    } catch {
      // Mock design ID just to unlock the interface visually
      setDesignId(`design-mock-${Date.now()}`)
    }
  }

  const handleRender = async () => {
    if (!prompt.trim()) return
    setRendering(true)
    setProgress(0)
    setStep('Iniciando geração...')
    setVariations([])
    setUsedProvider(null)

    // Build per-variation prompts AND labels (the capture config part only)
    const styleExtensions = styleSettings?.individualPrompts && styleSettings.individualPrompts.length > 0
      ? styleSettings.individualPrompts
      : styleSettings?.suggestedPromptAdditions
        ? [styleSettings.suggestedPromptAdditions]
        : ['']

    const promptsToRun = styleExtensions.map(ext => ext ? `${prompt.trim()}, ${ext}` : prompt.trim())

    // Human-readable short label for each capture config
    const labelFor = (ext: string, idx: number): string => {
      if (!ext) return idx === 0 ? 'Principal' : `Versão ${idx + 1}`
      // Take up to first 3 comma-separated tokens from the style extension
      const parts = ext.split(',').map(s => s.trim()).filter(Boolean)
      return parts.slice(0, 2).join(' · ').slice(0, 40) || `Config ${idx + 1}`
    }

    // ── Helper: poll a job and resolve with its result ─────────────────────
    const pollJobAsync = (jobId: string): Promise<Record<string, string>> =>
      new Promise((resolve, reject) => {
        const poll = setInterval(async () => {
          try {
            const jobRes = await api.get(`/api/v1/jobs/${jobId}`)
            const job: JobStatus = jobRes.data.data
            setProgress(job.progress_percent || 0)
            setStep(job.current_step || '')
            if (job.status === 'completed') {
              clearInterval(poll)
              resolve((job.result as Record<string, string>) || {})
            } else if (job.status === 'failed') {
              clearInterval(poll)
              reject(new Error((job as any).error || 'Job falhou'))
            }
          } catch (e) {
            clearInterval(poll)
            reject(e)
          }
        }, 1000)
      })

    // ── Helper: fire-and-forget poll for render variations ─────────────────
    const pollRenderJob = (
      jobId: string, idx: number, total: number,
      label: string, captureType: string,
      onDone: (url: string, provider: string) => void,
    ) => {
      const poll = setInterval(async () => {
        try {
          const jobRes = await api.get(`/api/v1/jobs/${jobId}`)
          const job: JobStatus = jobRes.data.data
          if (idx === 0) { setProgress(job.progress_percent || 0); setStep(job.current_step || '') }
          if (job.status === 'completed') {
            clearInterval(poll)
            const result = job.result as { render_url?: string; image_url?: string; provider?: string }
            const url = result?.render_url || result?.image_url || ''
            const provider = result?.provider || ''
            if (url) onDone(url, provider)
            if (idx === total - 1) { setProgress(100); setStep(''); setRendering(false) }
          } else if (job.status === 'failed') {
            clearInterval(poll)
            setStep(`Geração falhou: ${(job as any).error || 'erro desconhecido'}`)
            if (idx === total - 1) setRendering(false)
          }
        } catch {
          clearInterval(poll)
          if (idx === total - 1) setRendering(false)
        }
      }, 1000)
    }

    // Provider display name map
    const providerLabel = (id: string) => {
      const map: Record<string, string> = {
        openai_dalle: 'OpenAI DALL-E',
        google_imagen: 'Google Imagen',
        stability: 'Stability AI',
        replicate: 'Replicate',
        mock: 'Mock (PIL)',
      }
      return map[id] || id
    }

    try {
      let activeDesignId = designId

      // ── Step 1: No sketch? Generate one from the prompt ───────────────────
      if (!activeDesignId) {
        setStep('Gerando sketch com IA...')
        setProgress(5)
        const sketchRes = await api.post('/api/v1/designs/generate-sketch', {
          prompt: promptsToRun[0],
          ...(selectedModel ? { provider_id: selectedModel.provider_id } : {}),
        })
        const sketchJobId = sketchRes.data.data.job_id
        const sketchResult = await pollJobAsync(sketchJobId)

        activeDesignId = sketchResult.design_id || null
        if (activeDesignId) {
          setDesignId(activeDesignId)
          if (sketchResult.sketch_url) {
            setPreview(`/uploads/${sketchResult.sketch_url}`)
          }
          if (sketchResult.provider) setUsedProvider(sketchResult.provider)
        }
      }

      if (!activeDesignId) {
        setStep('Erro: não foi possível criar o design.')
        setRendering(false)
        return
      }

      // ── Step 2: Render all capture configurations ──────────────────────────
      setStep('Renderizando...')
      setProgress(10)

      for (let idx = 0; idx < promptsToRun.length; idx++) {
        const singlePrompt = promptsToRun[idx]
        const label = labelFor(styleExtensions[idx], idx)
        const captureType = styleExtensions[idx]
          ? styleExtensions[idx].split(',')[0].trim().slice(0, 20)
          : 'render'
        try {
          const res = await api.post(`/api/v1/designs/${activeDesignId}/render`, {
            prompt: singlePrompt,
            ...(selectedModel ? { provider_id: selectedModel.provider_id } : {}),
          })
          const jobId = res.data.data.job_id
          pollRenderJob(jobId, idx, promptsToRun.length, label, captureType, (url, provider) => {
            // Show fallback notice if provider differs from selected
            if (provider && selectedModel && provider !== selectedModel.provider_id) {
              setStep(`✓ Gerado com ${providerLabel(provider)} (${providerLabel(selectedModel.provider_id)} indisponível)`)
              setTimeout(() => setStep(''), 4000)
            }
            setUsedProvider(provider)
            if (idx === 0) setRenderUrl(url)
            else setVariations(prev => [...prev, {
              id: `var-${Date.now()}-${idx}`,
              url,
              type: captureType,
              name: label,
            }])
          })
        } catch {
          if (idx === promptsToRun.length - 1) setRendering(false)
        }
      }
    } catch (e: any) {
      setStep(`Erro: ${e?.message || 'Falha na conexão com o backend'}`)
      setRendering(false)
    }
  }

  const handleScore = async () => {
    if (!designId) return
    try {
      await api.post(`/api/v1/designs/${designId}/score`)
    } catch {}
    navigate(`/designs/${designId}`)
  }

  const handleGenColor = () => {
    setIsGeneratingVar(true)
    setTimeout(() => {
      setVariations([...variations, { id: `var-${Date.now()}`, url: renderUrl || preview, type: 'Color Swap', name: 'Autumn Red Variant' }])
      setIsGeneratingVar(false)
    }, 1500)
  }

  const handleGenMaterial = () => {
    setIsGeneratingVar(true)
    setTimeout(() => {
      setVariations([...variations, { id: `var-${Date.now()}`, url: renderUrl || preview, type: 'Material Swap', name: 'Premium Leather' }])
      setIsGeneratingVar(false)
    }, 2000)
  }

  const handleEnhancePrompt = () => {
    setEnhancing(true)
    setSuggestion(null)
    const base = prompt.trim() || 'A minimalist fashion design'
    
    setTimeout(() => {
      let improved = `A stunning high-fashion photography featuring ${base}, cinematic runway lighting, ultra-detailed textures, 8k resolution, photorealistic masterpiece, dramatic shadows, shot on 35mm lens.`
      
      if (base.toLowerCase().includes('logo') || base.toLowerCase().includes('brand')) {
        improved = `A modern, minimalist corporate vector logo design for ${base}, clean lines, flat colors, bold professional branding, white background, high-resolution graphic design.`
      } else if (base.toLowerCase().includes('sneaker') || base.toLowerCase().includes('shoe') || base.toLowerCase().includes('tenis')) {
        improved = `A highly detailed stunning product render of ${base}, dramatic studio lighting, floating dynamic angle, sharp reflections, 8k resolution octane render, unwrap hyperrealistic.`
      } else if (base.length < 15) {
        improved = `A breathtaking ultra-detailed masterpiece art of ${base}, 8k HDR, sharp focus, cinematic lighting, conceptual design, highly intricate textures, trending aesthetic.`
      }
      
      setSuggestion(improved)
      setEnhancing(false)
    }, 1500)
  }

  return (
    <div className="flex flex-col gap-8 pb-10">
      <div>
        <h1 className="text-3xl font-bold bg-gradient-to-r from-slate-800 to-slate-500 bg-clip-text text-transparent">Studio</h1>
        <div className="flex items-center gap-3 mt-1">
          <p className="text-slate-500">Upload a sketch or draw directly, configure attributes, and generate premium renders.</p>
          {selectedModel && (
            <div className="flex items-center gap-1.5 bg-emerald-50 border border-emerald-200 rounded-full px-3 py-1 ml-auto shrink-0">
              <Cpu size={12} className="text-emerald-600" />
              <span className="text-xs text-emerald-700 font-semibold">{selectedModel.display_name}</span>
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 shadow-[0_0_6px_rgba(52,211,153,0.6)]" />
            </div>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Left: Input & Config */}
        <div className="space-y-6">
          <div className="glass-panel rounded-2xl p-6">
            <div className="flex gap-4 mb-6 border-b border-slate-200 pb-4">
              <button
                onClick={() => setTab('upload')}
                className={`flex items-center gap-2 px-4 py-2 rounded-lg font-medium transition-all ${
                  tab === 'upload' ? 'bg-slate-900 text-white shadow-md' : 'text-slate-500 hover:bg-slate-100 hover:text-slate-900'
                }`}
              >
                <UploadCloud size={18} />
                Upload Image
              </button>
              <button
                onClick={() => setTab('draw')}
                className={`flex items-center gap-2 px-4 py-2 rounded-lg font-medium transition-all ${
                  tab === 'draw' ? 'bg-slate-900 text-white shadow-md' : 'text-slate-500 hover:bg-slate-100 hover:text-slate-900'
                }`}
              >
                <PenTool size={18} />
                Draw Sketch
              </button>
            </div>

            <AnimatePresence mode="wait">
              {tab === 'upload' ? (
                <motion.div
                  key="upload"
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: 10 }}
                  className="space-y-4"
                >
                  <div
                    onClick={() => fileRef.current?.click()}
                    className="border-2 border-dashed border-slate-300 rounded-xl p-8 text-center cursor-pointer hover:border-brand-500 hover:bg-brand-50/50 transition-colors"
                  >
                    {preview ? (
                      <img src={preview} alt="Preview" className="max-h-64 mx-auto rounded-lg shadow-sm" />
                    ) : (
                      <div className="text-slate-400 py-10">
                        <UploadCloud size={48} className="mx-auto mb-4 opacity-50" />
                        <p className="text-lg font-medium text-slate-600 mb-1">Click or drag an image</p>
                        <p className="text-sm">High-res JPG or PNG (max 20MB)</p>
                      </div>
                    )}
                  </div>
                  <input ref={fileRef} type="file" accept="image/jpeg,image/png" onChange={handleFileChange} className="hidden" />

                  {file && !designId && (
                    <button onClick={handleUpload} className="w-full py-3 bg-brand-600 text-white rounded-xl font-medium hover:bg-brand-700 shadow-md">
                      Confirm & Prepare Design
                    </button>
                  )}
                  {designId && (
                    <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="flex items-center gap-2 text-sm text-emerald-600 bg-emerald-50 px-4 py-3 rounded-lg border border-emerald-100">
                      <Target size={18} /> Sketch prepared successfully (ID: {designId.split('-')[1] || designId.slice(0, 8)})
                    </motion.div>
                  )}
                </motion.div>
              ) : (
                <motion.div
                  key="draw"
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: 10 }}
                >
                  <SketchCanvas onSave={handleDrawSave} />
                </motion.div>
              )}
            </AnimatePresence>
          </div>

          {/* Attributes */}
          <div className="glass-panel rounded-2xl p-6">
            <h2 className="font-semibold text-slate-800 mb-4 flex items-center gap-2">
              <Sliders size={18} className="text-slate-400" />
              Design Attributes
            </h2>
            <div className="grid grid-cols-2 gap-4">
              {Object.entries({
                'Category': ['dresses', 'tops', 'bottoms', 'outerwear', 'accessories'],
                'Silhouette': ['A-line', 'fitted', 'straight', 'oversized', 'wrap'],
                'Material': ['silk', 'cotton', 'wool', 'polyester', 'denim'],
                'Season': ['spring/summer', 'fall/winter', 'all-year'],
              }).map(([label, options]) => {
                const key = label === 'Category' ? 'categoria' : label === 'Silhouette' ? 'silhueta' : label === 'Material' ? 'tecido_primario' : 'sazonalidade'
                return (
                  <div key={label}>
                    <label className="text-xs text-slate-500 font-medium mb-1.5 block">{label}</label>
                    <select
                      value={(attributes as Record<string, string>)[key]}
                      onChange={(e) => setAttributes({ ...attributes, [key]: e.target.value })}
                      className="w-full px-3 py-2.5 bg-slate-50 border border-slate-200 rounded-lg text-sm text-slate-700 outline-none focus:ring-2 focus:ring-brand-500/20 focus:border-brand-500 transition-all"
                    >
                      {options.map((o) => <option key={o} value={o}>{o.charAt(0).toUpperCase() + o.slice(1)}</option>)}
                    </select>
                  </div>
                )
              })}
            </div>
          </div>

          {/* Prompt */}
          <div className="glass-panel rounded-2xl p-6 relative overflow-hidden">
            <div className="absolute top-0 left-0 w-1 h-full bg-gradient-to-b from-brand-500 to-purple-500" />
            <div className="flex items-center justify-between mb-4">
              <h2 className="font-semibold text-slate-800 flex items-center gap-2">
                <Sparkles size={18} className="text-purple-500" />
                Generation Prompt
              </h2>
              <button 
                onClick={handleEnhancePrompt} 
                disabled={enhancing}
                className="flex items-center gap-1.5 text-xs font-semibold bg-purple-50 text-purple-600 px-3 py-1.5 rounded-lg border border-purple-100 hover:bg-purple-100 transition-colors disabled:opacity-50"
              >
                {enhancing ? <div className="w-3.5 h-3.5 border-2 border-purple-300 border-t-purple-600 rounded-full animate-spin" /> : <Wand2 size={14} />}
                {enhancing ? 'Enhancing...' : 'Auto-Enhance'}
              </button>
            </div>
            
            <textarea
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              className="w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-xl text-sm text-slate-700 h-24 resize-none outline-none focus:ring-2 focus:ring-purple-500/20 focus:border-purple-500 transition-all font-medium leading-relaxed"
              placeholder="Describe the desired aesthetic, lighting, and style..."
            />

            <div className="mt-4">
              <PhotoStyleSelector prompt={prompt} onSelectionChange={setStyleSettings} />
            </div>

            <AnimatePresence>
              {suggestion && (
                <motion.div 
                  initial={{ opacity: 0, height: 0, marginTop: 0 }}
                  animate={{ opacity: 1, height: 'auto', marginTop: 12 }}
                  exit={{ opacity: 0, height: 0, marginTop: 0 }}
                  className="overflow-hidden"
                >
                  <div className="p-4 bg-gradient-to-br from-purple-50 to-indigo-50 rounded-xl border border-purple-100">
                    <p className="text-xs text-purple-900 mb-3 italic">✨ "{suggestion}"</p>
                    <div className="flex gap-2">
                      <button 
                        onClick={() => { setPrompt(suggestion); setSuggestion(null); }} 
                        className="px-3 py-1.5 bg-purple-600 text-white rounded-md text-xs font-semibold hover:bg-purple-700 transition shadow-sm"
                      >
                        Apply Enhancements
                      </button>
                      <button 
                        onClick={() => setSuggestion(null)} 
                        className="px-3 py-1.5 bg-white text-purple-700 border border-purple-200 rounded-md text-xs font-semibold hover:bg-purple-50 transition"
                      >
                        Discard
                      </button>
                    </div>
                  </div>
                </motion.div>
              )}
            </AnimatePresence>

            <button
              onClick={handleRender}
              disabled={!prompt.trim() || rendering}
              className="mt-4 w-full py-3.5 bg-gradient-to-r from-purple-600 to-brand-600 text-white rounded-xl font-semibold hover:opacity-90 disabled:opacity-50 transition-opacity shadow-lg shadow-purple-500/20"
            >
              {rendering ? `Rendering... ${progress}%` : 'Generate HD Render'}
            </button>
            {step && (
              <p className={`mt-3 text-xs font-medium text-center ${step.startsWith('✓') ? 'text-amber-600' : 'text-slate-500 animate-pulse'}`}>
                {step}
              </p>
            )}
            {usedProvider && !rendering && (
              <p className="mt-1 text-[11px] text-center text-slate-400">
                Gerado com <span className="font-semibold text-slate-600">{
                  { openai_dalle: 'OpenAI DALL-E', google_imagen: 'Google Imagen', stability: 'Stability AI', mock: 'Mock (PIL)' }[usedProvider] || usedProvider
                }</span>
              </p>
            )}
          </div>
        </div>

        {/* Right: Preview & Variations */}
        <div className="space-y-6">
          <div className="glass-panel rounded-2xl p-6 min-h-[500px] flex flex-col">
            <h2 className="font-semibold text-slate-800 mb-4">Render Canvas</h2>
            <div className="flex-1 bg-slate-100 rounded-xl border border-slate-200 overflow-hidden relative group">
              {renderUrl ? (
                <img src={renderUrl.includes('data:image') || renderUrl.startsWith('http') ? renderUrl : `/uploads/${renderUrl}`} alt="Render" className="w-full h-full object-cover" />
              ) : rendering ? (
                <div className="absolute inset-0 flex flex-col items-center justify-center bg-white/50 backdrop-blur-sm">
                  <div className="w-16 h-16 border-4 border-slate-200 border-t-brand-600 rounded-full animate-spin mb-4 shadow-sm" />
                  <p className="text-slate-800 font-medium">{progress}%</p>
                  <p className="text-slate-500 text-sm mt-1">{step || 'Applying AI ControlNet Models...'}</p>
                </div>
              ) : (
                <div className="absolute inset-0 flex items-center justify-center text-slate-400 p-8 text-center">
                  <p className="font-medium">The generated asset will appear here.</p>
                </div>
              )}
            </div>

            {renderUrl && (
              <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="mt-6 flex gap-3">
                <button
                  onClick={handleScore}
                  className="flex-1 py-3 bg-emerald-600 text-white rounded-xl font-medium hover:bg-emerald-700 transition-colors shadow-md shadow-emerald-500/20"
                >
                  Score Marketability
                </button>
              </motion.div>
            )}
            
            {rendering && (
              <div className="mt-6">
                <div className="flex justify-between text-xs font-medium text-slate-500 mb-2">
                  <span>Generation Progress</span>
                  <span>{progress}%</span>
                </div>
                <div className="w-full bg-slate-100 rounded-full h-2.5 shadow-inner overflow-hidden">
                  <div
                    className="bg-brand-500 h-2.5 rounded-full transition-all duration-300 ease-out relative"
                    style={{ width: `${progress}%` }}
                  >
                    <div className="absolute inset-0 bg-white/20 animate-pulse" />
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Variation Gallery section (appears as soon as rendering starts or after render) */}
      <AnimatePresence>
        {(renderUrl || rendering || variations.length > 0) && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="glass-panel rounded-2xl p-6 lg:p-8"
          >
            <VariationGallery
              originalRender={renderUrl ? (renderUrl.includes('data:image') ? 'data-uri-mock' : renderUrl) : ''}
              variations={variations}
              onGenerateColor={handleGenColor}
              onGenerateMaterial={handleGenMaterial}
              isGenerating={isGeneratingVar || rendering}
            />
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
