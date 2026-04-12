import React, { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Download, RefreshCw, Layers } from 'lucide-react'

interface Variation {
  id: string
  url: string
  type: string
  name: string
}

interface VariationGalleryProps {
  originalRender: string
  variations: Variation[]
  onGenerateColor: () => void
  onGenerateMaterial: () => void
  isGenerating?: boolean
}

export default function VariationGallery({
  originalRender,
  variations,
  onGenerateColor,
  onGenerateMaterial,
  isGenerating
}: VariationGalleryProps) {
  const [selectedVar, setSelectedVar] = useState<string | null>(null)

  const displayImg = selectedVar
    ? variations.find((v) => v.id === selectedVar)?.url || originalRender
    : originalRender

  return (
    <div className="flex flex-col gap-6">
      <div className="flex justify-between items-end">
        <div>
          <h2 className="text-xl font-bold text-slate-800">Variation Gallery</h2>
          <p className="text-sm text-slate-500">Explore different materials and colors for your design</p>
        </div>
        <div className="flex gap-2">
          <button
            onClick={onGenerateColor}
            disabled={isGenerating}
            className="px-4 py-2 bg-white text-slate-700 border border-slate-200 rounded-lg hover:border-brand-400 hover:text-brand-600 transition-colors shadow-sm disabled:opacity-50 font-medium text-sm flex items-center gap-2"
          >
            {isGenerating ? <RefreshCw size={16} className="animate-spin" /> : <Layers size={16} />}
            New Color
          </button>
          <button
            onClick={onGenerateMaterial}
            disabled={isGenerating}
            className="px-4 py-2 bg-gradient-to-r from-brand-600 to-purple-600 text-white rounded-lg hover:opacity-90 transition-opacity shadow-md shadow-brand-500/20 disabled:opacity-50 font-medium text-sm flex items-center gap-2"
          >
            {isGenerating ? <RefreshCw size={16} className="animate-spin" /> : <Layers size={16} />}
            New Material
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="md:col-span-2 space-y-4">
          {/* Main Display */}
          <div className="glass-panel overflow-hidden rounded-2xl aspect-[4/3] flex items-center justify-center p-2">
            <AnimatePresence mode="wait">
              <motion.div
                key={displayImg}
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 1.05 }}
                transition={{ duration: 0.4 }}
                className="w-full h-full rounded-xl overflow-hidden shadow-inner"
              >
                <img src={displayImg.includes('data:image') || displayImg.startsWith('http') ? displayImg : `/uploads/${displayImg}`} alt="Selected Variation" className="w-full h-full object-cover" />
              </motion.div>
            </AnimatePresence>
          </div>
        </div>

        {/* Thumbnails */}
        <div className="flex flex-col gap-3">
          <h3 className="text-sm font-semibold text-slate-700 uppercase tracking-wider mb-1">Generated Versions</h3>
          
          <div className="grid grid-cols-2 gap-3 overflow-y-auto pr-2 max-h-[400px] custom-scrollbar">
            {/* Original Card */}
            <motion.div
              layoutId="orig"
              onClick={() => setSelectedVar(null)}
              className={`relative cursor-pointer rounded-xl overflow-hidden aspect-square border-2 transition-all ${
                selectedVar === null ? 'border-brand-500 shadow-md ring-2 ring-brand-500/20' : 'border-transparent hover:border-slate-300'
              }`}
            >
              <img src={originalRender.includes('data:image') || originalRender.startsWith('http') ? originalRender : `/uploads/${originalRender}`} className="w-full h-full object-cover" />
              <div className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/70 to-transparent p-2">
                <p className="text-white text-xs font-medium">Original</p>
              </div>
            </motion.div>

            {/* Variation Cards */}
            <AnimatePresence>
              {variations.map((v) => (
                <motion.div
                  key={v.id}
                  layoutId={v.id}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  onClick={() => setSelectedVar(v.id)}
                  className={`relative cursor-pointer rounded-xl overflow-hidden aspect-square border-2 transition-all ${
                    selectedVar === v.id ? 'border-brand-500 shadow-md ring-2 ring-brand-500/20' : 'border-transparent hover:border-slate-300'
                  }`}
                >
                  <img src={v.url.includes('data:image') || v.url.startsWith('http') ? v.url : `/uploads/${v.url}`} className="w-full h-full object-cover" />
                  <div className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/70 to-transparent p-2">
                    <p className="text-white text-xs font-medium truncate">{v.name}</p>
                    <p className="text-white/70 text-[10px] uppercase">{v.type}</p>
                  </div>
                </motion.div>
              ))}
            </AnimatePresence>
          </div>
          
          {selectedVar && (
             <button className="mt-auto w-full py-2.5 bg-slate-900 text-white rounded-lg flex items-center justify-center gap-2 hover:bg-slate-800 transition-colors text-sm font-medium">
               <Download size={16} />
               Download Active V.
             </button>
          )}
        </div>
      </div>
    </div>
  )
}
