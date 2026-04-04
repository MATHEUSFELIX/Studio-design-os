# Creative Commerce OS — Design.md

**Version:** 1.0  
**Last Updated:** 2025-04-03  
**For:** Claude Code / Kiro / Antygravity Code Agents

---

## 1. SYSTEM ARCHITECTURE

### 1.1 High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│ CLIENT LAYER (Browser / Mobile)                                 │
├─────────────────────────────────────────────────────────────────┤
│ React SPA (TypeScript, React 18)                                │
│ ├─ Sketch Editor (Konva.js)                                    │
│ ├─ Design Dashboard                                            │
│ ├─ Scoring Card + Recommendations                             │
│ ├─ Try-on Viewer (Three.js WebGL)                             │
│ └─ Asset Library Gallery                                       │
└─────────────────────────────────────────────────────────────────┘
                              ↓ HTTP/REST
┌─────────────────────────────────────────────────────────────────┐
│ API GATEWAY + AUTHENTICATION                                    │
├─────────────────────────────────────────────────────────────────┤
│ AWS ALB (Load Balancer)                                         │
│ ├─ Rate limiting (100 req/min per user)                        │
│ ├─ WAF rules (DDoS, injection)                                 │
│ └─ SSL/TLS termination                                         │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ BACKEND LAYER (FastAPI - 3 replicas in K8s)                    │
├─────────────────────────────────────────────────────────────────┤
│ FastAPI App (Python 3.11)                                       │
│ ├─ /api/v1/designs (CRUD)                                      │
│ ├─ /api/v1/render (generate, batch)                            │
│ ├─ /api/v1/variations (color, material, print)                 │
│ ├─ /api/v1/tryons (virtual models)                             │
│ ├─ /api/v1/scores (calculate async)                            │
│ ├─ /api/v1/assets (library, search)                            │
│ ├─ /api/v1/custom_styles (train, deploy)                       │
│ ├─ /api/v1/health (monitoring)                                 │
│ └─ Middleware:                                                  │
│    ├─ JWT auth                                                  │
│    ├─ Logging (structured JSON)                                │
│    ├─ Error handling (global exception handler)                │
│    └─ Request tracing (OpenTelemetry)                          │
└─────────────────────────────────────────────────────────────────┘
     ↓                  ↓                  ↓
