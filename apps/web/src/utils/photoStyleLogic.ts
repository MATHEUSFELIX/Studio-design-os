import configData from '../config/photoStyleSelector.json';
import { PhotoStyleMode, PhotoStyleOutput, PhotoStyleUIMode, PhotoStyleConfig } from '../types/photoStyle';

const rawConfig = (configData as any).photo_style_selector as PhotoStyleConfig;
export const modes: Record<string, PhotoStyleMode> = rawConfig.modes;

export const detectModeFromPrompt = (prompt: string): string => {
  if (!prompt || !prompt.trim()) return rawConfig.routing_logic.fallback.use_mode;
  
  const lowerPrompt = prompt.toLowerCase();
  
  // Checking rules
  for (const rule of rawConfig.routing_logic.rules) {
    if (rule.if_prompt_contains_any.some((keyword: string) => lowerPrompt.includes(keyword.toLowerCase()))) {
      return rule.use_mode;
    }
  }
  
  return rawConfig.routing_logic.fallback.use_mode;
}

export const autoSelectItems = (prompt: string, modeData: PhotoStyleMode): string[] => {
  const lowerPrompt = prompt.toLowerCase();
  let selectedIds: string[] = [];
  
  // Heuristics mapping
  const hasTech = lowerPrompt.match(/(técnica|tecnica|caimento|proporção|proporcao|costura|tecido|review técnico)/);
  const hasEditorial = lowerPrompt.match(/(editorial|campanha|fashion|branding|lookbook)/);
  const hasCatalog = lowerPrompt.match(/(catálogo|catalogo|e-commerce|pdp|vitrine)/);

  if (hasTech) {
    // Prioritize technical and detail
    selectedIds.push(...modeData.items.filter(i => i.category === 'technical' || i.category === 'detail').map(i => i.id));
  }
  
  if (hasEditorial) {
    selectedIds.push(...modeData.items.filter(i => ['editorial', 'styling', 'lifestyle', 'motion'].includes(i.category)).map(i => i.id));
  }
  
  if (hasCatalog && modeData.recommended_presets.catalog_review) {
    selectedIds.push(...modeData.recommended_presets.catalog_review);
  } else if (hasCatalog) {
    // some fallback catalog concepts
    selectedIds.push(...modeData.items.filter(i => ['technical', 'display'].includes(i.category)).map(i => i.id));
  }

  // Fallback if heuristics found nothing or prompt is small, provide a balanced basic technical set
  if (selectedIds.length === 0) {
    selectedIds = modeData.recommended_presets.technical_review || modeData.items.slice(0, 3).map(i => i.id);
  }

  // Deduplicate
  return Array.from(new Set(selectedIds));
}

const humanizeId = (id: string): string => {
  const customMap: Record<string, string> = {
    'front_full_body': 'full body front view',
    'detail_closeups': 'detail close-up',
    'detail_closeups_product': 'detail close-up',
    'fabric_texture_closeup': 'detail close-up on fabric texture',
    'clean_front': 'clean front shot on neutral background'
  };
  
  if (customMap[id]) return customMap[id];
  return id.replace(/_/g, ' ');
}

export const buildPromptAdditions = (items: string[]): string => {
  if (!items || items.length === 0) return '';
  return items.map(id => humanizeId(id)).join(', ');
}

export const resolveEffectiveSelection = (
  prompt: string, 
  userMode: PhotoStyleUIMode,
  userSelectedItems: string[]
): PhotoStyleOutput => {
  const detectedMode = detectModeFromPrompt(prompt);
  const effectiveMode = userMode === 'auto_detect' ? detectedMode : userMode;
  
  const modeData = modes[effectiveMode];
  
  const isAuto = userSelectedItems.length === 0;
  
  const selectedItems = isAuto ? autoSelectItems(prompt, modeData) : userSelectedItems;
  
  const suggestedPromptAdditions = buildPromptAdditions(selectedItems);
  const individualPrompts = selectedItems.map(id => humanizeId(id));
  
  let reasoningSummary = "";
  if (isAuto) {
     reasoningSummary = `Modelo inferiu modo '${effectiveMode}' e selecionou ${selectedItems.length} opções baseado no contexto.`;
  } else {
     reasoningSummary = `Usuário definiu manualmente modo '${effectiveMode}' e selecionou ${selectedItems.length} opções.`;
  }

  return {
    detectedMode,
    effectiveMode,
    selectedItems,
    selectionSource: isAuto ? "model_auto" : "user_manual",
    suggestedPromptAdditions,
    individualPrompts,
    reasoningSummary
  };
}
