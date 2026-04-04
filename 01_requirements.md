# Creative Commerce OS — Requirements.md

**Version:** 1.0  
**Last Updated:** 2025-04-03  
**For:** Claude Code / Kiro / Antygravity Code Agents

---

## 1. PROJECT OVERVIEW

### Vision
**Creative Commerce OS:** Platform combining sketch-to-render (visual creativity) with commercial intelligence (smart decision-making) to increase fashion collection hit rates.

### Success Metrics (Release 1)
- Render quality: 90%+ parity with Fermat
- Render speed: ≤30 seconds (p95)
- Design time savings: ≥40% (measured)
- System uptime: ≥99.5%
- User NPS: ≥40
- 5+ brands in production within 3 months

---

## 2. FUNCTIONAL REQUIREMENTS (Release 1)

### 2.1 DESIGN CREATION WORKFLOWS

#### REQ-F-1.1: Sketch Upload & Processing
**Priority:** P0 (Critical)  
**Estimation:** 16 hours  

```
REQUIREMENT:
Users must upload hand-drawn or digital sketches (JPG, PNG, max 20MB).
System automatically processes, normalizes to 512x512, stores in S3.

ACCEPTANCE CRITERIA:
✓ Accept JPG, PNG formats
✓ Validate min resolution (≥256x256)
✓ Resize to 512x512 (preserve aspect ratio)
✓ Store in S3 with path: s3://sketches/{brand_id}/{design_id}/{timestamp}.png
✓ Metadata stored in PostgreSQL (size, duration, format, upload_timestamp)
✓ Return design_id immediately (async processing)
✓ Error handling: File too large, unsupported format, upload timeout

TECHNICAL DETAILS:
- Backend: POST /api/v1/designs/upload (multipart/form-data)
- Libraries: Pillow (image processing)
- Storage: AWS S3
- Database: designs table (sketch_url, created_at)
- Async: Celery task for validation logging
```

#### REQ-F-1.2: Render Generation (Sketch → High-Fidelity Image)
**Priority:** P0  
**Estimation:** 48 hours  

```
REQUIREMENT:
Convert sketch to high-fidelity render in ≤30 seconds using diffusion model.
User provides optional custom prompt; system fills defaults intelligently.

ACCEPTANCE CRITERIA:
✓ Generate Canny edge map from sketch
✓ Use ControlNet for layout guidance
✓ Run Stable Diffusion inference (25 steps minimum)
✓ Output: 512x512 high-quality PNG
✓ Speed: p95 ≤30 seconds (including GPU overhead)
✓ Cache renders in S3 + Redis (1h TTL)
✓ Support custom prompts (50-500 chars)
✓ Fallback to Fermat API if own model fails
✓ Log generation metadata (time, model_version, seed)

TECHNICAL DETAILS:
- Model: Stable Diffusion v1.5 (or newer fine-tuned variant)
- Infrastructure: GPU (A100 or V100, 1-2 instances minimum)
- Pipeline: ControlNet + diffusers library
- Backend endpoint: POST /api/v1/designs/{design_id}/render
- Async: Celery with priority queue (high-priority renders jump queue)
- Caching: Redis + S3 with deduplication (same sketch = same render)
- Output: design.render_url = S3 path
- Error handling: GPU OOM, timeout (>120s), invalid control image
```

#### REQ-F-1.3: Variations (Color, Material, Print Swaps)
**Priority:** P0  
**Estimation:** 40 hours  