┌─────────────┐  ┌──────────────┐  ┌──────────────────┐
│ POSTGRES    │  │ REDIS        │  │ S3 (SKETCHES,    │
│ (Metadata)  │  │ (Cache)      │  │ RENDERS, VARS)   │
│             │  │              │  │                  │
│ - designs   │  │ - Hot renders│  │ - sketches/      │
│ - attrs     │  │ - Scores     │  │ - renders/       │
│ - users     │  │ - Search     │  │ - variations/    │
│ - audit     │  │ - Sessions   │  │ - custom_models/ │
└─────────────┘  └──────────────┘  └──────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ ASYNC PROCESSING LAYER (Celery + RabbitMQ)                     │
├─────────────────────────────────────────────────────────────────┤
│ Worker Nodes (GPU-enabled)                                      │
│ ├─ Render Task Worker (batch: 1-3 concurrent)                  │
│ ├─ Variation Task Worker (batch: 2-5 concurrent)               │
│ ├─ Try-on Task Worker (batch: 1-2 concurrent)                  │
│ ├─ Scoring Task Worker (CPU, high concurrency)                 │
│ └─ LoRA Training Task Worker (GPU, exclusive)                  │
│                                                                  │
│ Queue: RabbitMQ (3-node cluster)                               │
│ ├─ render_queue (GPU priority)                                 │
│ ├─ scoring_queue (CPU, high throughput)                        │
│ └─ training_queue (GPU, lowest priority, exclusive)            │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ AI/ML INFERENCE LAYER                                           │
├─────────────────────────────────────────────────────────────────┤
│ GPU Cluster (2x A100 / V100)                                    │
│ ├─ Stable Diffusion (render, variations, tryons)               │
│ ├─ ControlNet (layout guidance)                                │
│ ├─ CLIP (embeddings)                                           │
│ ├─ LightGBM (scoring)                                          │
│ ├─ LoRA weights (custom styles, loaded on-demand)              │
│ └─ Fallback: Fermat API client (circuit breaker)               │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ DATA LAYER                                                      │
├─────────────────────────────────────────────────────────────────┤
│ PostgreSQL (primary DB)                                         │
│ Qdrant (vector search, CLIP embeddings)                        │
│ Databricks Delta Lake (analytical, historical SKUs)            │
│ S3 Data Lake (raw images, logs)                                │
└─────────────────────────────────────────────────────────────────┘
```

### 1.2 Technology Stack

| Layer | Technology | Rationale |
|-------|-----------|-----------|
| **Frontend** | React 18 + TypeScript | Modern, type-safe, large ecosystem |
| **Styling** | TailwindCSS + shadcn/ui | Fast, polished, component library |
| **Canvas** | Konva.js | Sketch drawing, layers, transforms |
| **3D/WebGL** | Three.js | Try-on visualization, model rendering |
| **Backend** | FastAPI | Async, modern, great for ML pipelines |
| **Async** | Celery + RabbitMQ | Distributed task processing, priority queues |
| **Database (Transactional)** | PostgreSQL 15 | ACID, JSON support, extensions |
| **Cache** | Redis 7.0 | Fast cache for hot renders, sessions |
| **Object Storage** | AWS S3 | Cheap, scalable, edge-cached |
| **Vector Search** | Qdrant | Fast semantic search (CLIP embeddings) |
| **AI Models** | Diffusers, Transformers | PyTorch ecosystem, well-maintained |
| **ML Models** | LightGBM, scikit-learn | Fast, interpretable |
| **ML Ops** | MLflow + Databricks | Experiment tracking, model registry |
| **Monitoring** | DataDog / Prometheus | Observability, alerting |
| **Containerization** | Docker | Standardized deployment |
| **Orchestration** | Kubernetes (EKS) | Auto-scaling, self-healing |
| **CI/CD** | GitHub Actions | Automated testing, deployment |
| **IaC** | Terraform | Infrastructure as code, reproducible |

---

## 2. COMPONENT ARCHITECTURE

### 2.1 Backend Services (Microservices-style)

```
SERVICE 1: Design Service (FastAPI app)
├─ Responsibilities:
│  ├─ CRUD designs
│  ├─ Track design status
│  ├─ Manage design attributes
│  ├─ Orchestrate rendering jobs
│  └─ Return design objects to frontend
├─ Database: designs, design_attributes tables
├─ Cache: Redis (design objects, 1h TTL)
├─ External calls: Queue render job to Celery

SERVICE 2: Render Service (Celery worker + FastAPI handler)
├─ Responsibilities:
│  ├─ Convert sketch → edge map
│  ├─ Run diffusion model inference
│  ├─ Apply ControlNet for layout
│  ├─ Handle GPU resource management
│  └─ Cache final render
├─ Infrastructure: GPU cluster
├─ Model: Stable Diffusion v1.5 (in memory)
├─ Fallback: Fermat API client with circuit breaker

SERVICE 3: Variation Service (Celery worker + FastAPI handler)
├─ Responsibilities:
│  ├─ Color swap (conditional diffusion)
│  ├─ Material swap (texture mapping)
│  ├─ Print placement (inpainting)
│  ├─ Batch processing (parallel tasks)
│  └─ Cache variations
├─ Infrastructure: GPU cluster (shared with render service)
├─ Model: Same as render + inpainting models

SERVICE 4: Try-on Service (Celery worker + FastAPI handler)
├─ Responsibilities:
│  ├─ Load virtual models
│  ├─ Pose estimation + control
│  ├─ Inpaint design on model
│  ├─ Apply background
│  └─ Generate high-res output
├─ Infrastructure: GPU cluster
├─ Models: Pre-trained pose, inpainting models

SERVICE 5: Scoring Service (Celery worker + FastAPI handler)
├─ Responsibilities:
│  ├─ Extract visual features (CLIP)
│  ├─ Extract structural features
│  ├─ Run ML scoring models
│  ├─ Cache scores
│  └─ Generate recommendations
├─ Models: CLIP, LightGBM, rule engine
├─ Infrastructure: CPU (can be shared with main API)
├─ Cache: Redis scores (2h TTL)

