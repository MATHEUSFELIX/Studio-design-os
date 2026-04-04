# CREATIVE COMMERCE OS — MASTER SPECIFICATION

**Version:** 2.0 (BrainAgent-Integrated)  
**Date:** 2025-04-04  
**Status:** Ready for Development  
**Architecture:** BrainAgent (Executive Intelligence) + Fermat Parity + Decision/Optimization Layers  

---

## EXECUTIVE SUMMARY

**Creative Commerce OS** is a full-stack platform that combines:

1. **PARITY LAYER** (100% Fermat capabilities)
   - Sketch-to-render, variations, try-on, prints, custom styles, asset library
   - Visual credibility + design velocity

2. **INTELLIGENCE LAYER** (Our differentiator)
   - BrainAgent multi-agent system for decision-making
   - 5-dimensional concept scoring (creative, commercial, brand fit, risk, marketability)
   - Real-time recommendations (VOLUME, CÁPSULA, TEST, REJECT)
   - Explainability + rationale generation

3. **OPTIMIZATION LAYER** (Business value)
   - Collection simulation + assortment optimization
   - Pricing strategies + channel allocation
   - Markdown risk forecasting

4. **LEARNING LAYER** (Compounding moat)
   - Predicted-vs-actual tracking
   - Continuous model recalibration
   - Brand-specific + category-specific learning

---

## PART 1: BRAINAGENT ARCHITECTURE (The Intelligent Core)

### 1.1 BrainAgent Overview

BrainAgent is a **multi-agent reasoning system** that serves as the "executive brain" of Creative Commerce OS. It orchestrates specialized agents to make intelligent decisions about designs, collections, and business outcomes.

```
┌──────────────────────────────────────────────────────────┐
│ BRAINAGENT EXECUTIVE SYSTEM (Hierarchical Memory)        │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  OBJECTIVE LAYER                                        │
│  ├─ Brand profit maximization                          │
│  ├─ Hit rate ≥70% (sell-through target)               │
│  ├─ Margin ≥40% (average contribution)                │
│  └─ Markdown risk <15%                                │
│                                                          │
│  DECISION LAYER                                        │
│  ├─ Concept Scoring Agent                            │
│  ├─ Commercial Analysis Agent                        │
│  ├─ Brand Guardian Agent                             │
│  ├─ Assortment Strategist Agent                      │
│  └─ Risk Assessment Agent                            │
│                                                          │
│  MEMORY LAYER (Hierarchical)                          │
│  ├─ Episodic: "Last 10 designs reviewed"           │
│  ├─ Semantic: "A-line dresses have 65% hit rate"    │
│  ├─ Procedural: "Collection planning steps"         │
│  └─ Objective: "Profit = Margin × Hit Rate"         │
│                                                          │
│  LEARNING LOOP (Closed Feedback)                      │
│  ├─ Predict: "This design → 72% sell-through"       │
│  ├─ Launch: Design goes to production                │
│  ├─ Measure: Actual sell-through = 71%               │
│  └─ Update: Confidence + ±1% recalibration          │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

### 1.2 Multi-Agent Delegation

Each agent specializes in one dimension of decision-making:

```
AGENT 1: CONCEPT SCORING AGENT
├─ Input: Design asset + attributes
├─ Process:
│  ├─ Extract visual features (CLIP embeddings)
│  ├─ Compare against 5k+ historical designs (semantic search)
│  ├─ Calculate originality score (1 - avg_similarity)
│  ├─ Assess visual coherence (texture complexity)
│  └─ Compound into creative_score (0-100)
├─ Output: Creative score + breakdown
└─ Confidence: 75% (improves with brand learning)

AGENT 2: COMMERCIAL ANALYSIS AGENT
├─ Input: Design attributes (silhoueta, color, price point, occasion)
├─ Process:
│  ├─ Query historical_skus table for analogs
│  ├─ Extract features (category baseline, trend signal)
│  ├─ Run LightGBM model (trained on sell-through)
│  ├─ Apply seasonality multiplier (current month)
│  └─ Estimate demand curve + elasticity
├─ Output: Commercial score + predicted sell-through %
└─ Confidence: 65% (improves post-launch learning)

AGENT 3: BRAND GUARDIAN AGENT
├─ Input: Design asset + custom brand style embedding
├─ Process:
│  ├─ Measure cosine similarity vs brand DNA
│  ├─ Validate against brand guidelines (rules engine)
│  ├─ Check color palette alignment (allowed list)
│  ├─ Assess positioning fit (premium vs casual)
│  └─ Flag guideline violations (if override required)
├─ Output: Brand fit score + alignment rationale
└─ Confidence: 90% (brand rules are deterministic)

