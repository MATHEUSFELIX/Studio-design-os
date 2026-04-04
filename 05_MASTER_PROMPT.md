# CREATIVE COMMERCE OS — MASTER PROMPT FOR CODE AGENTS

**Version:** 2.0 (BrainAgent-Integrated)  
**For:** Claude Code, Kiro, Antygravity, or equivalent AI coding agents  
**Status:** Ready to Execute  
**Est. Build Time:** 19 weeks (Release 1 MVP)

---

## YOUR MISSION

Build **Creative Commerce OS**—a full-stack platform that combines:

1. **100% Fermat Feature Parity** (sketch-to-render, variations, try-on, custom styles, asset library)
2. **BrainAgent Intelligence Layer** (multi-agent decision system with 5 specialized agents)
3. **Commercial Optimization** (collection simulator, assortment optimizer, pricing strategies)
4. **Learning Loop** (predicted-vs-actual tracking, continuous model improvement)

**Success Criteria:** 5+ production brands by Month 4, NPS ≥35, <5% churn.

---

## PART 1: READ THESE FIRST (Source of Truth)

In this order:

1. **MASTER_SPEC_WITH_BRAINAGENT.md** (2 hours)
   - Full product vision + architecture
   - BrainAgent system design (Part 1)
   - Feature matrix: Fermat vs. Ours
   - Technical architecture overview

2. **01_requirements.md** (1 hour)
   - Functional requirements (REQ-F-*)
   - Non-functional requirements (NFR-*)
   - Success criteria
   - Acceptance test scenarios

3. **02_design.md** (1.5 hours)
   - System architecture diagram
   - Component architecture (frontend + backend)
   - API endpoint specs (detailed)
   - Database schema (logical view)
   - Error handling + auth
   - Performance targets

4. **03_data.md** (1 hour)
   - Complete DDL (PostgreSQL)
   - Databricks Delta Lake schema
   - Data flow & pipelines
   - Feature engineering
   - Backup & disaster recovery

5. **04_tasks.md** (30 min)
   - Granular build tasks (INF-*, BACK-*, FEAT-*, UI-*, TEST-*, DEPLOY-*)
   - Estimates per task
   - Dependencies
   - Deliverables

**Total Reading:** ~5.5 hours. Worth it. Do not skip.

---

## PART 2: TECHNOLOGY STACK (Non-Negotiable)

```
FRONTEND:
├─ React 18 + TypeScript (strict mode)
├─ Next.js or plain React + Vite (your choice, but Vite is faster)
├─ TailwindCSS 3.x
├─ shadcn/ui (component library)
├─ Konva.js (sketch canvas)
├─ Three.js (WebGL viewer for try-on)
├─ Zustand (lightweight state management)
├─ React Query / SWR (data fetching + caching)
├─ Axios (HTTP client)
└─ Vitest / Jest (unit tests)

BACKEND:
├─ FastAPI (Python 3.11+)
├─ SQLAlchemy 2.x (ORM)
├─ Pydantic v2 (data validation)
├─ PostgreSQL 15.x (primary DB)
├─ psycopg2-binary (PostgreSQL driver)
├─ Redis 7.x (cache layer)
├─ Redis Queue (RQ) OR Celery (async job worker)
├─ RabbitMQ (message broker, optional if using Redis Queue)
├─ httpx (async HTTP client for external APIs)
├─ python-jose + passlib (JWT auth)
├─ pytest (backend tests)
└─ alembic (database migrations)

AI/ML MODELS:
├─ Diffusers (Hugging Face, Stable Diffusion)
├─ ControlNet (for layout guidance in renders)
├─ CLIP (OpenAI CLIP for embeddings)
├─ Transformers (for LLM inference)
├─ LightGBM (for scoring models)
├─ scikit-learn (preprocessing, utilities)
├─ PyTorch 2.x (base for all models)
└─ NumPy, SciPy (numerical computing)

DATA & ANALYTICS:
├─ Qdrant (vector search, semantic similarity)
├─ Databricks SQL Analytics (historical data)
├─ Delta Lake (via Databricks)
├─ MLflow (experiment tracking, model registry)
├─ DuckDB (optional, for local analytics)
└─ Pandas (data manipulation)

INFRASTRUCTURE:
├─ Docker (containerization)
├─ Kubernetes (EKS on AWS)
├─ Terraform (IaC)
├─ AWS S3 (object storage)
├─ AWS RDS (PostgreSQL managed)
├─ AWS ElastiCache (Redis managed)
├─ AWS ECR (container registry)
├─ AWS ALB (load balancer)
├─ AWS DataDog (monitoring)
└─ GitHub Actions (CI/CD)

OPTIONAL (For Future Integrations):
├─ Anthropic API (Claude for LLM narrative generation)
├─ Fermat API client (fallback for renders)
└─ Shopify API (if e-commerce sync needed)
```