SERVICE 6: Asset Service (FastAPI endpoints)
├─ Responsibilities:
│  ├─ Design CRUD (advanced)
│  ├─ Full-text search
│  ├─ Semantic search (Qdrant)
│  ├─ Versioning + comparison
│  └─ Export (ZIP)
├─ Database: designs + design_variations
├─ Vector DB: Qdrant for CLIP embeddings
├─ Cache: Search results (1h TTL)

SERVICE 7: Custom Style Service (Celery worker + FastAPI handler)
├─ Responsibilities:
│  ├─ Accept training images
│  ├─ Prepare dataset (validation, resizing)
│  ├─ Train LoRA model
│  ├─ Store weights in S3
│  ├─ Test generation
│  └─ Activate for brand
├─ Infrastructure: GPU cluster (exclusive during training)
├─ Model: Stable Diffusion + LoRA training script
├─ Storage: brand_custom_styles table + S3 weights

SERVICE 8: Recommendation Service (FastAPI endpoint + Claude API client)
├─ Responsibilities:
│  ├─ Aggregate 5 scores
│  ├─ Apply rule logic
│  ├─ Generate recommendation type
│  ├─ Call Claude for narrative
│  └─ Cache recommendation
├─ External: Claude API (gpt-4-turbo)
├─ Cache: Recommendations (2h TTL)
├─ Fallback: If Claude fails, return text template
```

### 2.2 Frontend Components

```
CONTAINER COMPONENTS:
├─ DesignDashboard (main page)
│  ├─ children: SketchEditor, DesignGallery, ScoreCard
│  ├─ State: currentDesignId, designs[], filter
│  └─ API: GET /designs, POST /designs, PATCH /designs
│
├─ SketchCanvas (sketch upload + preview)
│  ├─ children: KonvaLayer, ControlPanel
│  ├─ State: sketchImage, uploadProgress
│  └─ API: POST /designs/upload
│
├─ RenderPreview (display render + variations)
│  ├─ children: ImageGallery, ControlButtons
│  ├─ State: currentRender, variations[], selectedVariation
│  └─ API: POST /render, POST /variations/{type}
│
├─ TryOnViewer (virtual model display)
│  ├─ children: ThreeJSCanvas, ModelSelector, ControlPanel
│  ├─ State: selectedModel, selectedPose, selectedBg
│  └─ API: POST /tryons
│
├─ ScoreCard (5 scores + recommendation)
│  ├─ children: ScoreBar[], RecommendationBox
│  ├─ State: scores{}, recommendation
│  └─ API: GET /scores, GET /recommendations
│
└─ AssetLibrary (search + versioning)
   ├─ children: SearchBar, DesignGrid, FilterSidebar
   ├─ State: searchQuery, filters, designs[]
   └─ API: GET /assets/search, GET /assets/compare

PRESENTATION COMPONENTS:
├─ ScoreBar (single score visualization)
├─ RecommendationBox (recommendation card)
├─ ImageGallery (swipeable image grid)
├─ ControlPanel (buttons + sliders)
├─ Modal (dialog windows)
├─ Tooltip (information popover)
└─ LoadingSpinner (async job feedback)