AGENT 4: ASSORTMENT STRATEGIST AGENT
├─ Input: Concept list + constraints (margin target, SKU count, novelty ratio)
├─ Process:
│  ├─ Enumerate all feasible combinations (combinatorial optimization)
│  ├─ Calculate objective function: revenue × margin × hit_rate
│  ├─ Apply constraint satisfaction (margins, SKU limits)
│  ├─ Identify trade-offs (e.g., +1 hero = -2 core)
│  └─ Rank top-5 scenarios
├─ Output: Recommended assortment + trade-off analysis
└─ Confidence: 70% (depends on input score accuracy)

AGENT 5: RISK ASSESSMENT AGENT
├─ Input: Design + collection context
├─ Process (Causal Inference):
│  ├─ DiD (Difference-in-Differences): return risk by material type
│  ├─ RDD (Regression Discontinuity): markdown risk if out-of-season
│  ├─ IPW (Inverse Probability Weighting): confounding adjustment
│  ├─ Cannibalization check: similarity to existing SKUs
│  └─ Production complexity risk (silhoueta + material + print)
├─ Output: Risk score (lower=better) + risk breakdown
└─ Confidence: 60% (causal inference has inherent limits)

AGENT 6: LEARNING AGENT (Post-Launch)
├─ Input: Actual performance data (units_sold, returns, markdowns)
├─ Process:
│  ├─ Compare predicted_score vs actual_sell_through
│  ├─ Calculate MAPE (Mean Absolute Percentage Error)
│  ├─ Segment errors by: designer, category, silhoueta, season
│  ├─ Update model confidence via Thompson sampling
│  └─ Trigger retraining if error > threshold
├─ Output: Recalibrated models + learning signals
└─ Confidence: Improves asymptotically (converges to 85%+)
```

### 1.3 Objective-Driven Decision Loop

BrainAgent has an explicit **objective function** tied to business metrics:

```
OBJECTIVE FUNCTION:
F = (Margin_actual) × (Hit_rate_actual) × (1 - Markdown_rate) × (Collection_diversity)
   × (ROI_historical)

WHERE:
- Margin_actual = (Revenue - COGS) / Revenue
- Hit_rate_actual = Units_sold / Units_produced
- Markdown_rate = Units_markdown / Units_produced
- Collection_diversity = 1 - Mean_similarity(designs in collection)
- ROI_historical = Cumulative_profit_from_historical_launches

CONSTRAINTS:
- Total_SKU_count ≤ constraint (e.g., 45 for summer)
- Avg_price ≥ min_price, ≤ max_price
- Novelty_ratio ≥ min_novelty (e.g., 20% new silhouetas)
- Margin_weighted_avg ≥ target_margin (e.g., 42%)
- Markdown_risk_average ≤ risk_tolerance (e.g., 18%)

OPTIMIZATION ALGORITHM:
1. Thompson sampling (multi-armed bandit) over design space
2. Linear programming (assortment level)
3. Gradient descent (pricing)
4. Reinforcement learning (seasonal adjustments)

DECISION OUTPUT:
- Recommended action: VOLUME (600-1000) | CÁPSULA (200-300) | TEST (50-100) | REJECT
- Expected margin: 42% ± 3%
- Expected hit rate: 72% ± 8%
- Confidence: 78% (subject to feedback loop)
```

### 1.4 Hierarchical Memory System

BrainAgent maintains **3-tier memory** for contextual decision-making:

```
TIER 1: EPISODIC MEMORY (Recent decisions)
├─ Last 100 designs reviewed (sketches + context)
├─ Last 10 collections planned
├─ Recent designer/buyer feedback
└─ TTL: 90 days (cleared quarterly)

TIER 2: SEMANTIC MEMORY (Structured knowledge)
├─ "A-line dresses hit rate: 68% (σ=12%)"
├─ "Red is 15% premium over blue"
├─ "Formal occasions → +0.18 commercial score"
├─ "Silk → +0.12 price point, +8% return risk"
├─ "Designer X has 72% accuracy, designer Y has 58%"
└─ Indexed in PostgreSQL + Qdrant (vector store)

TIER 3: PROCEDURAL MEMORY (Decision rules)
├─ "IF novelty_score > 0.75 AND risk_score < 0.20 → VOLUME"
├─ "IF commercial_score > 0.70 AND brand_fit < 0.75 → TEST"
├─ "IF cannibalization_risk > 0.5 → flag and suggest revision"
├─ "IF markdown_risk > 0.25 → recommend lower initial depth"
└─ Stored in decision engine rules