**Do Not Deviate.** These choices are lock-in decisions.

---

## PART 3: BRAINAGENT ARCHITECTURE (The Core Intelligence)

### 3.1 What is BrainAgent?

BrainAgent is a **multi-agent reasoning system** embedded in your backend that orchestrates 6 specialized agents to make intelligent decisions about designs.

```
BrainAgent
├─ Concept Scoring Agent (CLIP + texture analysis) → creative_score
├─ Commercial Analysis Agent (LightGBM model) → commercial_score
├─ Brand Guardian Agent (rules + embeddings) → brand_fit_score
├─ Assortment Strategist Agent (optimizer) → recommended mix
├─ Risk Assessment Agent (causal inference) → risk_score
└─ Learning Agent (post-launch) → model recalibration
```

### 3.2 Implementation Pattern

Each agent follows this structure:

```python
class ConceptScoringAgent:
    """Measures originality + visual coherence."""
    
    async def evaluate(self, design: Design) -> ScoreResult:
        # 1. Extract features from design (embedding, texture)
        embedding = await clip_model.embed(design.render_url)
        texture_var = extract_texture_variance(design.render_url)
        
        # 2. Compare against historical designs
        historical = await vector_db.search(embedding, k=10)
        originality = 1 - mean(cosine_similarity(...))
        
        # 3. Composite score
        creative_score = (0.5 * originality + 
                         0.35 * coherence + 
                         0.15 * complexity) * 100
        
        # 4. Return result
        return ScoreResult(
            score=creative_score,
            breakdown={...},
            confidence=0.78,
            model_version="v1.0"
        )
```

### 3.3 Agent Dispatch in API

When `/api/v1/designs/{id}/score` is called:

```python
@app.post("/api/v1/designs/{design_id}/score")
async def score_design(design_id: UUID, request: ScoreRequest):
    design = await db.get_design(design_id)
    
    # Dispatch to agents in parallel
    tasks = [
        creative_agent.evaluate(design),
        commercial_agent.evaluate(design),
        brand_agent.evaluate(design),
        risk_agent.evaluate(design),
        marketability_agent.evaluate(design),
    ]
    
    results = await asyncio.gather(*tasks)
    
    # Aggregate scores
    scores = DesignScores(
        creative_score=results[0].score,
        commercial_score=results[1].score,
        brand_fit_score=results[2].score,
        risk_score=results[4].score,
        marketability_score=results[3].score,
        composite_score=weighted_average(results)
    )
    
    # Generate recommendation
    recommendation = recommendation_engine.decide(scores)
    
    # Return to frontend
    return {
        "scores": scores,
        "recommendation": recommendation
    }
```

### 3.4 Agents You Must Implement

**AGENT 1: Concept Scoring Agent** (Score: creative_score)
- Input: Design render URL + attributes
- Process:
  - Load CLIP model, embed design
  - Search Qdrant for top-10 historical designs
  - Calculate originality = 1 - mean(similarity)
  - Extract texture variance from image
  - Composite: 0.5*orig + 0.35*coherence + 0.15*complexity
- Output: creative_score (0-100) + breakdown
- File: `backend/app/agents/concept_scoring.py`