HOOKS:
├─ useDesign() → {design, loading, error, updateDesign}
├─ useRender() → {render, isRendering, generateRender}
├─ useScores() → {scores, loading, recalculate}
├─ useSearch() → {results, loading, search, filters}
└─ useAuth() → {user, token, login, logout}
```

---

## 3. DATA FLOW DIAGRAMS

### 3.1 Sketch-to-Render Flow

```
┌─ Designer uploads sketch (JPG)
│  └─ POST /api/v1/designs/upload
│
├─ Backend:
│  ├─ Validate (size, format, resolution)
│  ├─ Store in S3: sketches/{brand_id}/{design_id}/{timestamp}.jpg
│  ├─ Create design record (status: "sketch")
│  └─ Return design_id immediately
│
└─ Frontend: Show "Sketch uploaded, ready to render"
   └─ Designer provides prompt: "silk, premium, elegant"
      └─ POST /api/v1/designs/{design_id}/render
         └─ Backend:
            ├─ Enqueue Celery task: "render_task"
            ├─ Return job_id + polling endpoint
            └─ Worker processes:
               ├─ Read sketch from S3
               ├─ Generate Canny edges
               ├─ Load Stable Diffusion + ControlNet
               ├─ Run inference (25 steps)
               ├─ Post-process (denoise, upscale)
               ├─ Cache in S3: renders/{design_id}/render_v1.png
               ├─ Cache in Redis: "render:{design_id}" (1h)
               ├─ Update design.render_url in PostgreSQL
               ├─ Change status: "render_generated"
               └─ Return result via polling
            │
            └─ Frontend:
               ├─ Poll GET /api/v1/jobs/{job_id}
               ├─ Show progress bar
               ├─ Display render when ready
               └─ Show scores (async calculated)

TIMING:
├─ Sketch upload: <5s
├─ Render generation: 25-35s
├─ Front-end polling: 500ms intervals
└─ Total perceived time: ~35-40s (user sees progress)
```

### 3.2 Scoring Flow

```
┌─ Design is finalized (render generated + variations created)
│  └─ Trigger: POST /api/v1/designs/{design_id}/score
│
├─ Backend enqueues async Celery job: "score_task"
│  └─ Return immediately (job_id)
│
├─ Worker (CPU) processes in parallel:
│  ├─ CREATIVE SCORE:
│  │  ├─ Load design.render_url from S3
│  │  ├─ Generate CLIP embedding (512-dim)
│  │  ├─ Load historical embeddings from Qdrant
│  │  ├─ Calculate originality (1 - mean_similarity)
│  │  ├─ Calculate texture_variance
│  │  ├─ Composite: 0.5*orig + 0.35*cohere + 0.15*complex
│  │  └─ Result: creative_score (0-100)
│  │
│  ├─ COMMERCIAL SCORE:
│  │  ├─ Extract design.attributes
│  │  ├─ Query historical_skus (similar category/silhoueta)
│  │  ├─ LightGBM model.predict(features)
│  │  ├─ Apply seasonality multiplier
│  │  └─ Result: commercial_score (0-100)
│  │
│  ├─ BRAND FIT SCORE:
│  │  ├─ Load brand.custom_style_embedding
│  │  ├─ Calculate cosine_similarity(design_emb, brand_emb)
│  │  ├─ Check brand rules (constraints)
│  │  └─ Result: brand_fit_score (0-100)
│  │
│  ├─ RISK SCORE:
│  │  ├─ Estimate return_risk (causal DiD on category)
│  │  ├─ Estimate markdown_risk (RDD on seasonality)
│  │  ├─ Estimate cannibalization (similarity to other designs)
│  │  ├─ Estimate complexity_risk (production difficulty)
│  │  └─ Result: risk_score (0-100, lower=better)
│  │
│  └─ MARKETABILITY SCORE:
│     ├─ LLM analyze visual appeal
│     ├─ Score UGC potential (trending silhouetas, colors)
│     └─ Result: marketability_score (0-100)
│
├─ Composite score: weighted average of all 5
│
├─ Generate recommendation:
│  ├─ Rule logic:
│  │  if composite ≥75 && risk ≤20 → VOLUME (600-1000 units)
│  │  if composite ≥75 && risk ≤40 → CÁPSULA (200-300 units)
│  │  if composite ≥60 → TEST (50-100 units)
│  │  else → REJECT (0 units)
│  │
│  └─ Call Claude API for narrative:
│     └─ Prompt: "Given scores {creative: 68, commercial: 72, ...},
│        generate a 2-sentence recommendation explanation in Portuguese"
│
├─ Store in design_scores + design_recommendations tables
├─ Cache in Redis: "scores:{design_id}" (2h TTL)
│
└─ Frontend:
   ├─ Poll GET /api/v1/jobs/{job_id}
   ├─ Display score card with color-coded bars
   ├─ Show recommendation box with strengths/alerts
   └─ Allow expand for full narrative