TIER 4: OBJECTIVE MEMORY (Meta-learning)
├─ "Our historical margin target: 42%"
├─ "Brand risk tolerance: 18% markdown"
├─ "Acceptable MAPE in scoring: 25%"
├─ "Seasonality window: ±45 days from target"
└─ Stored in brand metadata
```

---

## PART 2: CREATIVE PARITY (100% Fermat)

All capabilities from Fermat are included without modification:

### 2.1 Creative Studio Workflows

#### Sketch-to-Render
- Upload hand-drawn or digital sketch (JPG/PNG, <20MB)
- System converts to Canny edge map (layout guidance)
- Runs Stable Diffusion + ControlNet inference (25 steps)
- Output: 512×512 high-fidelity render (<30 seconds, p95)
- Fallback: Fermat API (if own model fails)

#### Garment Generation from Prompt
- User provides: "Elegant evening dress, slip silhouette, satin, jewel tone"
- System generates concept + render
- Outputs: Asset + metadata

#### Color & Material Swaps
- Input: Existing render + new color/material
- Output: New variation (<15 seconds per variation)
- Methods: Conditional diffusion, inpainting, texture mapping
- Cache: Redis (2h TTL)

#### Print Generation & Placement
- All-over prints (repeat patterns)
- Placement prints (chest, sleeve, back, hem)
- Custom print library (brand patterns)
- UV mapping + inpainting

#### Virtual Try-On
- 6+ diverse virtual models (XS-XL, multiple ethnicities)
- 3+ poses (front, back, side, walking)
- 3+ backgrounds (studio, lifestyle, contextual)
- Output: 2048×2048 high-res images
- Batch: All combinations (~18 images) in <5 min

#### Campaign & E-Commerce Asset Generation
- Product photography simulation
- Lifestyle context shots
- Multiple angle variations
- Color swatch + flat lay options

#### Asset Library & Versioning
- Full version history: sketch → renders → variations
- Full-text + semantic search (CLIP embeddings)
- Favorites, collections, export (ZIP)
- Retention: 24-month configurable policy

#### Custom Styles (LoRA Fine-Tuning)
- Upload ≥20 moodboard/reference images
- Auto-train LoRA model (<2 hours)
- Deploy to all future generations
- Exclusive visual style per brand

#### No-Code Tool Builder
- Create custom workflows without code
- Drag-drop interface + pre-built blocks
- Share with team
- Batch processing capability

---

## PART 3: INTELLIGENCE LAYER (Our Differentiator)

### 3.1 Concept as Structured Business Object

Every design is **not just an image**; it becomes a strategic business object:

```
CONCEPT ENTITY:
{
  id: UUID,
  brand_id: UUID,
  collection_id: UUID,
  
  // CREATIVE ASSETS
  render_url: "s3://renders/...",
  variations: [{color, material, print_placement, ...}],
  flat_drawing_url: "s3://flats/...",
  
  // STRUCTURED METADATA
  category: "dresses",
  silhoueta: "A-line",
  comprimento: "midi",
  cor_familia: "red",
  tecido: "silk",
  ocasiao: ["formal", "evening"],
  faixa_preco: {min: 250, max: 450, currency: "EUR"},
  sazonalidade: "spring/summer",
  
  // VISUAL INTELLIGENCE
  embedding_visual: <512-dim CLIP vector>,
  embedding_conceitual: <768-dim custom vector>,
  
  // SCORES (BrainAgent Decision Layer)
  scores: {
    creative_score: 68,           // Originality + coherence
    commercial_score: 72,          // Demand estimation
    brand_fit_score: 85,           // Brand DNA match
    risk_score: 15,                // Lower = better
    marketability_score: 71,       // Storytelling potential
    composite_score: 74            // Weighted average
  },
  
  // EXPLAINABILITY
  score_breakdown: {
    creative: {originality: 0.68, coherence: 0.75, complexity: 0.55},
    commercial: {trend: 0.70, seasonality: 0.85, analog_sell_through: 0.62},
    risk: {return_risk: 0.25, markdown_risk: 0.18, cannibalization: 0.12}
  },
  
  // RECOMMENDATION (Agent Output)
  recommendation: {
    type: "CÁPSULA",              // VOLUME | CÁPSULA | TEST | REJECT
    depth: 250,                    // Units
    confidence: 0.78,              // 0-1
    rationale: "Interesting design with moderate risk. Recommend testing in limited depth before committing to volume.",
    strengths: ["Original visual", "Strong brand fit", "Good occasion coverage"],
    alerts: ["Moderate return risk due to delicate material", "New silhoueta for brand"],
    next_action: "Test in cápsula (250 units). Monitor returns closely."
  },
  
  // LINEAGE & VERSIONING
  parent_asset_id: UUID | null,
  lineage: [UUID, UUID, ...],     // Full creation history
  version: 3,
  
  // POST-LAUNCH LEARNING
  sku_id: UUID | null,            // Maps to actual production SKU
  predicted_sell_through: 0.72,
  actual_sell_through: 0.71,
  error: 0.01,
  
  // AUDIT
  created_by: UUID,
  created_at: timestamp,
  updated_at: timestamp,
  status: "candidate" | "approved" | "in_production" | "launched" | "archived"
}
```

### 3.2 Five-Dimensional Scoring System

#### Creative Score (0-100)
**Measures:** Originality + Visual coherence + Complexity  
**Agents:** Concept Scoring Agent  
**Formula:**
```
originality = 1 - mean(cosine_similarity(design_embedding, historical_embeddings))
coherence = texture_variance / max_texture_variance
complexity = color_entropy / max_entropy