```
REQUIREMENT:
Generate design variations (color swaps, material changes, print placements)
in 10-15 seconds each, without full re-render time.

VARIATIONS SUB-FEATURES:

A) COLOR SWAP
  Input: Design + new color (hex or palette selection)
  Output: Re-rendered design in new color
  Speed: <15s
  Method: Color-conditioned diffusion or inpainting
  
B) MATERIAL SWAP
  Input: Design + material from library (silk, wool, denim, etc)
  Output: Render with new material texture
  Speed: <15s
  Method: Texture library + semantic segmentation + overlay
  
C) PRINT PLACEMENT
  Input: Design + print image + placement area (chest, sleeve, back)
  Output: Render with print applied to garment
  Speed: <20s
  Method: UV mapping + inpainting at placement location
  
D) BATCH VARIATIONS
  Input: Design + [5 colors, 3 materials, 2 prints]
  Output: Grid of all combinations (30 variations)
  Speed: <60s (parallel processing)
  Method: Queue all as Celery batch task

ACCEPTANCE CRITERIA:
✓ Color swaps: 8+ colors in palette, custom hex support
✓ Material swaps: ≥10 materials available
✓ Print placements: ≥5 placement zones per garment
✓ Each variation: <20s generation time
✓ Batch export: ZIP download with all variations
✓ Variation history: Track all variants in asset library
✓ Undo/redo: Last 10 generations stored

TECHNICAL DETAILS:
- Backend endpoints:
  POST /api/v1/designs/{design_id}/variations/color_swap
  POST /api/v1/designs/{design_id}/variations/material_swap
  POST /api/v1/designs/{design_id}/variations/apply_print
  POST /api/v1/designs/{design_id}/variations/batch
- Storage: design_variations table (one row per variation)
- Caching: Redis (2h TTL for batch results)
- UI: Gallery grid view (swipeable on mobile)
```

#### REQ-F-1.4: Virtual Try-On (Multiple Models + Poses + Backgrounds)
**Priority:** P1 (Important)  
**Estimation:** 32 hours  

```
REQUIREMENT:
Display design on virtual models in different poses and backgrounds.
Support ≥6 body types, ≥3 poses, ≥3 backgrounds per combination.

ACCEPTANCE CRITERIA:
✓ Pre-loaded models: 6-10 diverse body types (XS-XL, multiple ethnicities)
✓ Poses: Front, back, side, walking, sitting
✓ Backgrounds: White (studio), gray (neutral), contextual (city/nature)
✓ Output: 2048x2048 PNG (high-res)
✓ Speed: Each combination 30-45s
✓ Batch: Generate all combinations (18 images) in <5min
✓ Export: ZIP or carousel viewer
✓ Metadata: Log which model/pose/bg was used for each render

TECHNICAL DETAILS:
- Pipeline: Pose estimation (OpenPose) → design extraction → inpainting on model
- Models: Pre-trained models (Clara, body models from open datasets)
- Backend endpoint: POST /api/v1/designs/{design_id}/tryons
- Parameters: model_ids[], poses[], background_ids[]
- Output: design_tryons table (one row per combination)
- Async: Celery with GPU queue (high-priority)
- Caching: S3 + Redis
- UI: Swipeable gallery or grid layout
```

#### REQ-F-1.5: Technical Flat Drawing Generation
**Priority:** P1  
**Estimation:** 24 hours  

```
REQUIREMENT:
Automatically generate technical flat drawing (overhead 2D view) from render.
Must be production-ready with measurement template.

ACCEPTANCE CRITERIA:
✓ Convert 3D render → 2D flat (overhead view)
✓ Auto-detect garment type (dress, top, bottom, coat, etc)
✓ Generate measurement template (pre-marked measurement points)
✓ Include: Grain line, seam lines, notches, buttons
✓ Export: SVG (vector, editable) + PDF (print-ready) + PNG (preview)
✓ Dimensions: Editable measurement values
✓ Quality: Production-ready (no manual cleanup)

TECHNICAL DETAILS:
- Method: Image segmentation (U-Net) → 3D pose estimation → orthographic projection
- Backend endpoint: POST /api/v1/designs/{design_id}/generate_flat
- Output: S3 paths for SVG/PDF/PNG
- Template: Predefined measurement points per garment type
- Fallback: If auto-generation fails, show manual template form
- Storage: design table (flat_drawing_url)
```

### 2.2 ASSET MANAGEMENT

#### REQ-F-2.1: Asset Library with Versioning
**Priority:** P1  
**Estimation:** 20 hours  

```
REQUIREMENT:
Centralized library to organize, version, and search all designs and generations.

FEATURES:
✓ Create projects/collections for grouping designs
✓ Full version history: sketch → render → variations → approvals
✓ Full-text + semantic search (tags, descriptions, visual similarity)
✓ Favorites + collections (user-created groups)
✓ Side-by-side version comparison (visual diff)
✓ Filter by: Status, category, designer, date, collection
✓ Status tracking: concept → scored → approved → in_production → launched

ACCEPTANCE CRITERIA:
✓ Search: Hybrid (keyword + CLIP embeddings via Qdrant)
✓ Speed: <1s search across 10k designs
✓ Sort: By date, relevance, popularity
✓ Metadata: Full design attributes, scores, recommendations visible
✓ Export: Individual design or collection as ZIP
✓ Retention: 24-month policy (configurable)

TECHNICAL DETAILS:
- Database: designs, design_attributes, design_variations, design_scores
- Vector DB: Qdrant for semantic search (CLIP embeddings)
- Frontend: React gallery component + filters sidebar
- Backend: GET /api/v1/designs?q=search&filters=...
- Search: Hybrid endpoint combining PostgreSQL + Qdrant
- UI: Tag-based filtering, swipeable gallery on mobile
```