**AGENT 2: Commercial Analysis Agent** (Score: commercial_score)
- Input: Design attributes (category, silhoueta, color, price, occasion)
- Process:
  - Query historical_skus (Databricks) for analogs
  - Extract features: trend_signal, seasonality_fit, color_pref, silhoueta_demand
  - Load LightGBM model
  - Run: commercial_score = model.predict(features)
- Output: commercial_score (0-100) + trend factors
- File: `backend/app/agents/commercial_analysis.py`

**AGENT 3: Brand Guardian Agent** (Score: brand_fit_score)
- Input: Design + brand_id (to load custom style)
- Process:
  - Load custom style embedding from database
  - Calculate cosine_similarity(design_emb, brand_emb)
  - Check brand rules (allowed colors, silhouetas)
  - Assess positioning fit (premium vs casual)
  - Composite: 0.4*similarity + 0.3*colors + 0.2*positioning + 0.1*rules
- Output: brand_fit_score (0-100) + compliance flags
- File: `backend/app/agents/brand_guardian.py`

**AGENT 4: Risk Assessment Agent** (Score: risk_score, lower=better)
- Input: Design + collection context
- Process:
  - Estimate return_risk (DiD on material type)
  - Estimate markdown_risk (RDD on seasonality)
  - Estimate cannibalization (similarity to other designs in collection)
  - Estimate complexity_risk (production difficulty)
  - Composite: 0.4*return + 0.35*markdown + 0.15*cannib + 0.1*complexity
- Output: risk_score (0-100, lower better) + risk breakdown
- File: `backend/app/agents/risk_assessment.py`

**AGENT 5: Assortment Strategist Agent** (Recommends mix)
- Input: Design scores + constraints (max SKUs, margin target, novelty ratio)
- Process:
  - Call linear programming optimizer
  - Rank designs by composite_score
  - Apply constraints (margin, count, diversity)
  - Output top-3 scenarios (conservative, base, aggressive)
- Output: Recommended collection mix + trade-off analysis
- File: `backend/app/agents/assortment_strategist.py`

**AGENT 6: Learning Agent** (Post-launch feedback)
- Input: Actual sales data (units_sold, returns, markdowns)
- Process:
  - Compare predicted_score vs actual_sell_through
  - Calculate MAPE (Mean Absolute Percentage Error)
  - Segment errors by category, silhoueta, designer
  - Trigger model retraining if needed
  - Update confidence via Thompson sampling
- Output: Recalibrated models + learning signals
- File: `backend/app/agents/learning_agent.py`

---

## PART 4: FRONTEND SURFACES (Required)

Build these 5 screens. They are non-negotiable.

### Screen 1: Design Studio
- Sketch upload (drag-drop or file picker)
- Real-time preview of uploaded sketch
- Render button (async job, show progress)
- Render preview (large)
- Variations panel (color, material, print)
- Custom prompt input
- Try-on button (opens modal)
- Design attributes panel (readonly after generation)

### Screen 2: Design Detail
- Large render image
- All 5 scores (creative, commercial, brand fit, risk, marketability) as colored bars
- Composite score (larger, highlighted)
- Recommendation box (type + depth + confidence)
- Strengths section (bulleted)
- Alerts section (warnings)
- Next action (emphasized)
- Score breakdown (expandable)
- Lineage / version history
- Related designs (semantic search)

### Screen 3: Collection Board
- Grid of all designs for a collection
- Filter sidebar (status, category, score range, date)
- Search box (hybrid keyword + semantic)
- Design cards show:
  - Render thumbnail
  - Status badge
  - Composite score (colored chip)
  - Designer name
  - Created date
- Click card → Detail screen
- Bulk actions (select multiple designs)

### Screen 4: Scenario Simulator
- Input constraints:
  - Total SKU target (slider)
  - Target margin % (input)
  - Target hit rate % (input)
  - Novelty ratio (slider)
  - Channel allocation (multiselect)
- Run optimizer button
- Output: 3 scenarios (conservative, base, aggressive)
  - For each: projected revenue, margin, hit rate, markdown risk
  - Mix composition (hero/core/test/editorial count)
  - Trade-off visualization (revenue vs. margin vs. hit rate)