creative_score = (0.50 * originality + 0.35 * coherence + 0.15 * complexity) * 100
```

**Interpretation:**
- 80-100: Very original, visually striking
- 60-80: Original, well-designed
- 40-60: Moderately original
- 20-40: Safe/conventional
- 0-20: Derivative/weak

#### Commercial Score (0-100)
**Measures:** Estimated demand + Market fit + Trend alignment  
**Agents:** Commercial Analysis Agent  
**Model:** LightGBM (trained on historical sell-through)  
**Features:**
- Trend signal (WGSN/Pinterest): +20 if trending
- Seasonality fit: ±15 based on month
- Color preference: +10 if popular color family
- Silhoueta demand: ±15 based on historical baseline
- Price positioning: ±10 for price elasticity
- Category baseline: ±5 baseline per category

**Interpretation:**
- 75-100: Strong demand signal, high confidence
- 60-75: Moderate demand, good market fit
- 40-60: Niche appeal or experimental
- 20-40: Weak demand signal
- 0-20: Poor commercial fit

#### Brand Fit Score (0-100)
**Measures:** Adherence to brand DNA + Guideline compliance  
**Agents:** Brand Guardian Agent  
**Components:**
- Custom style similarity: 40% (cosine vs. brand embedding)
- Color palette compliance: 30% (allowed colors check)
- Positioning alignment: 20% (premium/casual/trend)
- Silhoueta guidelines: 10% (allowed silhouetas)

**Interpretation:**
- 85-100: Perfect brand extension
- 70-85: Strong alignment, minor notes
- 50-70: Acceptable with caveats
- 30-50: Off-brand, requires director approval
- 0-30: Violates core brand principles

#### Risk Score (0-100, Lower = Better)
**Measures:** Return risk + Markdown risk + Cannibalization + Production complexity  
**Agents:** Risk Assessment Agent  
**Causal Inference Methods:**
- **DiD** (Difference-in-Differences): Effect of material type on returns
- **RDD** (Regression Discontinuity): Effect of seasonality on markdown
- **IPW** (Inverse Probability Weighting): Confounder adjustment

**Formula:**
```
return_risk = causal_effect(material, occasion) * category_baseline
markdown_risk = causal_effect(seasonality_fit, saturation)
cannibalization_risk = mean(similarity_to_other_designs) * (1 - diversification_bonus)
complexity_risk = estimate_production_difficulty(silhoueta, print, material)

risk_score = (0.40 * return_risk + 0.35 * markdown_risk + 0.15 * cannibalization + 0.10 * complexity) * 100
```

**Interpretation:**
- 0-20: Very safe, low risk
- 20-40: Safe design
- 40-60: Moderate risk
- 60-80: High risk, test first
- 80-100: Very high risk, reject or major revision

#### Marketability Score (0-100)
**Measures:** Storytelling potential + UGC appeal + Campaign readiness  
**Agents:** Concept Scoring Agent (LLM-powered)  
**Evaluation:**
- Visual distinctiveness (high contrast, unique silhoueta)
- Trend alignment (Instagram, TikTok, Pinterest)
- Influencer appeal (fits fashion narrative)
- Seasonal window opportunity
- Price point sustainability

**Interpretation:**
- 80-100: Social media gold, high campaign potential
- 60-80: Strong storytelling angle
- 40-60: Marketable but not viral
- 20-40: Niche appeal
- 0-20: Difficult to position

#### Composite Score (0-100)
**Weighted Average:** 20% creative + 20% commercial + 20% brand fit + 20% (100 - risk) + 20% marketability  
**Interpretation:** Overall strategic value of design

---

## PART 4: OPTIMIZATION LAYER

### 4.1 Collection Simulator

Users input constraints:

```json
{
  "constraints": {
    "total_skus": 45,
    "target_margin_pct": 42,
    "target_hit_rate_pct": 70,
    "novelty_ratio_min": 0.20,
    "markdown_tolerance": 0.15,
    "channel_allocation": {
      "ecommerce": 0.60,
      "retail": 0.25,
      "outlet": 0.15
    }
  },
  "scenarios": ["conservative", "base", "aggressive"]
}
```

System runs **linear programming** optimizer:

```
OBJECTIVE: Maximize(Margin × Hit_rate × (1 - Markdown_rate) × Diversity)

