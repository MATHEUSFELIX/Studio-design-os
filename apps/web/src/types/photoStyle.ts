export interface PhotoStyleItem {
  id: string;
  label: string;
  category: string;
  description: string;
}

export interface PhotoStyleMode {
  label: string;
  default_trigger_keywords: string[];
  items: PhotoStyleItem[];
  recommended_presets: Record<string, string[]>;
}

export interface RoutingLogicRule {
  if_prompt_contains_any: string[];
  use_mode: string;
}

export interface PhotoStyleConfig {
  version: string;
  default_behavior: Record<string, any>;
  modes: Record<string, PhotoStyleMode>;
  routing_logic: {
    default_mode: string;
    rules: RoutingLogicRule[];
    fallback: any;
  };
  ui_config: Record<string, any>;
}

export type PhotoStyleUIMode = 'auto_detect' | 'person_wearing_clothes' | 'product_only';

export interface PhotoStyleOutput {
  detectedMode: string;
  effectiveMode: string;
  selectedItems: string[];
  selectionSource: "model_auto" | "user_manual" | "preset";
  suggestedPromptAdditions: string;
  individualPrompts: string[];
  reasoningSummary: string;
}