### Screen 5: Admin Console
- User management (add/remove users, assign roles)
- Model governance (view active models, versions)
- Tenant settings (brand metadata, guidelines)
- Usage analytics (designs created, renders generated, score calculations)
- Custom tools (display created no-code workflows)
- Batch jobs (monitor status)
- API keys (generate, revoke)

---

## PART 5: API ENDPOINTS (Implement These Exactly)

### Design Management
```
POST   /api/v1/designs/upload
GET    /api/v1/designs/{design_id}
GET    /api/v1/designs?brand_id=...&status=...&limit=20
PATCH  /api/v1/designs/{design_id}
DELETE /api/v1/designs/{design_id}
```

### Rendering & Variations
```
POST   /api/v1/designs/{design_id}/render
GET    /api/v1/jobs/{job_id}

POST   /api/v1/designs/{design_id}/variations/color_swap
POST   /api/v1/designs/{design_id}/variations/material_swap
POST   /api/v1/designs/{design_id}/variations/apply_print
POST   /api/v1/designs/{design_id}/variations/batch
```

### Try-On
```
POST   /api/v1/designs/{design_id}/tryons
GET    /api/v1/jobs/{job_id}
```

### Scoring & Recommendations
```
POST   /api/v1/designs/{design_id}/score
GET    /api/v1/designs/{design_id}/scores
GET    /api/v1/designs/{design_id}/recommendations
```

### Asset Library
```
GET    /api/v1/assets/search?q=...
GET    /api/v1/assets/compare?design_ids=...
GET    /api/v1/designs/{design_id}/export
```

### Custom Styles
```
POST   /api/v1/custom_styles
GET    /api/v1/custom_styles/{style_id}
POST   /api/v1/custom_styles/{style_id}/activate
```

### Collections & Scenarios
```
POST   /api/v1/collections
POST   /api/v1/collections/{collection_id}/simulate
GET    /api/v1/collections/{collection_id}/scenarios
```

### Admin
```
GET    /api/v1/admin/users
POST   /api/v1/admin/users
GET    /api/v1/admin/settings
PATCH  /api/v1/admin/settings
```

---

## PART 6: DATABASE (Initialize Immediately)

### Migration 1: Core Tables
```sql
CREATE TABLE brands (brand_id UUID, brand_name, slug, created_at)
CREATE TABLE users (user_id UUID, brand_id, email, role, created_at)
CREATE TABLE designs (design_id UUID, brand_id, sketch_url, render_url, status)
CREATE TABLE design_attributes (design_id UUID, silhoueta, color, ...)
CREATE TABLE design_scores (design_id UUID, creative_score, commercial_score, ...)
CREATE TABLE design_recommendations (design_id UUID, recommendation_type, rationale, ...)
-- (See 03_data.md for full DDL)
```

### Migration 2: Indexes
```sql
CREATE INDEX idx_designs_brand_status ON designs(brand_id, status)
CREATE INDEX idx_design_scores_design_id ON design_scores(design_id)
-- (See 03_data.md)
```

### Migration 3: Seed Data
```
brands:
  - ASOS (id: b_asos)
  - Tendam / S.Oliver (id: b_tendam)
  - Test brand (id: b_test)

users:
  - demo_designer@example.com (brand: b_test, role: designer)
  - demo_pm@example.com (brand: b_test, role: product_manager)
  - demo_admin@example.com (brand: b_test, role: admin)
```

---

## PART 7: BUILD SEQUENCE (Follow Exactly)

### PHASE 1: Infrastructure (Week 1-2)
- [ ] INF-001: AWS VPC + security groups
- [ ] INF-002: RDS PostgreSQL
- [ ] INF-003: Redis ElastiCache
- [ ] INF-004: S3 buckets + CloudFront
- [ ] INF-005: EKS Kubernetes cluster

### PHASE 2: Backend Foundation (Week 3-4)
- [ ] BACK-001: FastAPI scaffold
- [ ] BACK-002: SQLAlchemy models + migrations
- [ ] BACK-003: JWT auth + RBAC
- [ ] BACK-004: Error handling + logging