TIMING:
├─ Feature extraction: 2s
├─ Model inference (5 models in parallel): 3s
├─ LLM call (Claude): 2-3s
└─ Total: <5-8s (async, non-blocking)
```

---

## 4. DATABASE SCHEMA (Logical View)

### 4.1 Core Tables

```
TABLE: designs
├─ design_id (UUID, PK)
├─ brand_id (FK → brands)
├─ designer_id (FK → users)
├─ sketch_url (S3 path)
├─ render_url (S3 path, nullable)
├─ flat_drawing_url (S3 path, nullable)
├─ status (enum: sketch, render_generated, scored, approved, in_production, launched, archived)
├─ metadata (JSON: generation_prompt, model_version, user_notes)
├─ created_at (timestamp)
└─ updated_at (timestamp)

TABLE: design_attributes
├─ design_id (FK → designs, PK)
├─ silhueta (string)
├─ comprimento (string)
├─ decote (string)
├─ manga (string)
├─ tecido_primario (string)
├─ peso_tecido (string)
├─ textura (string)
├─ cor_hex (string)
├─ cor_pantone (string)
├─ cor_familia (string)
├─ categoria (string)
├─ ocasiao (JSON array: ["formal", "evening"])
├─ sazonalidade (string)
├─ faixa_preco_min (decimal)
├─ faixa_preco_max (decimal)
├─ embedding_visual (binary: 512 floats, 2KB)
├─ embedding_conceitual (binary: 768 floats, 3KB)
└─ created_at (timestamp)

TABLE: design_scores
├─ design_id (FK → designs, PK)
├─ calculation_timestamp (timestamp, PK)
├─ creative_score (decimal 5,2)
├─ commercial_score (decimal 5,2)
├─ brand_fit_score (decimal 5,2)
├─ risk_score (decimal 5,2)
├─ marketability_score (decimal 5,2)
├─ composite_score (decimal 5,2)
├─ creative_breakdown (JSON: {originality: 68, coherence: 75})
├─ commercial_breakdown (JSON: {...})
├─ risk_breakdown (JSON: {...})
├─ model_version (string: "v1.0.0")
├─ execution_time_ms (int)
└─ (Latest scores accessible via WHERE calculation_timestamp = MAX)

TABLE: design_variations
├─ variation_id (UUID, PK)
├─ design_id (FK → designs)
├─ variation_type (enum: color_swap, material_swap, print, tryon, flat)
├─ variation_render_url (S3 path)
├─ variation_attributes (JSON: {cor_hex: "#abc", ...})
├─ created_at (timestamp)
└─ (Unlimited variations per design, stored separately)

TABLE: design_recommendations
├─ recommendation_id (UUID, PK)
├─ design_id (FK → designs)
├─ generated_at (timestamp)
├─ recommendation_type (enum: VOLUME, CÁPSULA, TEST, REJECT)
├─ recommendation_depth (int: 600 units)
├─ rationale (text: 1-2 sentence explanation)
├─ strengths (JSON array: ["original visual", "high demand"])
├─ alerts (JSON array: ["high return risk"])
├─ next_action (text: "Recomendado para volume")
├─ narrative (text: long-form LLM-generated explanation)
├─ model_version (string)
├─ confidence_score (decimal 5,2: 0-100%)
└─ (Latest recommendation accessible via GROUP BY design_id + MAX)

TABLE: brand_custom_styles
├─ style_id (UUID, PK)
├─ brand_id (FK → brands)
├─ style_name (string)
├─ style_type (enum: moodboard, object, material, graphic, people)
├─ training_images_count (int)
├─ embedding_vector (binary: 512 floats, avg of training images)
├─ created_at (timestamp)
├─ trained_at (timestamp)
├─ model_version (string: "lora_v1")
├─ model_weights_s3_path (string: "s3://custom_models/brand_001/style_001/")
├─ is_active (boolean: true if deployed)
└─ (One active custom style per brand at a time)

TABLE: users
├─ user_id (UUID, PK)
├─ brand_id (FK → brands)
├─ user_name (string)
├─ email (string, unique)
├─ role (enum: designer, product_manager, commercial, admin)
├─ created_at (timestamp)
└─ (Auth handled via JWT, not stored in DB)