#### REQ-F-2.2: Custom Styles (Brand DNA)
**Priority:** P0  
**Estimation:** 36 hours  

```
REQUIREMENT:
Train custom AI models on brand moodboards/materials so all generations
match brand aesthetic.

FEATURES:
✓ Upload training images (≥20 per style)
✓ Style types: Moodboard, object, material, graphic, people
✓ Auto-train LoRA model (in background, ≤2h)
✓ Test generated images with custom style
✓ Deploy to platform (activate for all future generations)
✓ Fallback: If no custom style, use base model

ACCEPTANCE CRITERIA:
✓ Training: 50 images → LoRA model in ≤2 hours
✓ Storage: ~100MB per LoRA model in S3
✓ Inference: +5-10% latency vs base model
✓ Quality: Visual style matches training images
✓ Retraining: Support re-train with new images (update existing style)
✓ Tracking: MLflow logs training metrics

TECHNICAL DETAILS:
- Method: LoRA fine-tuning (kohya_ss or similar)
- Backend endpoint: POST /api/v1/custom_styles
- Training: Async Celery job (GPU-intensive)
- Storage: brand_custom_styles table + S3 weights
- Inference: Load LoRA weights at generation time
- Metadata: training_images_count, trained_at, model_version
- Testing: Test endpoint with sample prompts before deploying
```

### 2.3 SCORING & INTELLIGENCE

#### REQ-F-3.1: 5-Score Calculation
**Priority:** P1  
**Estimation:** 40 hours  

```
REQUIREMENT:
Automatically calculate 5 concept scores (0-100) for each design.

SCORES:
1. CREATIVE_SCORE: Originality + visual coherence
2. COMMERCIAL_SCORE: Estimated demand + trends
3. BRAND_FIT_SCORE: Adherence to brand DNA + guidelines
4. RISK_SCORE: Return risk + markdown risk (lower = better)
5. MARKETABILITY_SCORE: Storytelling potential + UGC appeal

ACCEPTANCE CRITERIA:
✓ Calculated within 5 seconds of design finalization
✓ Displayed as card: 0-100 scale, color-coded (red=bad, green=good)
✓ Show score breakdowns: "originality: 68%, coherence: 75%"
✓ Real-time refresh (async job, no blocking)
✓ Historical comparison: "Top 15% of your designs"
✓ Cache scores in Redis (1h TTL)
✓ Log calculation metadata (model_version, execution_time_ms)

TECHNICAL DETAILS:
- Pipeline: Extract features → Model inference → Aggregate scores
- Models:
  - Creative: CLIP embeddings vs historical + texture analysis
  - Commercial: LightGBM trained on sell-through history
  - Brand Fit: Custom style similarity + rule engine
  - Risk: Causal inference (DiD/RDD) on return/markdown rates
  - Marketability: LLM analysis of visual appeal
- Backend: POST /api/v1/designs/{design_id}/score
- Async: Celery job, return job_id immediately
- Fallback: If model fails, return null scores (don't break UI)
- Database: design_scores table
```

#### REQ-F-3.2: Design Recommendations Card
**Priority:** P1  
**Estimation:** 24 hours  

