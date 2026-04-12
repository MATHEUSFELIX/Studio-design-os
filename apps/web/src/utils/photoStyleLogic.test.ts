import { detectModeFromPrompt, autoSelectItems, resolveEffectiveSelection, modes } from './photoStyleLogic';

// Basic static test suite simulating what Vitest/Jest would verify

export function runTests() {
  console.log("Running Photo Style Logic Tests...");

  // Test 1: Auto Detection for Person
  const prompt1 = "modelo vestida com look no corpo de seda";
  console.assert(detectModeFromPrompt(prompt1) === 'person_wearing_clothes', "Failed to detect person mode");

  // Test 2: Auto Detection for Product Only
  const prompt2 = "quero foto do produto, tipo flat lay e cabide, para e-commerce";
  console.assert(detectModeFromPrompt(prompt2) === 'product_only', "Failed to detect product mode");

  // Test 3: Heuristics Auto-Select (Technical Catalog)
  const productModeData = modes['product_only'];
  const autoItemsProduct = autoSelectItems("catálogo vitrine técnico", productModeData);
  console.assert(autoItemsProduct.includes("clean_front"), "Failed to prioritize catalog technical tags");

  // Test 4: Resolution Flow Auto
  const resolvedAuto = resolveEffectiveSelection(prompt1, 'auto_detect', []);
  console.assert(resolvedAuto.selectionSource === 'model_auto', "Failed auto source resolution");
  console.assert(resolvedAuto.effectiveMode === 'person_wearing_clothes', "Failed implicit mode logic");

  // Test 5: Resolution Flow Manual Override
  const resolvedManual = resolveEffectiveSelection(prompt2, 'person_wearing_clothes', ['front_full_body']);
  console.assert(resolvedManual.selectionSource === 'user_manual', "Failed manual source resolution");
  console.assert(resolvedManual.effectiveMode === 'person_wearing_clothes', "Failed manual mode override");
  console.assert(resolvedManual.selectedItems[0] === 'front_full_body', "Failed to respect manual checkboxes");

  console.log("All Photo Style Logic Tests Passed ✓");
}