TABLE: brands
├─ brand_id (UUID, PK)
├─ brand_name (string)
├─ slug (string, unique)
├─ created_at (timestamp)
├─ metadata (JSON: {positioning, color_palette, price_range, return_rate_baseline})
└─ (Tenant data, one row per brand)
```

### 4.2 Indexes (Performance Critical)

```
CREATE INDEX idx_designs_brand_status ON designs(brand_id, status);
CREATE INDEX idx_designs_created_at ON designs(created_at DESC);
CREATE INDEX idx_design_scores_design_id ON design_scores(design_id);
CREATE INDEX idx_design_attrs_categoria ON design_attributes(categoria);
CREATE INDEX idx_design_attrs_silhueta ON design_attributes(silhueta);
CREATE INDEX idx_users_brand_id ON users(brand_id);
CREATE INDEX idx_audit_changed_by ON audit_log(changed_by_user_id, changed_at DESC);
```

---

## 5. API ENDPOINT DESIGN

### 5.1 RESTful Principles

```
RESOURCE DESIGN:
/api/v1/designs              → Collection
/api/v1/designs/{id}        → Single design
/api/v1/designs/{id}/render     → Render sub-resource
/api/v1/designs/{id}/scores     → Scores sub-resource
/api/v1/designs/{id}/variations → Variations collection

HTTP METHODS:
POST   → Create new resource
GET    → Retrieve resource(s)
PATCH  → Partial update
DELETE → Delete resource
HEAD   → Check existence (optional)

RESPONSE FORMAT (standard):
{
  "status": "success" | "error",
  "data": {...},
  "error": null | {code: "...", message: "..."},
  "pagination": {total, limit, offset},
  "timestamp": "2025-04-03T10:00:00Z"
}

ASYNC JOBS (long-running):
POST   /api/v1/designs/{id}/render
└─ Immediate response: {job_id, status: "queued"}
GET    /api/v1/jobs/{job_id}
└─ Poll for completion: {status: "processing|completed|failed", progress: 45%, result: {...}}
```

### 5.2 Key Endpoints (Detailed Spec)

```
ENDPOINT: POST /api/v1/designs/upload
Purpose: Upload sketch image
Auth: JWT required (designer role)
Body:
{
  "brand_id": "asos_001",
  "file": <binary jpg/png, max 20MB>,
  "user_notes": "Elegant evening dress, midi length"
}
Response (201 Created):
{
  "design_id": "d_a1b2c3d4",
  "status": "sketch",
  "sketch_url": "s3://sketches/asos_001/d_a1b2c3d4/20250403T100000.jpg",
  "created_at": "2025-04-03T10:00:00Z"
}

---

ENDPOINT: POST /api/v1/designs/{design_id}/render
Purpose: Generate high-fidelity render from sketch
Auth: JWT required
Body:
{
  "prompt": "professional photoshoot, elegant silk dress, premium",
  "negative_prompt": "blurry, low quality, distorted",
  "num_inference_steps": 25  (optional, default 25)
}
Response (202 Accepted):
{
  "job_id": "job_render_xxxxx",
  "status": "queued",
  "estimated_duration_seconds": 35,
  "polling_interval_seconds": 1,
  "eta": "2025-04-03T10:00:35Z"
}

Poll: GET /api/v1/jobs/job_render_xxxxx
Response (if processing):
{
  "job_id": "job_render_xxxxx",
  "status": "processing",
  "progress_percent": 45,
  "current_step": "diffusion inference (step 11/25)"
}

Response (when complete, 200 OK):
{
  "job_id": "job_render_xxxxx",
  "status": "completed",
  "design_id": "d_a1b2c3d4",
  "render_url": "s3://renders/d_a1b2c3d4/render_v1.png",
  "generation_time_ms": 32000,
  "model_version": "sd-v1.5-controlnet",
  "seed": 12345  (for reproducibility)
}

---