```
REQUIREMENT:
AI-powered recommendation card showing action (VOLUME/CÁPSULA/TEST/REJECT)
with explanation, strengths, alerts, and next steps.

RECOMMENDATION TYPES:
- VOLUME: 600-1000 units, high confidence
- CÁPSULA: 100-300 units, test/limited launch
- TEST: 50-100 units, pilot only
- REJECT: 0 units, don't launch

ACCEPTANCE CRITERIA:
✓ Clear recommendation type with depth (units suggested)
✓ Rationale: 1-2 sentence explanation
✓ Strengths: 2-3 bulleted highlights
✓ Alerts: 0-3 risk warnings
✓ Next action: Specific recommendation
✓ Confidence score: 0-100%
✓ LLM narrative: Long-form explanation (optional, expandable)
✓ Localization: PT-BR, EN, ES

TECHNICAL DETAILS:
- Backend endpoint: GET /api/v1/designs/{design_id}/recommendations
- Logic: Rule engine on top of 5 scores:
  if composite_score ≥75 && risk_score ≤20 → VOLUME
  if composite_score ≥75 && risk_score ≤40 → CÁPSULA
  if composite_score ≥60 && composite_score <75 → TEST
  else → REJECT
- LLM narrative: Prompt Claude API with scores + attributes
- Database: design_recommendations table
- UI: Card component with expandable sections
- Cache: Redis (2h TTL)
```

---

## 3. NON-FUNCTIONAL REQUIREMENTS

### 3.1 PERFORMANCE

| Metric | Target | P95 Latency |
|--------|--------|------------|
| Sketch upload | <5s | <10s |
| Render generation | <30s | <45s |
| Color variation | <15s | <20s |
| Batch variations (10) | <60s | <90s |
| Try-on (1 model) | <30s | <45s |
| Score calculation | <5s | <10s |
| Search (10k designs) | <1s | <3s |
| Page load (dashboard) | <2s | <4s |
| API response (non-async) | <200ms | <500ms |

### 3.2 RELIABILITY & UPTIME

- **Target Uptime:** 99.5% (monthly: ~3.6 hours downtime allowed)
- **GPU Failure Handling:** Auto-failover to Fermat API
- **Database Backup:** Daily (7-day retention)
- **Rollback Plan:** Blue-green deployment with 5-min rollback
- **Error Budget:** 43.2 minutes of unplanned downtime per month

### 3.3 SCALABILITY

- **Concurrent Users (Release 1):** 50 concurrent (peak)
- **Concurrent GPU Tasks:** 10 parallel renders
- **Design Storage:** 100k designs per brand (after 12 months)
- **Database Connections:** 100 max (PostgreSQL)
- **API Rate Limits:** 100 req/min per user, 10k req/min global

### 3.4 SECURITY & COMPLIANCE

- **Authentication:** JWT tokens (30-day expiry)
- **Authorization:** Role-based access control (RBAC)
- **Data Encryption:** TLS 1.3 in transit, AES-256 at rest
- **GDPR Compliance:** Right to deletion, data export within 48h
- **LGPD Compliance:** (Brazilian data protection)
- **IP Protection:** No training on user data; explicit ownership guarantee
- **Audit Logging:** All API calls logged with user_id, timestamp, action
- **DDoS Protection:** AWS WAF rules + rate limiting

---

## 4. DATA REQUIREMENTS

### 4.1 DATA INPUTS

```
DESIGN ATTRIBUTES (required for scoring):
- silhoueta: "A-line", "fitted", "straight", "oversized", "wrap", etc
- comprimento: "mini", "knee", "midi", "maxi"
- decote: "V-neck", "round", "boat", "high-neck"
- manga: "sleeveless", "short", "3/4", "long"
- tecido_primario: "silk", "cotton", "wool", "polyester"
- peso_tecido: "light", "medium", "heavy"
- cor_hex: "#e74c3c" (hex code)
- cor_pantone: "18-1546" (Pantone code)
- categoria: "dresses", "tops", "bottoms", "outerwear", "accessories"
- ocasiao: ["formal", "evening", "casual", "sport"]
- sazonalidade: "spring/summer", "fall/winter", "all-year"
- faixa_preco: {min: 150, max: 300} (EUR)

EMBEDDINGS (auto-generated):
- embedding_visual: 512-dim CLIP embedding (auto-generated from render)
- embedding_conceitual: 768-dim custom embedding (auto-generated)
```

### 4.2 DATA STORAGE

```
PRIMARY:
- PostgreSQL: Metadata, attributes, user data, audit logs
- S3: Images (sketches, renders, variations, tryons)
- Qdrant: Vector embeddings for semantic search

ANALYTICAL:
- Databricks Delta Lake: Historical SKU data, performance metrics
- MLflow: Model tracking, experiment logs

CACHE:
- Redis: Hot renders, scores, search results (1-2h TTL)
```

---

## 5. INTEGRATION REQUIREMENTS