### PHASE 3: Parity Features (Week 5-10)
- [ ] FEAT-101: Sketch upload
- [ ] FEAT-102: Render generation (GPU workers)
- [ ] FEAT-103: Variations (color, material, print)
- [ ] FEAT-104: Try-on virtual
- [ ] FEAT-105: Flat drawing

### PHASE 4: Asset Library (Week 11-13)
- [ ] FEAT-201: Asset library + search
- [ ] FEAT-202: Custom styles (LoRA training)

### PHASE 5: Intelligence Layer (Week 11-16, parallel)
- [ ] FEAT-301: 5-score calculation (all agents)
- [ ] FEAT-302: Recommendations engine

### PHASE 6: Frontend (Week 6-16, parallel)
- [ ] UI-001: React scaffold
- [ ] UI-002: Sketch editor
- [ ] UI-003: Render preview
- [ ] UI-004: Try-on viewer
- [ ] UI-005: Score card
- [ ] UI-006: Asset library

### PHASE 7: Testing (Week 17-18)
- [ ] TEST-001: Unit tests
- [ ] TEST-002: Integration tests
- [ ] TEST-003: Load tests
- [ ] TEST-004: Security audit

### PHASE 8: Deployment (Week 19)
- [ ] DEPLOY-001: Production deployment
- [ ] DEPLOY-002: User training
- [ ] DEPLOY-003: Go-live

---

## PART 8: CODING STANDARDS

### TypeScript Frontend
```typescript
// Strict mode required
"strict": true

// File structure
src/
├─ components/
│  ├─ Studio.tsx
│  ├─ DesignDetail.tsx
│  ├─ ScoreCard.tsx
│  └─ ...
├─ pages/
├─ hooks/
│  ├─ useDesign.ts
│  ├─ useScores.ts
│  └─ useRender.ts
├─ types/
│  ├─ design.ts
│  ├─ score.ts
│  └─ ...
├─ services/
│  └─ api.ts
├─ utils/
└─ __tests__/
```

### Python Backend
```python
# File structure
app/
├─ main.py (FastAPI app)
├─ api/
│  ├─ designs.py
│  ├─ scores.py
│  └─ ...
├─ models/
│  ├─ design.py
│  ├─ score.py
│  └─ ...
├─ services/
│  ├─ design_service.py
│  ├─ score_service.py
│  └─ ...
├─ agents/
│  ├─ concept_scoring.py
│  ├─ commercial_analysis.py
│  ├─ brand_guardian.py
│  ├─ risk_assessment.py
│  ├─ assortment_strategist.py
│  └─ learning_agent.py
├─ database.py
├─ config.py
└─ __tests__/
```

---

## PART 9: TESTING STRATEGY

### Unit Tests (80%+ coverage)
- Models (validation, relationships)
- Services (business logic)
- Utils (helper functions)
- Agents (with mock data)

### Integration Tests
- API endpoints (happy path + error cases)
- Database operations (migrations, data persistence)
- Auth flows (login, refresh, logout)
- Async jobs (render, scoring)

### Load Tests
- 50 concurrent users
- 100 req/sec
- Measure p50, p95, p99 latency
- Measure error rate

---

## PART 10: DEPLOYMENT & MONITORING

### Docker
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0"]
```

### Kubernetes
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: creative-commerce-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: api
  template:
    spec:
      containers:
      - name: api
        image: ecr.../creative-commerce-api:latest
        ports:
        - containerPort: 8000
        resources:
          requests:
            memory: "2Gi"
            cpu: "1"
          limits:
            memory: "4Gi"
            cpu: "2"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
```

### Monitoring (DataDog)
- API latency (p50, p95, p99)
- Error rate (% 5xx)
- GPU utilization (% busy)
- Database connections (active)
- Queue depth (render jobs waiting)
- Cache hit rate (Redis)

---

## PART 11: DELIVERABLES CHECKLIST