ENDPOINT: POST /api/v1/designs/{design_id}/variations/color_swap
Purpose: Generate color variations
Auth: JWT required
Body:
{
  "new_color_hex": "#e74c3c",
  "num_variations": 5
}
Response (202 Accepted):
{
  "job_id": "job_var_xxxxx",
  "status": "queued",
  "num_variations": 5,
  "estimated_duration_seconds": 60
}

Poll + complete same as above
Response (completed):
{
  "job_id": "job_var_xxxxx",
  "status": "completed",
  "variations": [
    {
      "variation_id": "v_1",
      "variation_type": "color_swap",
      "color_hex": "#e74c3c",
      "render_url": "s3://variations/..."
    },
    {...}
  ]
}

---

ENDPOINT: POST /api/v1/designs/{design_id}/score
Purpose: Calculate 5 scores (async)
Auth: JWT required
Body: {} (empty)
Response (202 Accepted):
{
  "job_id": "job_score_xxxxx",
  "status": "queued"
}

Poll + complete
Response (completed, 200 OK):
{
  "design_id": "d_a1b2c3d4",
  "scores": {
    "creative_score": 68,
    "commercial_score": 72,
    "brand_fit_score": 85,
    "risk_score": 15,
    "marketability_score": 71,
    "composite_score": 74
  },
  "recommendation": {
    "type": "CÁPSULA",
    "depth": 200,
    "rationale": "Design competente com risco moderado"
  },
  "calculated_at": "2025-04-03T10:05:00Z"
}

---

ENDPOINT: GET /api/v1/designs?brand_id=asos_001&status=scored&limit=20&offset=0
Purpose: List designs with filtering
Auth: JWT required
Query params:
├─ brand_id (required): Brand ID
├─ status (optional): Filter by status
├─ category (optional): Filter by category
├─ created_after (optional): ISO timestamp
├─ limit (optional, default 20): Page size
└─ offset (optional, default 0): Pagination offset
Response (200 OK):
{
  "total": 45,
  "limit": 20,
  "offset": 0,
  "designs": [
    {
      "design_id": "d_a1b2c3d4",
      "status": "scored",
      "attributes": {...},
      "scores": {...},
      "recommendation": {...}
    },
    {...}
  ]
}

---

ENDPOINT: GET /api/v1/assets/search?q=red+dress&limit=10
Purpose: Search designs (hybrid: keyword + semantic)
Auth: JWT required
Query params:
├─ q (required): Search query
├─ limit (optional): Results count
└─ offset (optional): Pagination
Response (200 OK):
{
  "results": [
    {
      "design_id": "d_...",
      "relevance_score": 0.92,
      "search_type": "semantic"  (or "keyword")
    }
  ],
  "total": 8
}

---

ENDPOINT: POST /api/v1/custom_styles
Purpose: Start LoRA training
Auth: JWT required (admin role)
Body:
{
  "brand_id": "asos_001",
  "style_name": "Premium Evening",
  "style_type": "moodboard",
  "training_images": ["img1.jpg", "img2.jpg", ...],
  "num_images": 50
}
Response (202 Accepted):
{
  "style_id": "style_xxxxx",
  "status": "training",
  "eta_minutes": 45,
  "job_id": "job_lora_xxxxx"
}

Poll + complete
Response (completed, 200 OK):
{
  "style_id": "style_xxxxx",
  "status": "ready",
  "model_version": "lora_v1",
  "trained_at": "2025-04-03T11:00:00Z",
  "can_activate": true
}

ACTIVATE: POST /api/v1/custom_styles/{style_id}/activate
└─ Response: {style_id, is_active: true}
```

---

## 6. ERROR HANDLING & STATUS CODES

```
2xx SUCCESS:
├─ 200 OK: Successful GET, synchronous operation
├─ 201 Created: Successful POST (resource created)
└─ 202 Accepted: Async job queued