SUBJECT TO:
- Sum(selected_concepts) ≤ total_skus_constraint
- Weighted_avg_margin ≥ target_margin
- Novelty_count / total_count ≥ novelty_ratio_min
- Avg_price ∈ [min_price, max_price]
- Cannibalization_risk ≤ risk_tolerance
- Channel_allocation ≈ target_allocation

OUTPUT (3 scenarios):
├─ Conservative: 35 SKUs, 44% margin, 68% hit rate, 8% markdown risk
├─ Base: 45 SKUs, 42% margin, 70% hit rate, 15% markdown risk
└─ Aggressive: 55 SKUs, 39% margin, 72% hit rate, 22% markdown risk
```

### 4.2 Assortment Strategy Agent

Outputs recommended collection with:
- Hero (high volume, proven)
- Core (steady sellers, profitable)
- Test (new concepts, limited depth)
- Editorial (brand building, showcase)
- Kill (drop/revise underperformers)

---

## PART 5: LEARNING LAYER

### 5.1 Predicted-vs-Actual Tracking

```
LEARNING FLOW:

1. PREDICT (before launch):
   ├─ Design scores calculated
   ├─ Predicted sell_through = f(composite_score, category, season, ...)
   ├─ Predicted margin = brand_margin_baseline ± adjustments
   └─ Stored in database

2. LAUNCH:
   └─ Design goes to production, inventory assigned, launch date recorded

3. MEASURE (30-90 days post-launch):
   ├─ Actual sales: units_sold, units_returned, units_marked_down
   ├─ Actual margin = (revenue - COGS) / revenue
   ├─ Actual sell_through = units_sold / units_produced
   └─ Actual ROI = profit / marketing_spend

4. COMPARE:
   ├─ MAPE (Mean Absolute Percentage Error) on sell_through
   ├─ Error segmentation:
   │  ├─ By designer (who is most accurate?)
   │  ├─ By category (where do we systematically over/underestimate?)
   │  ├─ By silhoueta (which shapes are riskier?)
   │  ├─ By season (seasonal patterns?)
   │  └─ By price point (price sensitivity?)
   └─ Root cause analysis (e.g., "Designer X over-optimistic by 15%")

5. LEARN:
   ├─ Update model confidence (Thompson sampling)
   ├─ Trigger retraining if MAPE > 30%
   ├─ Adjust category priors
   ├─ Segment-specific recalibration
   └─ Store learning_log for audit trail
```

### 5.2 Continuous Improvement Loop

```
CYCLE: Every quarter (or after 50+ launches)

1. Extract learning_log records
2. Aggregate by segment (category, designer, season, silhoueta)
3. Run hypothesis tests:
   - "Did our commercial scores improve after Q2 recalibration?"
   - "Is risk_score more accurate for dresses than tops?"
   - "Did seasonal adjustments help?"
4. Update model weights
5. Retrain scoring models
6. Deploy new model version
7. A/B test: New model vs. old model on holdout set
8. If better: Roll out; else: Debug
```

---

## PART 6: DATA MODEL (Complete)

### 6.1 Core Tables (PostgreSQL)

```sql
-- Foundational
brands, users

-- Design Creation
designs, design_attributes, design_variations

-- Scoring & Decisions (BrainAgent outputs)
design_scores, design_recommendations, design_similarities

-- Custom Styles
brand_custom_styles

-- Collections & Assortment
collections, collection_designs, collection_simulations

-- Learning Loop
learning_log, model_accuracy_log

-- Audit & Compliance
audit_log
```

### 6.2 Historical & Analytical Tables (Databricks Delta Lake)

```sql
-- Historical data (for model training)
historical_skus, sku_performance_analytics

-- Learning loop outcomes
learning_log, model_accuracy_log