### 5.1 EXTERNAL SERVICES (Release 1)

```
OPTIONAL (Fallback/Enhancement):
- Fermat API: Fallback for render generation if own model fails
- Claude API: LLM for recommendation narratives + explainability
- WGSN/Pinterest APIs: Trend signals (optional for commercial score)

NOT REQUIRED (Release 1):
- ERP/PLM integrations (Release 2)
- Shopify/e-commerce (Release 2)
- Manufacturing systems (Release 3)
```

### 5.2 API VERSIONING

```
Current: /api/v1/
Future-proof: Design for v2 compatibility
  - Deprecation window: 6 months before removing v1
  - Sunset notifications: Email 90 days before
  - Changelog: Detailed in API docs
```

---

## 6. ACCEPTANCE TEST SCENARIOS

### Test Scenario 1: End-to-End Design Creation (Happy Path)
```
1. Designer uploads sketch (JPG, 5MB) → design_id returned immediately
2. System auto-processes sketch → Canny edge detection
3. Designer customizes prompt → "silk, premium evening, elegant"
4. System generates render → <30s, high quality
5. Designer generates 5 color variations → <60s total
6. Designer requests try-on (3 models x 2 poses) → <2min total
7. System calculates scores → composite_score shown
8. System shows recommendation → "CÁPSULA, 200 units"
9. Designer saves to library → Appears in gallery
10. Confirm: All assets in S3, metadata in PostgreSQL, scores in Redis

PASS IF:
✓ Render quality ≥ 4/5 (subjective but clear visual quality)
✓ All timings meet targets
✓ No errors in logs
✓ Assets persist after 24h (cache refresh)
```

### Test Scenario 2: Custom Style Training
```
1. Brand manager uploads 50 moodboard images
2. System initiates LoRA training (async)
3. Training completes in ≤2h
4. Brand manager tests custom style with sample design
5. Brand switches "use custom style" toggle ON
6. New designs auto-use custom style
7. Confirm: LoRA weights in S3, embedding_vector in database

PASS IF:
✓ Training time ≤2h
✓ Generated designs visually match training aesthetic
✓ Toggle switches style seamlessly (no re-renders needed)
```

### Test Scenario 3: Scoring Accuracy
```
1. Generate 20 designs across different categories
2. Calculate scores for all 20
3. Launch these designs in production (real sales)
4. After 1 month, compare:
   - Predicted sell-through vs actual sell-through
   - Predicted margin vs actual margin
5. Calculate MAPE (Mean Absolute Percentage Error)

PASS IF:
✓ MAPE ≤30% (acceptable for MVP)
✓ Correlation(predicted, actual) ≥0.65
✓ No systematic bias (predictions are on average unbiased)
```

---

## 7. BUILD PHASES (Release 1)

| Phase | Duration | Output | Owner |
|-------|----------|--------|-------|
| Infra setup | 2 weeks | K8s, PostgreSQL, S3, Redis | DevOps |
| Backend scaffold | 2 weeks | FastAPI boilerplate, auth, logging | Backend |
| Core features (1.1-1.5) | 6 weeks | All creation workflows | Backend + ML |
| Asset library (2.1-2.2) | 3 weeks | Library, custom styles, search | Backend |
| Scoring (3.1-3.2) | 2 weeks | Scores, recommendations, caching | ML |
| Frontend | 8 weeks | React UI, design system, components | Frontend |
| Testing & QA | 2 weeks | E2E tests, load tests, security audit | QA + Sec |
| **TOTAL** | **19 weeks** | **Release 1 MVP** | **Team** |

---

## 8. SUCCESS CRITERIA (Release 1 Go-Live)

```
HARD GATES (must achieve):
✅ Render quality ≥90% parity with Fermat (blind A/B test)
✅ Render speed p95 ≤35 seconds (allows 5s buffer)
✅ System uptime ≥99.5% (over 7-day test run)
✅ 5+ brands able to onboard without support
✅ Zero critical security vulnerabilities (OWASP top 10)

SOFT GATES (strongly desired):
✅ NPS ≥35 (from 5 pilot brands)
✅ Design time savings ≥40% (measured A/B test)
✅ <10% feature request backlog (users satisfied)
✅ Scoring accuracy MAPE ≤30% (early validation)
```

---

## END OF REQUIREMENTS.MD