4xx CLIENT ERROR:
├─ 400 Bad Request: Invalid request body
├─ 401 Unauthorized: Missing/invalid JWT
├─ 403 Forbidden: Insufficient permissions
├─ 404 Not Found: Resource doesn't exist
└─ 409 Conflict: Design already in production (can't modify)

5xx SERVER ERROR:
├─ 500 Internal Server Error: Unhandled exception
├─ 502 Bad Gateway: Upstream service unavailable
├─ 503 Service Unavailable: Maintenance mode
└─ 504 Gateway Timeout: Long-running request timeout

ERROR RESPONSE FORMAT:
{
  "status": "error",
  "error": {
    "code": "INVALID_DESIGN_STATUS",
    "message": "Cannot render design with status 'archived'",
    "details": {...},
    "timestamp": "2025-04-03T10:00:00Z"
  }
}
```

---

## 7. AUTHENTICATION & AUTHORIZATION

```
AUTHENTICATION: JWT (JSON Web Tokens)
├─ Flow: POST /auth/login {email, password} → {access_token, refresh_token}
├─ Header: Authorization: Bearer {access_token}
├─ Expiry: 30 days (refresh token), 1 hour (access token)
└─ Payload: {sub: user_id, brand_id, role, exp}

AUTHORIZATION (RBAC):
├─ designer: Can create/edit own designs, view scores
├─ product_manager: Can view all designs, create recommendations, approve designs
├─ commercial: Can view scores, access analytics
└─ admin: Full access, manage users, train custom styles

MIDDLEWARE:
├─ @auth_required: Validate JWT presence
├─ @role_required("admin"): Validate role
└─ @brand_scoped: Ensure user only accesses own brand's data

EXAMPLES:
POST /api/v1/designs/{id}/render
└─ @auth_required + @brand_scoped
   (Designer can render own designs in their brand)

POST /api/v1/custom_styles
└─ @auth_required + @role_required("admin")
   (Only admins can train new styles)

GET /api/v1/designs?brand_id=...
└─ @auth_required + @brand_scoped
   (Users can only query their own brand)
```

---

## 8. PERFORMANCE OPTIMIZATION STRATEGIES

### 8.1 Caching Layer

```
REDIS CACHE STRATEGY:
├─ Key: "designs:{design_id}" → design object (1h TTL)
├─ Key: "renders:{design_id}:v{n}" → render image URL (24h TTL)
├─ Key: "scores:{design_id}" → score object (2h TTL)
├─ Key: "search:{q}:{limit}:{offset}" → search results (1h TTL)
├─ Key: "custom_style:{style_id}" → LoRA weights path (permanent)
├─ Key: "session:{token}" → user session (30 days)
│
└─ Invalidation:
   └─ When design updated: INVALIDATE designs:{design_id}, search:*
   └─ When render generated: INVALIDATE designs:{design_id}
   └─ When scores recalculated: INVALIDATE scores:{design_id}

S3 CACHING:
├─ CloudFront distribution for renders + variations (CDN)
├─ Edge caching: 24 hours
├─ Gzip compression for images
└─ Versioned URLs (immutable cache keys)

DATABASE QUERY OPTIMIZATION:
├─ Connection pooling (pgbouncer, 100 connections)
├─ Prepared statements (prevent SQL injection)
├─ Batch queries (combine multiple requests)
├─ Async queries (non-blocking in FastAPI)
└─ Indexes on frequently filtered columns (brand_id, status, category)

GPU INFERENCE OPTIMIZATION:
├─ Model in GPU memory (always loaded)
├─ Batch inference (combine 2-3 requests if possible)
├─ Mixed precision (float16 to reduce memory)
├─ KV cache for diffusion (reduce computation)
└─ LoRA weights loaded on-demand (unload when done)
```

### 8.2 Load Testing Targets

```
API SERVER (FastAPI):
├─ Concurrent users: 50
├─ RPS (requests per second): 100
├─ p95 latency (non-async): <500ms
└─ Error rate: <0.1%

GPU WORKERS:
├─ Concurrent render jobs: 3-5
├─ Queue depth: <20 (else notify admin)
├─ p95 render time: <45s
└─ GPU utilization: 80-95% (balanced)

DATABASE:
├─ Query latency (p95): <50ms
├─ Connection pool: 80-100 active
├─ Transaction size: <1MB
└─ Backup time: <30 minutes

VECTOR SEARCH (Qdrant):
├─ Search latency (p95): <500ms
├─ Embeddings stored: 100k+ (scalable)
└─ Replication factor: 2 (HA)
```

---

## END OF DESIGN.MD