### Code Repository
- [ ] `/apps/web` (React frontend)
- [ ] `/apps/api` (FastAPI backend)
- [ ] `/packages/shared` (shared types)
- [ ] `/infrastructure` (Terraform, Dockerfile)
- [ ] `/docs` (spec files, architecture diagrams)
- [ ] `.env.example` (environment variables template)
- [ ] `README.md` (how to run locally)
- [ ] `docker-compose.yml` (local dev stack)
- [ ] `.github/workflows` (CI/CD)

### Database
- [ ] PostgreSQL migrations (alembic)
- [ ] Seed data (demo brands, users, designs)
- [ ] Backup scripts
- [ ] Disaster recovery tested

### Tests
- [ ] Unit tests (80%+ coverage)
- [ ] Integration tests (all endpoints)
- [ ] Load tests (report)
- [ ] Security audit (report)

### Documentation
- [ ] API docs (OpenAPI/Swagger)
- [ ] Database schema diagram
- [ ] System architecture diagram
- [ ] Deployment runbook
- [ ] Incident response procedures

### Demo
- [ ] Seed workspace with realistic data
- [ ] User can upload sketch → render → scores in 5 min
- [ ] Collection board shows 10+ designs with scores
- [ ] Scenario simulator produces results
- [ ] Admin console shows metrics

---

## PART 12: SUCCESS METRICS (Release 1)

**HARD GATES:**
- ✅ Render quality ≥90% parity (blind A/B test)
- ✅ Render speed p95 ≤35 seconds
- ✅ Uptime ≥99.5% (over 7-day production test)
- ✅ 5+ brands in production
- ✅ Zero critical security vulnerabilities

**SOFT GATES:**
- ✅ NPS ≥35 (from pilot users)
- ✅ Design time savings ≥40% (measured)
- ✅ <10% feature request backlog
- ✅ Scores correlate with historical outcomes (R² ≥0.55)

---

## PART 13: RESOURCES

### Documentation Files (Read in Order)
1. MASTER_SPEC_WITH_BRAINAGENT.md
2. 01_requirements.md
3. 02_design.md
4. 03_data.md
5. 04_tasks.md

### Architecture Diagrams
- System architecture (in design.md)
- BrainAgent system (in MASTER_SPEC)
- Data flow (in data.md)

### Code Examples
- Sketches in this prompt (see Part 3: Agent Implementation)
- API endpoint specs (in design.md)
- Database schema (in data.md)

### External Resources
- Stable Diffusion: https://huggingface.co/runwayml/stable-diffusion-v1-5
- CLIP: https://openai.com/research/clip
- ControlNet: https://github.com/lllyasviel/ControlNet
- Fermat: https://fermat.app (compare visually)

---

## PART 14: WHEN YOU GET STUCK

1. **Product question?** → Read MASTER_SPEC (Part 1-5)
2. **API question?** → Read design.md (Section 5)
3. **Database question?** → Read data.md (Section 1-2)
4. **Build sequence?** → Read tasks.md (your current milestone)
5. **Agent implementation?** → Read MASTER_SPEC (Part 1, Agent Dispatch section) + tasks.md (FEAT-301, FEAT-302)
6. **Still stuck?** → Re-read Part 3 of this prompt (Agent Implementation Pattern)

---

## FINAL CHECKLIST BEFORE STARTING

- [ ] Read all 5 documentation files (5.5 hours)
- [ ] Understand BrainAgent architecture (Part 1 of MASTER_SPEC)
- [ ] Have AWS account + credentials
- [ ] Have GitHub repo ready
- [ ] Have your tech stack approved (Part 2 of this prompt)
- [ ] Have team roles defined (who builds what)
- [ ] Have go/no-go decision from leadership
- [ ] Have first 5 pilot brands identified

---

## LET'S BUILD THIS.

You have everything you need. The spec is solid. The agents are defined. The deliverables are clear.

**Start with Week 1: Infrastructure (INF-* tasks).**

Don't skip. Don't deviate. Follow the build sequence in tasks.md.

Good luck.

---

**END OF MASTER PROMPT**