-- Materialized views for dashboards
v_design_quality_snapshot, v_category_performance_analytics, v_collection_performance
```

### 6.3 Vector Store (Qdrant)

```
Collection: design_embeddings
├─ Vector: 512-dim CLIP embedding
├─ Payload: design_id, brand_id, category, status, composite_score
└─ Distance metric: Cosine
```

---

## PART 7: FEATURE MATRIX: FERMAT vs. CREATIVE COMMERCE OS

| Feature | Fermat | Creative Commerce OS | Delta |
|---------|--------|----------------------|-------|
| **Creative** | | | |
| Sketch-to-render | ✅ | ✅ | Parity |
| Variations (color, material) | ✅ | ✅ | Parity |
| Try-on virtual models | ✅ | ✅ | Parity |
| Print generation | ✅ | ✅ | Parity |
| Campaign asset gen | ✅ | ✅ | Parity |
| Asset library + versioning | ✅ | ✅ | Parity |
| Custom styles (LoRA) | ✅ | ✅ | Parity |
| No-code tool builder | ✅ | ✅ | Parity |
| **Intelligence** | | | |
| Concept scoring (5D) | ❌ | ✅ | **NEW** |
| Role recommendations | ❌ | ✅ | **NEW** |
| Score explainability | ❌ | ✅ | **NEW** |
| Cannibalization detection | ❌ | ✅ | **NEW** |
| Causal inference (risk) | ❌ | ✅ | **NEW** |
| **Optimization** | | | |
| Collection simulator | ❌ | ✅ | **NEW** |
| Assortment optimizer | ❌ | ✅ | **NEW** |
| Pricing recommendations | ❌ | ✅ | **NEW** |
| Scenario analysis | ❌ | ✅ | **NEW** |
| **Learning** | | | |
| Pred-vs-actual tracking | ❌ | ✅ | **NEW** |
| Model recalibration | ❌ | ✅ | **NEW** |
| Segment-specific learning | ❌ | ✅ | **NEW** |
| **Enterprise** | | | |
| RBAC + SSO | ✅ | ✅ | Parity |
| Audit logging | ✅ | ✅ | Parity |
| API access | ✅ | ✅ | Parity |
| White-label | ✅ | ✅ | Parity |
| Admin console | ✅ | ✅ | Parity |

---

## PART 8: TECHNICAL ARCHITECTURE

### 8.1 System Diagram

```
┌────────────────────────────────────────────────────────┐
│ FRONTEND (React + TypeScript)                         │
│ ├─ Studio (sketch editor, render, variations)        │
│ ├─ Design Detail (scores, recommendation, lineage)   │
│ ├─ Collection Board (grid, filters, assortment)      │
│ ├─ Scenario Simulator (constraints, optimization)    │
│ └─ Admin Console (users, models, settings)           │
└────────────────────────────────────────────────────────┘
                      ↓ API (REST)
┌────────────────────────────────────────────────────────┐
│ BRAINAGENT ORCHESTRATION LAYER (FastAPI)             │
│ ├─ Agent Dispatcher (routes to specialized agents)   │
│ ├─ Decision Engine (applies business rules)          │
│ ├─ Memory Manager (episodic + semantic + procedural) │
│ ├─ Learning Loop (predicted-vs-actual)               │
│ └─ API Gateway (auth, rate limiting, logging)        │
└────────────────────────────────────────────────────────┘
          ↓              ↓              ↓
     ┌─────────┐   ┌──────────┐   ┌──────────┐
     │ CONCEPT │   │COMMERCIAL│   │  BRAND   │
     │SCORING  │   │ ANALYSIS │   │ GUARDIAN │
     │ AGENT   │   │  AGENT   │   │ AGENT    │
     │         │   │          │   │          │
     │ CLIP    │   │ LightGBM │   │ Rules +  │
     │ + Cache │   │ + Trends │   │ Embeddin │
     └─────────┘   └──────────┘   └──────────┘
          ↓              ↓              ↓
     ┌──────────────────────────────────────┐
     │   DATA LAYER                         │
     ├─ PostgreSQL (metadata, scores)       │
     ├─ S3 (images: sketches, renders)     │
     ├─ Qdrant (vector search, embeddings) │
     ├─ Redis (cache: renders, scores)     │
     ├─ RabbitMQ (async job queue)         │
     └─ Databricks Delta Lake (analytics)   │
     └──────────────────────────────────────┘
          ↓              ↓              ↓
     ┌─────────┐   ┌──────────┐   ┌──────────┐
     │  RENDER │   │ASSORTMENT│   │ LEARNING │
     │ WORKER  │   │STRATEGIST│   │ PIPELINE │
     │         │   │  AGENT   │   │          │
     │ GPU:    │   │ Optimize │   │ Compare  │
     │ Diffusn │   │ + Rank   │   │ Predict  │
     └─────────┘   └──────────┘   └──────────┘
