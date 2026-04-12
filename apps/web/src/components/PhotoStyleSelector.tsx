import React, { useState, useEffect, useMemo } from 'react';
import { Sparkles, X, Check, CheckSquare, Settings2, Image as ImageIcon, UserCircle } from 'lucide-react';
import { PhotoStyleUIMode, PhotoStyleOutput } from '../types/photoStyle';
import { modes, resolveEffectiveSelection } from '../utils/photoStyleLogic';

interface PhotoStyleSelectorProps {
  prompt: string;
  onSelectionChange: (output: PhotoStyleOutput) => void;
}

export default function PhotoStyleSelector({ prompt, onSelectionChange }: PhotoStyleSelectorProps) {
  const [userMode, setUserMode] = useState<PhotoStyleUIMode>('auto_detect');
  const [userSelectedItems, setUserSelectedItems] = useState<string[]>([]);
  
  const resolution = useMemo(() => {
    return resolveEffectiveSelection(prompt, userMode, userSelectedItems);
  }, [prompt, userMode, userSelectedItems]);

  useEffect(() => {
    onSelectionChange(resolution);
  }, [resolution, onSelectionChange]);

  const toggleItem = (itemId: string) => {
    setUserSelectedItems(prev => 
      prev.includes(itemId) 
        ? prev.filter(i => i !== itemId)
        : [...prev, itemId]
    );
  };

  const currentModeData = modes[resolution.effectiveMode];
  if (!currentModeData) return null;

  const handleSelectAll = () => {
    const allIds = currentModeData.items.map(i => i.id);
    setUserSelectedItems(allIds);
  };

  const handleClear = () => {
    setUserSelectedItems([]);
  };

  const handleApplyPreset = (presetItems: string[]) => {
    setUserSelectedItems(presetItems);
  };

  // Group items by category for structured UX
  const groupedItems = currentModeData.items.reduce((acc, item) => {
    if (!acc[item.category]) acc[item.category] = [];
    acc[item.category].push(item);
    return acc;
  }, {} as Record<string, typeof currentModeData.items>);

  return (
    <div className="bg-white border border-slate-200 rounded-xl p-5 mb-6 shadow-sm space-y-5">
      {/* Header & Mode Switcher */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-100 pb-4">
        <div>
          <h3 className="font-semibold text-slate-800 flex items-center gap-2">
            <Settings2 size={18} className={resolution.selectionSource === 'model_auto' ? 'text-purple-500' : 'text-brand-500'} />
            Configuração de Captura
          </h3>
          <p className="text-xs text-slate-500 mt-1">
            {resolution.reasoningSummary}
          </p>
        </div>
        
        <div className="flex bg-slate-100 p-1 rounded-lg">
          <button
            onClick={() => { setUserMode('auto_detect'); setUserSelectedItems([]); }}
            className={`px-3 py-1.5 text-xs font-medium rounded-md flex items-center gap-1.5 transition-all ${
              userMode === 'auto_detect' ? 'bg-white shadow-sm text-purple-600' : 'text-slate-600 hover:bg-slate-200'
            }`}
          >
            <Sparkles size={14} /> Auto-Detect
          </button>
          <button
            onClick={() => setUserMode('person_wearing_clothes')}
            className={`px-3 py-1.5 text-xs font-medium rounded-md flex items-center gap-1.5 transition-all ${
              userMode === 'person_wearing_clothes' ? 'bg-white shadow-sm text-slate-800' : 'text-slate-600 hover:bg-slate-200'
            }`}
          >
            <UserCircle size={14} /> Na Modelo
          </button>
          <button
            onClick={() => setUserMode('product_only')}
            className={`px-3 py-1.5 text-xs font-medium rounded-md flex items-center gap-1.5 transition-all ${
              userMode === 'product_only' ? 'bg-white shadow-sm text-slate-800' : 'text-slate-600 hover:bg-slate-200'
            }`}
          >
            <ImageIcon size={14} /> Só Produto
          </button>
        </div>
      </div>

      {/* Toolbars & Presets */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap gap-2">
          {Object.entries(currentModeData.recommended_presets).map(([key, items]) => (
             <button
                key={key}
                onClick={() => handleApplyPreset(items)}
                className="text-[11px] font-semibold bg-slate-50 text-slate-600 border border-slate-200 px-3 py-1 rounded-full hover:bg-brand-50 hover:text-brand-600 hover:border-brand-200 transition-colors"
                title={`Aplicar ${key.replace('_', ' ')}`}
             >
                {key.replace('_', ' ').toUpperCase()}
             </button>
          ))}
        </div>
        <div className="flex items-center gap-2">
           <button onClick={handleSelectAll} className="flex items-center gap-1 text-[11px] text-slate-500 hover:text-slate-800 font-medium px-2">
             <CheckSquare size={13} /> Selecionar Tudo
           </button>
           <button onClick={handleClear} className="flex items-center gap-1 text-[11px] text-red-400 hover:text-red-600 font-medium px-2">
             <X size={13} /> Limpar
           </button>
        </div>
      </div>

      {/* Categories & Items */}
      <div className="space-y-4">
        {Object.entries(groupedItems).map(([category, items]) => (
          <div key={category} className="space-y-2">
            <h4 className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">{category}</h4>
            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-2">
              {items.map(item => {
                const isSelected = resolution.selectedItems.includes(item.id);
                const isAutoSelected = isSelected && resolution.selectionSource === 'model_auto';
                
                return (
                  <label 
                    key={item.id}
                    className={`flex items-start gap-3 p-3 rounded-lg border cursor-pointer transition-all ${
                      isSelected 
                        ? isAutoSelected ? 'bg-purple-50 border-purple-200 shadow-sm' : 'bg-brand-50 border-brand-200 shadow-sm'
                        : 'bg-white border-slate-100 hover:border-slate-300'
                    }`}
                  >
                    <input 
                      type="checkbox"
                      checked={isSelected}
                      onChange={() => toggleItem(item.id)}
                      className="mt-1 flex-shrink-0 text-brand-600 rounded focus:ring-brand-500"
                    />
                    <div>
                      <div className="flex items-center gap-1.5">
                        <span className={`text-sm font-semibold ${isSelected ? 'text-slate-800' : 'text-slate-600'}`}>
                          {item.label}
                        </span>
                        {isAutoSelected && (
                          <span className="text-[9px] bg-purple-100 text-purple-600 px-1.5 py-0.5 rounded-full font-bold">
                            AUTO
                          </span>
                        )}
                      </div>
                      <p className="text-xs text-slate-500 mt-1 leading-snug">
                        {item.description}
                      </p>
                    </div>
                  </label>
                )
              })}
            </div>
          </div>
        ))}
      </div>
      
    </div>
  );
}