```

### 8.2 Technology Stack

| Component | Technology | Rationale |
|-----------|-----------|-----------|
| Frontend | React 18 + TypeScript | Modern, type-safe |
| Styling | TailwindCSS + shadcn/ui | Fast, polished |
| Canvas | Konva.js | Sketch editor |
| 3D | Three.js | Try-on viewer |
| Backend | FastAPI | Async, modern Python |
| Database | PostgreSQL 15 | ACID, JSON, extensions |
| Cache | Redis 7.0 | Fast hot cache |
| Object Storage | S3 | Scalable, cheap |
| Vector Search | Qdrant | Fast semantic search |
| Async Jobs | Celery + RabbitMQ | Distributed tasks |
| GPU Inference | Diffusers (PyTorch) | Stable Diffusion |
| ML Models | LightGBM, scikit-learn | Fast, interpretable |
| ML Ops | MLflow + Databricks | Experiment tracking |
| Monitoring | DataDog / Prometheus | Observability |
| Containers | Docker + Kubernetes | Scalable |
| IaC | Terraform | Infrastructure as code |
| CI/CD | GitHub Actions | Automated testing |

---

## PART 9: RELEASE PLAN (4 Releases)

### Release 1 — Parity (Week 0-4, Jan-Feb 2025)
**Goal:** Match Fermat visually and operationally

**Includes:**
- Sketch upload + processing
- Render generation (Stable Diffusion)
- Color/material/print variations
- Virtual try-on (6+ models)
- Flat drawing generation
- Custom styles (LoRA training)
- Asset library + versioning

**Exit Criteria:**
- Render quality ≥90% parity with Fermat
- Render speed ≤30s (p95)
- 5+ pilot brands onboarded successfully
- NPS ≥35

---

### Release 2 — Decision Layer (Week 5-10, Feb-Mar 2025)
**Goal:** Add scoring + recommendations + explainability

**Includes:**
- 5-dimensional scoring (all agents active)
- BrainAgent decision engine
- Role recommendations (VOLUME/CÁPSULA/TEST/REJECT)
- Score explainability + rationale (LLM-generated)
- Collection Board (design grid + filters)
- Concept detail page (full breakdown)
- Duplicate/cannibalization detection

**Exit Criteria:**
- Scores calculated in <5 seconds
- Recommendations match user expectations 70%+ of the time
- Explainability narratives are useful
- Product differentiation vs. Fermat clear

---

### Release 3 — Optimization (Week 11-15, Mar-Apr 2025)
**Goal:** Attach creative decisions to business outcomes

**Includes:**
- Collection simulator (constraint input)
- Assortment optimizer (linear programming)
- Scenario analysis (best/base/worst)
- Pricing recommendations (elasticity modeling)
- Channel allocation strategy
- Markdown risk forecasting

**Exit Criteria:**
- Optimizer produces feasible solutions 100% of the time
- Scenarios are realistic and actionable
- Finance team can use for budgeting

---

### Release 4 — Learning Moat (Week 16-22, May-Jun 2025)
**Goal:** Create compounding advantage through learning loop

**Includes:**
- Actual performance data ingestion
- Predicted-vs-actual tracking
- Model recalibration (Thompson sampling)
- Segment-specific learning (designer, category, season)
- Learning dashboard (accuracy over time)
- Automated retraining pipeline

**Exit Criteria:**
- MAPE (scoring accuracy) ≤30% after 2 seasons
- Model confidence improves month-over-month
- Brand-specific models outperform generic by 10%+

---

## PART 10: SUCCESS CRITERIA (GO/NO-GO)

### Release 1 Criteria
- ✅ Render quality blind A/B test: ≥90% users prefer parity
- ✅ Render speed p95: ≤35 seconds
- ✅ System uptime: ≥99.5% (over 7-day production test)
- ✅ 5+ brands in production, 0 critical bugs
- ✅ NPS ≥35

### Release 2 Criteria
- ✅ Scores correlate with historical outcomes (R² ≥0.55)
- ✅ Recommendations match user intuition 70%+ of the time
- ✅ Explainability narratives rated ≥4/5 by users
- ✅ Differentiation vs. Fermat clear in demos

### Release 3 Criteria
- ✅ Simulations are financially accurate (MAPE ≤15% vs budget reality)
- ✅ Optimizer runs in <30 seconds for 100-design collections
- ✅ Scenarios are actionable (used in actual planning)

### Release 4 Criteria
- ✅ MAPE ≤30% after 2 seasons of learning
- ✅ Confidence improves ≥10% per season
- ✅ Brand-specific models outperform generic by ≥10%
- ✅ Learning insights are used in strategy (interviews with customers)

---

## PART 11: DEVELOPMENT ROADMAP

```
WEEK 1-2: Infrastructure
├─ AWS setup (VPC, RDS, S3, ElastiCache, EKS)
├─ PostgreSQL + migrations
├─ Qdrant vector DB
└─ CI/CD pipeline (GitHub Actions)

WEEK 3-4: Backend Foundation
├─ FastAPI scaffold
├─ Database models (SQLAlchemy)
├─ JWT auth + RBAC
├─ Error handling + logging
└─ Health checks + monitoring

WEEK 5-10: Parity Features (Fermat)
├─ Sketch upload
├─ Render generation (GPU workers)
├─ Variations (color, material, print)
├─ Try-on virtual
├─ Flat drawing
├─ Custom styles (LoRA training)
└─ Asset library + search

WEEK 6-16: Frontend Development (Parallel)
├─ Studio (sketch editor + canvas)
├─ Design detail page
├─ Collection board
├─ Asset library + gallery
└─ Admin console

WEEK 11-13: Intelligence Layer
├─ BrainAgent system (multi-agent framework)
├─ 5 scoring agents (with models)
├─ Concept scoring pipeline
├─ Design recommendations engine
├─ Explainability (LLM narratives)
└─ Score caching + inference optimization

WEEK 14-16: Optimization Layer
├─ Assortment optimizer (linear programming)
├─ Scenario simulator
├─ Collection constraints
├─ Pricing strategies
└─ Trade-off analysis

WEEK 17-18: Testing & QA
├─ Unit + integration tests
├─ Performance + load testing
├─ Security audit
├─ User acceptance testing

WEEK 19: Deployment & Launch
├─ Production deployment (Kubernetes)
├─ Monitoring setup
├─ Customer training
├─ Go-live with 5 pilots
```

---

## PART 12: PROMPT FOR CODE AGENTS

When deploying with Claude Code / Kiro / Antygravity, use this master prompt:

```
# CREATIVE COMMERCE OS — BUILD PROMPT

You are building Creative Commerce OS, a full-stack platform that:
1. Matches 100% of Fermat's creative capabilities (sketch-to-render, variations, try-on, etc)
2. Adds an intelligence layer powered by BrainAgent (multi-agent decision system)
3. Optimizes collections using linear programming
4. Learns and improves from actual outcomes

## Source of Truth
Read these files in order:
1. This MASTER_SPEC (full context)
2. 01_requirements.md (functional specs)
3. 02_design.md (UX + architecture)
4. 03_data.md (database + ETL)
5. 04_tasks.md (granular build plan)

## Stack
- Frontend: React 18 + TypeScript + Tailwind + shadcn/ui
- Backend: FastAPI (Python 3.11)
- Database: PostgreSQL 15 + Qdrant + Redis
- Storage: S3
- Async: Celery + RabbitMQ
- Compute: GPU (A100/V100) for Stable Diffusion
- ML: LightGBM, CLIP, Diffusers
- Monitoring: DataDog
- IaC: Terraform + Docker + Kubernetes

## Core Agents (BrainAgent)
1. Concept Scoring Agent (CLIP similarity + texture analysis)
2. Commercial Analysis Agent (LightGBM model on sell-through)
3. Brand Guardian Agent (rule engine + embedding similarity)
4. Assortment Strategist Agent (optimizer + ranking)
5. Risk Assessment Agent (causal inference: DiD, RDD, IPW)
6. Learning Agent (predicted-vs-actual + model recalibration)

## Key Behaviors
- Every design becomes a "Concept" object with scores + metadata
- BrainAgent generates recommendations (VOLUME/CÁPSULA/TEST/REJECT) with rationale
- Collection simulator lets users optimize mix under constraints
- Learning loop tracks outcomes and recalibrates models
- All decisions are explainable and auditable

## Build Sequence
Follow tasks.md milestone by milestone. Current focus: [INSERT MILESTONE]

## Expected Output
- Working MVP with all R1 features
- Database migrations + seed data
- API fully documented (OpenAPI)
- Frontend fully functional
- Demo data + test scenarios

## Quality Standards
- Code: TypeScript-strict, 80%+ test coverage
- UX: Premium, minimal clutter, fast interactions
- Data: Structured entities, proper relationships, indexed
- Performance: Render <30s, scores <5s, searches <1s
```

---

## APPENDIX: GLOSSARY

| Term | Definition |
|------|-----------|
| **BrainAgent** | Multi-agent reasoning system that orchestrates decision-making |
| **Concept** | Structured business object representing a design + scores + metadata |
| **Parity Layer** | Features that match Fermat's creative capabilities |
| **Intelligence Layer** | BrainAgent + scoring + recommendations (our differentiation) |
| **CLIP** | Vision-language model for generating image embeddings |
| **Diffusion Model** | Stable Diffusion for rendering designs |
| **LoRA** | Low-Rank Adaptation for fast fine-tuning of custom styles |
| **DiD** | Difference-in-Differences causal inference estimator |
| **RDD** | Regression Discontinuity Design causal estimator |
| **IPW** | Inverse Probability Weighting for confounding adjustment |
| **SKU** | Stock Keeping Unit; individual product variant |
| **Hit Rate** | Percentage of designs that sell well (≥70% sell-through) |
| **Sell-through** | (Units sold / Units produced) percentage |
| **MAPE** | Mean Absolute Percentage Error (forecast accuracy metric) |
| **Thompson Sampling** | Multi-armed bandit algorithm for model confidence |
| **Collection** | Set of designs grouped for launch (seasonal or thematic) |
| **Assortment** | Final mix of SKUs approved for production |

---

**Status:** Ready for Development  
**Next Step:** Provide to code agents with tasks.md as build sequence  
**Questions:** Refer back to appropriate section (Requirements, Design, Data, or Tasks)

---

**END OF MASTER SPECIFICATION**
