# Creative Commerce OS — Tasks.md

**Version:** 1.0  
**Format:** JIRA-ready task breakdown for agile sprints  
**For:** Claude Code / Kiro / Antygravity Code Agents

---

## SPRINT 0: INFRASTRUCTURE & SETUP (Week 1-2)

### INF-001: AWS Account Setup & VPC Configuration
**Assignee:** DevOps  
**Estimate:** 8h  
**Depends:** None  

```
SUBTASKS:
☐ Create AWS account (or use existing)
☐ Setup VPC (CIDR: 10.0.0.0/16)
  ├─ Public subnets (for ALB)
  ├─ Private subnets (for K8s workers, RDS)
  └─ NAT gateways for outbound traffic
☐ Configure security groups
  ├─ ALB: Inbound 443 (HTTPS), outbound to K8s
  ├─ K8s: Inbound from ALB, outbound to RDS/S3/RabbitMQ
  ├─ RDS: Inbound from K8s only
  └─ ElastiCache: Inbound from K8s only
☐ Setup CloudTrail for audit logging
☐ Enable VPC Flow Logs
☐ Configure AWS Backup service

DELIVERABLE:
└─ VPC diagram + security group rules documented
```

### INF-002: PostgreSQL RDS Setup
**Assignee:** DevOps  
**Estimate:** 6h  
**Depends:** INF-001  

```
SUBTASKS:
☐ Create RDS PostgreSQL instance
  ├─ Version: PostgreSQL 15.x
  ├─ Instance class: db.t3.large (upgradeable)
  ├─ Storage: 100 GB (gp3)
  ├─ Multi-AZ: Enabled (production)
  └─ Backup retention: 7 days
☐ Configure database parameters
  ├─ max_connections: 200
  ├─ log_statement: all (for audit)
  ├─ shared_preload_libraries: pg_stat_statements
  └─ ssl: require
☐ Create master user + application user (separate credentials)
☐ Test connection from local machine + K8s pod
☐ Setup pgAdmin (RDS proxy optional)
☐ Configure automated backups to S3

DELIVERABLE:
└─ PostgreSQL connection string + security group rules
```

### INF-003: Redis ElastiCache Setup
**Assignee:** DevOps  
**Estimate:** 4h  
**Depends:** INF-001  

```
SUBTASKS:
☐ Create Redis cluster (ElastiCache)
  ├─ Engine: Redis 7.0
  ├─ Node type: cache.t3.micro (dev) → cache.r6g.xlarge (prod)
  ├─ Number of nodes: 3 (multi-AZ)
  ├─ Automatic failover: Enabled
  └─ Auth: Redis AUTH token
☐ Configure eviction policy: allkeys-lru
☐ Enable automatic backups
☐ Test connection from K8s pod
☐ Setup Redis Commander for monitoring

DELIVERABLE:
└─ Redis endpoint + AUTH token
```

### INF-004: S3 Bucket Configuration
**Assignee:** DevOps  
**Estimate:** 4h  
**Depends:** INF-001  

```
SUBTASKS:
☐ Create S3 bucket (sketches) + (renders) + (custom-models)
  ├─ Versioning: Enabled
  ├─ Encryption: AES-256 (default)
  ├─ Block public access: All blocked
  └─ Lifecycle rules:
     ├─ sketches: Delete after 90 days
     ├─ renders: Delete after 30 days (cached via CDN)
     └─ custom-models: Keep forever (immutable)
☐ Setup CloudFront distribution
  ├─ Origin: S3 bucket
  ├─ Cache behavior: 24 hours (renders)
  └─ Compression: Gzip
☐ Configure S3 CORS for frontend upload
☐ Setup S3 bucket logging (to separate bucket)
☐ Create IAM role for EC2/K8s pods to access S3

DELIVERABLE:
└─ S3 bucket names + CloudFront domain + IAM ARNs
```

### INF-005: EKS Kubernetes Cluster Setup
**Assignee:** DevOps  
**Estimate:** 12h  
**Depends:** INF-001  

```
SUBTASKS:
☐ Create EKS cluster
  ├─ Kubernetes version: 1.27.x
  ├─ Node groups:
  │  ├─ Web nodes (3x t3.xlarge, ASG: 2-5)
  │  ├─ GPU nodes (2x g4dn.xlarge, ASG: 1-3)
  │  └─ Worker nodes (3x t3.large, ASG: 3-10)
  ├─ Networking: VPC + private subnets
  ├─ Service account: IRSA enabled
  └─ Cluster logging: All enabled
☐ Install cluster addons
  ├─ VPC CNI plugin
  ├─ CoreDNS
  ├─ Kube-proxy
  └─ EBS CSI driver (for persistent volumes)
☐ Install EBS storage class
  ├─ gp3: Default storage class
  ├─ io2: For high-performance (optional)
  └─ Snapshot schedule: Daily at 3am
☐ Setup kubectl access
  ├─ Configure kubeconfig
  ├─ Test cluster connectivity
  └─ Create namespaces (default, monitoring, gpu-workers)
☐ Install Prometheus + Grafana for monitoring
☐ Setup CloudWatch Container Insights
☐ Configure cluster autoscaler
☐ Setup pod security policies (restricted)

DELIVERABLE:
└─ EKS cluster endpoint + kubeconfig + monitoring dashboards
```

---

## SPRINT 1: BACKEND FOUNDATION (Week 3-4)

### BACK-001: FastAPI Project Scaffold
**Assignee:** Backend Lead  
**Estimate:** 6h  
**Depends:** None  

```
SUBTASKS:
☐ Create FastAPI project structure
  ├─ app/
  │  ├─ main.py (FastAPI app creation)
  │  ├─ api/
  │  │  ├─ __init__.py
  │  │  ├─ designs.py (design endpoints)
  │  │  ├─ render.py (render endpoints)
  │  │  ├─ scoring.py (scoring endpoints)
  │  │  ├─ assets.py (asset library)
  │  │  └─ health.py (health check)
  │  ├─ models/
  │  │  ├─ design.py (Pydantic models)
  │  │  ├─ score.py
  │  │  └─ user.py
  │  ├─ services/
  │  │  ├─ design_service.py
  │  │  ├─ render_service.py
  │  │  └─ scoring_service.py
  │  ├─ middleware/
  │  │  ├─ auth.py (JWT validation)
  │  │  ├─ error_handler.py (global exception handling)
  │  │  └─ logging.py (structured logging)
  │  ├─ config.py (environment config)
  │  └─ database.py (SQLAlchemy setup)
  ├─ tests/
  │  ├─ __init__.py
  │  ├─ test_designs.py
  │  └─ conftest.py (pytest fixtures)
  ├─ requirements.txt
  ├─ Dockerfile
  ├─ docker-compose.yml (local dev)
  └─ .env.example
☐ Install dependencies
  ├─ FastAPI, uvicorn
  ├─ SQLAlchemy, psycopg2 (PostgreSQL driver)
  ├─ pydantic (data validation)
  ├─ redis
  ├─ celery, flower (task monitoring)
  └─ python-dotenv (config management)
☐ Configure logging (JSON structured logs)
☐ Setup CORS middleware

DELIVERABLE:
└─ Git repo with working scaffold + docker-compose
```

### BACK-002: Database Models (SQLAlchemy)
**Assignee:** Backend  
**Estimate:** 10h  
**Depends:** BACK-001, INF-002  

```
SUBTASKS:
☐ Implement SQLAlchemy models
  ├─ Brand, User (foundational)
  ├─ Design, DesignAttributes, DesignVariation
  ├─ DesignScore, DesignRecommendation
  ├─ BrandCustomStyle
  ├─ Collection, CollectionDesign
  ├─ AuditLog
  └─ (See data.md for full schema)
☐ Add relationships (foreign keys, cascades)
☐ Implement validation (Column constraints)
☐ Create migrations (alembic)
  ├─ Initial schema
  ├─ Indexes
  └─ Seed data (test brands/users)
☐ Test models in local PostgreSQL
☐ Document model relationships (diagram)

DELIVERABLE:
└─ Migration files + model documentation
```

### BACK-003: Authentication & Authorization
**Assignee:** Backend  
**Estimate:** 8h  
**Depends:** BACK-002  

```
SUBTASKS:
☐ Implement JWT auth
  ├─ Create /auth/login endpoint
  │  └─ Input: {email, password} → Output: {access_token, refresh_token}
  ├─ Verify password (bcrypt hashing)
  ├─ Generate JWT (PyJWT library)
  │  └─ Claims: {sub: user_id, brand_id, role, exp}
  └─ Token expiry: access=1h, refresh=30 days
☐ Implement auth middleware
  ├─ @auth_required decorator
  │  └─ Extract token from Authorization header
  │  └─ Validate signature + expiry
  │  └─ Load user from DB
  └─ Attach user to request context
☐ Implement RBAC (role-based access control)
  ├─ @role_required("admin") decorator
  └─ Check user.role before allowing endpoint access
☐ Implement brand scoping
  ├─ @brand_scoped decorator
  └─ Ensure user only accesses own brand's data
☐ Add refresh token endpoint
☐ Add logout endpoint (revoke token)
☐ Write unit tests (auth flows)

DELIVERABLE:
└─ Auth endpoints + middleware + tests
```

### BACK-004: Error Handling & Logging
**Assignee:** Backend  
**Estimate:** 6h  
**Depends:** BACK-001  

```
SUBTASKS:
☐ Global exception handler
  ├─ Catch all unhandled exceptions
  ├─ Log to JSON (include request ID)
  ├─ Return standardized error response
  └─ (See design.md for error response format)
☐ Implement structured logging
  ├─ Use Python logging module
  ├─ Output JSON format
  ├─ Include request_id (for tracing)
  ├─ Include user_id (for audit)
  └─ Send to CloudWatch
☐ Create custom exception classes
  ├─ DesignNotFoundError (404)
  ├─ UnauthorizedError (401)
  ├─ ValidationError (400)
  └─ etc.
☐ Add request ID middleware
  ├─ Generate UUID per request
  ├─ Include in all logs
  └─ Return in response header
☐ Configure log levels
  ├─ DEBUG (local dev only)
  ├─ INFO (normal operation)
  └─ ERROR (failures, alerts)

DELIVERABLE:
└─ Error handling + logging middleware + tests
```

---

## SPRINT 2-3: DESIGN CREATION FEATURES (Week 5-10)

### FEAT-101: Sketch Upload Endpoint
**Assignee:** Backend  
**Estimate:** 8h  
**Depends:** BACK-004  

```
TASKS:
☐ Create POST /api/v1/designs/upload endpoint
☐ Validate image (size <20MB, format JPG/PNG)
☐ Resize to 512x512 (preserve aspect ratio)
☐ Store in S3 (sketches/{brand_id}/{design_id}/{ts}.jpg)
☐ Create design record in PostgreSQL
  ├─ design_id = UUID
  ├─ status = "sketch"
  ├─ sketch_url = S3 path
  └─ created_at = now
☐ Return design_id + sketch_url
☐ Write integration tests
☐ Load test (50 concurrent uploads)

DELIVERABLE:
└─ Sketch upload endpoint + tests
```

### FEAT-102: Render Generation Pipeline
**Assignee:** Backend + ML  
**Estimate:** 40h  
**Depends:** BACK-001, INF-005  

```
TASKS:
☐ Setup Celery worker infrastructure
  ├─ RabbitMQ queue (render_queue)
  ├─ Worker config (concurrency=3 for GPU)
  ├─ Task retry logic (exponential backoff)
  └─ Circuit breaker for Fermat API fallback
☐ Implement render_task Celery task
  ├─ Load sketch from S3
  ├─ Generate Canny edge map
  ├─ Load Stable Diffusion + ControlNet models
  ├─ Run inference (25 steps, guidance=7.5)
  ├─ Save render to S3
  ├─ Update design.render_url in PostgreSQL
  └─ Change status to "render_generated"
☐ Implement POST /api/v1/designs/{id}/render endpoint
  ├─ Accept prompt (optional)
  ├─ Validate design status (must be "sketch")
  ├─ Enqueue render_task
  ├─ Return job_id + polling endpoint
  └─ Cache result in Redis (24h TTL)
☐ Implement GET /api/v1/jobs/{job_id} polling endpoint
  ├─ Return status: queued|processing|completed|failed
  ├─ Return progress % (if processing)
  ├─ Return result (if completed)
  └─ Return error (if failed)
☐ Implement fallback to Fermat API
  ├─ If own model fails, call Fermat API
  ├─ Circuit breaker pattern (fail fast)
  └─ Log all Fermat API calls
☐ GPU resource management
  ├─ Load model once at worker startup
  ├─ Keep in GPU memory across tasks
  ├─ Implement batch inference (if possible)
  └─ Monitor GPU utilization
☐ Write tests
  ├─ Unit: Celery task
  ├─ Integration: End-to-end with mock GPU
  └─ Load: 10 concurrent render requests

DELIVERABLE:
└─ Render service + Celery workers + tests
```

### FEAT-103: Color & Material Variations
**Assignee:** Backend + ML  
**Estimate:** 24h  
**Depends:** FEAT-102  

```
TASKS:
☐ Implement color_swap_task Celery task
  ├─ Load render from S3
  ├─ Load diffusion model
  ├─ Apply color inpainting (targeted diffusion)
  ├─ Save variation to S3
  ├─ Insert design_variation row
  └─ Return variation_url
☐ Implement material_swap_task
  ├─ Load texture library (S3 textures/{material}.png)
  ├─ Semantic segmentation (identify garment regions)
  ├─ Apply texture mapping / overlay
  ├─ Save variation to S3
  └─ Insert design_variation row
☐ Implement print_placement_task
  ├─ Accept print image + placement zone
  ├─ UV mapping (place print on garment)
  ├─ Inpainting with print
  ├─ Save variation
  └─ Insert design_variation row
☐ Create POST endpoints
  ├─ /api/v1/designs/{id}/variations/color_swap
  ├─ /api/v1/designs/{id}/variations/material_swap
  ├─ /api/v1/designs/{id}/variations/apply_print
  └─ /api/v1/designs/{id}/variations/batch (all at once)
☐ Cache variations in Redis (2h TTL)
☐ Tests + load tests (batch of 10)

DELIVERABLE:
└─ Variation service + endpoints + tests
```

### FEAT-104: Virtual Try-On
**Assignee:** Backend + ML  
**Estimate:** 32h  
**Depends:** FEAT-102  

```
TASKS:
☐ Setup virtual models
  ├─ Download 6 pre-trained models (Clara, etc)
  ├─ Store in S3 (models/clara_v1.onnx, etc)
  ├─ Load models into GPU memory (on demand)
  └─ Cache model weights
☐ Implement tryon_task Celery task
  ├─ Accept design_id + model_id + pose + background
  ├─ Load design render
  ├─ Load virtual model
  ├─ Pose estimation (map pose to model)
  ├─ Inpaint design onto model
  ├─ Apply background (composition)
  ├─ Save high-res output (2048x2048)
  ├─ Insert design_variation row (type='tryon')
  └─ Return tryon_url
☐ Create POST /api/v1/designs/{id}/tryons endpoint
  ├─ Parameters: models[], poses[], backgrounds[]
  ├─ Enqueue batch tasks (all combinations)
  ├─ Return job_id
☐ Implement batch processing
  ├─ Generate 18 combinations (3 models × 2 poses × 3 bgs)
  ├─ Parallel execution on GPU workers
  ├─ Estimated time: 2-3 minutes
☐ Tests + load tests

DELIVERABLE:
└─ Try-on service + endpoints + tests
```

### FEAT-105: Flat Drawing Generation
**Assignee:** Backend + ML  
**Estimate:** 16h  
**Depends:** FEAT-102  

```
TASKS:
☐ Implement flat_drawing_task Celery task
  ├─ Load design render from S3
  ├─ Semantic segmentation (identify garment)
  ├─ Orthographic projection (convert to 2D overhead)
  ├─ Detect garment type (dress, top, bottom, etc)
  ├─ Apply template (measurement points per type)
  ├─ Generate SVG (vector format)
  ├─ Export SVG, PDF, PNG
  ├─ Save to S3
  └─ Update design.flat_drawing_url
☐ Create POST /api/v1/designs/{id}/generate_flat endpoint
☐ Test with various garment types
☐ Manual review process (fallback if auto fails)

DELIVERABLE:
└─ Flat drawing service + endpoint + tests
```

---

## SPRINT 4: ASSET LIBRARY & SCORING (Week 11-16)

### FEAT-201: Asset Library with Versioning
**Assignee:** Backend  
**Estimate:** 12h  
**Depends:** INF-003  

```
TASKS:
☐ Implement GET /api/v1/designs?filters... endpoint
  ├─ Filters: brand_id, status, category, created_after
  ├─ Pagination: limit, offset
  ├─ Sort: by date, relevance
  └─ Return design objects with metadata
☐ Implement version comparison
  ├─ GET /api/v1/designs/{id}/versions
  ├─ Show all render versions, variations
  ├─ Side-by-side visual diff
☐ Implement export
  ├─ GET /api/v1/designs/{id}/export
  ├─ Return ZIP with all assets (sketches, renders, variations)
☐ Cache search results in Redis (1h TTL)
☐ Tests

DELIVERABLE:
└─ Asset library endpoints + tests
```

### FEAT-202: Custom Styles (LoRA Training)
**Assignee:** ML Engineer  
**Estimate:** 20h  
**Depends:** BACK-001, INF-005  

```
TASKS:
☐ Implement custom_style_task Celery task
  ├─ Accept training images (≥20)
  ├─ Validate images (format, resolution)
  ├─ Prepare dataset
  ├─ Train LoRA model
  │  ├─ Use kohya_ss LoRA training script
  │  ├─ Base model: Stable Diffusion v1.5
  │  ├─ Training steps: 2000-5000
  │  ├─ Learning rate: 0.0001
  │  └─ Est. time: 45 min - 2 hours
  ├─ Save LoRA weights to S3
  ├─ Generate embedding vector (average of training images)
  ├─ Insert brand_custom_styles row
  ├─ Test generation with custom style
  └─ Return trained style_id
☐ Create POST /api/v1/custom_styles endpoint
  ├─ Upload training images
  ├─ Select style_type (moodboard, object, material, etc)
  ├─ Enqueue training task
  ├─ Return style_id + progress
☐ Implement GET /api/v1/jobs/{job_id} for training progress
☐ Implement POST /api/v1/custom_styles/{id}/activate
  ├─ Activate style for brand
  ├─ Deactivate previous style (only 1 active per brand)
  ├─ Update render pipeline to use custom style
☐ Modify render pipeline
  ├─ Load custom LoRA weights if style is active
  ├─ Merge LoRA weights with base model before inference
  ├─ Use merged model for generation
☐ Tests + load tests

DELIVERABLE:
└─ Custom style service + endpoints + modified render pipeline + tests
```

### FEAT-301: 5-Score Calculation
**Assignee:** ML Engineer  
**Estimate:** 24h  
**Depends:** FEAT-102, INF-003  

```
TASKS:
☐ Implement score_task Celery task
  ├─ Extract visual features (CLIP embeddings)
  ├─ Extract structural features (attributes)
  ├─ Run 5 scoring models in parallel
  │  ├─ creative_score (CLIP similarity + texture)
  │  ├─ commercial_score (LightGBM model)
  │  ├─ brand_fit_score (custom style similarity)
  │  ├─ risk_score (causal inference)
  │  └─ marketability_score (LLM analysis)
  ├─ Calculate composite score
  ├─ Cache in Redis (2h TTL)
  ├─ Insert design_scores row
  └─ Update design status to "scored"
☐ Create POST /api/v1/designs/{id}/score endpoint
  ├─ Optional: force_recalculate flag
  ├─ Enqueue score_task
  ├─ Return job_id
☐ Train LightGBM models
  ├─ Source: Databricks historical_skus table
  ├─ Features: (see data.md)
  ├─ Target: sell_through_rate
  ├─ Validation: 80/20 train/test split
  ├─ Register in MLflow model registry
  └─ Load model weights in score worker
☐ Integrate CLIP embeddings
  ├─ Generate embeddings for all designs
  ├─ Store in PostgreSQL (embedding_visual)
  ├─ Index in Qdrant vector DB
☐ Integrate Claude API
  ├─ Call Claude for marketability analysis
  ├─ Prompt: "Rate this design's marketing potential: {attributes}"
  ├─ Cache narrative response
☐ Tests + accuracy evaluation

DELIVERABLE:
└─ Scoring service + models + embeddings + tests
```

### FEAT-302: Recommendations Card
**Assignee:** Backend + ML  
**Estimate:** 12h  
**Depends:** FEAT-301  

```
TASKS:
☐ Implement recommendation logic
  ├─ Rule engine:
  │  if composite_score ≥ 75 && risk_score ≤ 20 → VOLUME (600-1000)
  │  if composite_score ≥ 75 && risk_score ≤ 40 → CÁPSULA (200-300)
  │  if composite_score ≥ 60 → TEST (50-100)
  │  else → REJECT (0)
  ├─ Generate strengths (based on scores)
  ├─ Generate alerts (based on low scores)
  ├─ Call Claude API for narrative
  └─ Store in design_recommendations table
☐ Create GET /api/v1/designs/{id}/recommendations endpoint
☐ Cache recommendations in Redis (2h TTL)
☐ Frontend: Display recommendation card
  ├─ Show recommendation type + depth
  ├─ Display strengths/alerts
  ├─ Expandable narrative
☐ Tests

DELIVERABLE:
└─ Recommendation engine + endpoint + frontend + tests
```

---

## SPRINT 5: FRONTEND DEVELOPMENT (Weeks 6-16, Parallel)

### UI-001: React Project Setup
**Assignee:** Frontend Lead  
**Estimate:** 4h  
**Depends:** None  

```
TASKS:
☐ Create React + TypeScript project
  ├─ Use create-react-app or Vite
  ├─ Install dependencies
  │  ├─ React 18, React Router
  │  ├─ TailwindCSS, shadcn/ui
  │  ├─ Konva.js (sketch editor)
  │  ├─ Three.js (3D viewer)
  │  ├─ Axios (HTTP client)
  │  └─ Zustand (state management)
  ├─ Setup TypeScript configuration
  ├─ Configure ESLint + Prettier
  └─ Setup GitHub Actions (CI/CD)
☐ Create directory structure
  ├─ components/, pages/, hooks/, utils/
  ├─ types/, services/, styles/
  └─ __tests__/
☐ Setup API client
  ├─ Axios instance with auth header
  ├─ Error interceptor
  ├─ Request/response logging
☐ Setup global state (Zustand)
  ├─ User state (user, token, role)
  ├─ Design state (currentDesign, designs[])
  ├─ UI state (loading, modals)
☐ Setup routing
  ├─ Route: / → Dashboard
  ├─ Route: /auth/login → Login
  ├─ Route: /designs/{id} → Detail
  └─ Route: /assets → Library

DELIVERABLE:
└─ React project scaffold + routing + API client
```

### UI-002: Sketch Editor & Canvas
**Assignee:** Frontend  
**Estimate:** 16h  
**Depends:** UI-001  

```
TASKS:
☐ Create SketchCanvas component
  ├─ Use Konva.js for drawing
  ├─ Features:
  │  ├─ Freehand drawing (pencil tool)
  │  ├─ Shape tools (rectangle, circle, line)
  │  ├─ Color picker
  │  ├─ Undo/redo (10-step history)
  │  ├─ Zoom in/out
  │  ├─ Clear canvas
  │  └─ Save as PNG
  ├─ Export PNG to AWS S3
  └─ Return sketch_url
☐ Create upload flow
  ├─ File picker (click or drag-drop)
  ├─ Progress bar (upload progress)
  ├─ Validation (file size, format)
  ├─ Call POST /api/v1/designs/upload
  ├─ Store design_id in state
  └─ Show success message
☐ Responsive design (mobile-friendly)
☐ Tests

DELIVERABLE:
└─ SketchCanvas component + upload flow
```

### UI-003: Render Preview & Gallery
**Assignee:** Frontend  
**Estimate:** 12h  
**Depends:** UI-002  

```
TASKS:
☐ Create RenderPreview component
  ├─ Display render image (large)
  ├─ Show render metadata (time, seed, prompt)
  ├─ "Regenerate" button (new seed)
  ├─ "Download" button (S3 URL)
☐ Create VariationGallery component
  ├─ Grid or carousel of variations
  ├─ Swipeable (mobile)
  ├─ Click to select
  ├─ Download all as ZIP
☐ Create variation controls
  ├─ Color picker + "Generate color variants" button
  ├─ Material dropdown + "Generate material variants" button
  ├─ Print selector + "Apply print" button
  ├─ "Batch all variations" button
☐ Polling logic
  ├─ Poll GET /api/v1/jobs/{job_id} every 1s
  ├─ Show progress bar (if processing)
  ├─ Display result when ready
  ├─ Handle errors gracefully
☐ Tests

DELIVERABLE:
└─ RenderPreview + VariationGallery + controls
```

### UI-004: Try-on Viewer (3D)
**Assignee:** Frontend  
**Estimate:** 16h  
**Depends:** UI-002  

```
TASKS:
☐ Create TryonViewer component
  ├─ Use Three.js for 3D rendering
  ├─ Display virtual model + design
  ├─ Model selector dropdown (6 models)
  ├─ Pose selector (front, back, side)
  ├─ Background selector (white, studio, contextual)
  ├─ "Generate all" button
  └─ Gallery of results (after generation)
☐ Camera controls
  ├─ Rotate model (mouse drag)
  ├─ Zoom (scroll wheel)
  ├─ Pan (right-click drag)
☐ Polling + progress
☐ Responsive design (full-width on desktop, mobile-friendly)
☐ Tests

DELIVERABLE:
└─ TryonViewer component + controls
```

### UI-005: Score Card & Recommendations
**Assignee:** Frontend  
**Estimate:** 12h  
**Depends:** UI-002  

```
TASKS:
☐ Create ScoreCard component
  ├─ Display 5 scores as bars (0-100)
  ├─ Color-coded: Red (bad), Yellow (ok), Green (good)
  ├─ Composite score (larger, prominent)
  ├─ Historical comparison ("Top 15% of your designs")
  └─ Breakdown details (expandable)
☐ Create RecommendationBox component
  ├─ Recommendation type (VOLUME/CÁPSULA/TEST/REJECT) in large text
  ├─ Depth (units suggested)
  ├─ Rationale (1-2 sentences)
  ├─ Strengths section (bullet points)
  ├─ Alerts section (bullet points)
  ├─ Next action (emphasized)
  ├─ Confidence score
  └─ Expandable narrative (full explanation)
☐ Polling logic
  ├─ Poll GET /api/v1/designs/{id}/score
  ├─ Show loading state while calculating
  ├─ Automatically display when ready
☐ Tests

DELIVERABLE:
└─ ScoreCard + RecommendationBox components
```

### UI-006: Asset Library & Search
**Assignee:** Frontend  
**Estimate:** 14h  
**Depends:** UI-001  

```
TASKS:
☐ Create DesignGallery component
  ├─ Grid layout (3-4 columns, responsive)
  ├─ Each card shows:
  │  ├─ Render thumbnail
  │  ├─ Design name/ID
  │  ├─ Status badge (sketch/scored/approved)
  │  ├─ Composite score (colored bar)
  │  └─ Click to open detail
☐ Create SearchBar component
  ├─ Text input (search query)
  ├─ Hybrid search: keyword + semantic (CLIP)
  ├─ Debounce input (300ms)
  ├─ Show results in real-time
☐ Create FilterSidebar component
  ├─ Filters:
  │  ├─ Status (checkbox: sketch, scored, approved)
  │  ├─ Category (dropdown)
  │  ├─ Date range (date picker)
  │  └─ Score range (slider)
  ├─ "Reset filters" button
  └─ Apply filters (URL query params for bookmarkability)
☐ Create DesignDetail page
  ├─ Full render image
  ├─ All attributes (expandable)
  ├─ All scores + breakdown
  ├─ Recommendation card
  ├─ Version history (side-by-side comparison)
  ├─ "Edit" button (back to editor)
  └─ "Delete" button (with confirmation)
☐ Tests

DELIVERABLE:
└─ DesignGallery + SearchBar + FilterSidebar + DesignDetail page
```

---

## SPRINT 6: TESTING & QA (Week 17-18)

### TEST-001: Unit Tests
**Assignee:** QA  
**Estimate:** 20h  
**Depends:** All features  

```
TASKS:
☐ Backend unit tests (pytest)
  ├─ Models (validation, relationships)
  ├─ Services (business logic)
  ├─ Utils (helper functions)
  └─ Target coverage: ≥80%
☐ Frontend unit tests (Jest)
  ├─ Components (props, state)
  ├─ Hooks (custom hooks logic)
  ├─ Utils (helper functions)
  └─ Target coverage: ≥70%
☐ Run locally + CI/CD pipeline
☐ Generate coverage reports
```

### TEST-002: Integration Tests
**Assignee:** QA  
**Estimate:** 24h  
**Depends:** All features  

```
TASKS:
☐ End-to-end test scenarios (Cypress)
  ├─ Sketch upload → render → variations → scores
  ├─ Search + filter designs
  ├─ Custom style training
  ├─ Auth flows (login, logout, refresh)
  └─ Error scenarios
☐ API integration tests (pytest)
  ├─ Endpoint responses
  ├─ Error codes
  ├─ Auth enforcement
  └─ Data persistence
☐ Database migration tests
☐ Run on staging environment
```

### TEST-003: Performance & Load Testing
**Assignee:** DevOps + QA  
**Estimate:** 16h  
**Depends:** All features  

```
TASKS:
☐ Load testing (k6 or Locust)
  ├─ 50 concurrent users
  ├─ 100 RPS (requests per second)
  ├─ Measure latency (p50, p95, p99)
  ├─ Measure error rate
  └─ Test endpoints:
     ├─ GET /designs (list)
     ├─ POST /render (async job)
     ├─ GET /jobs/{id} (polling)
     └─ GET /search (Qdrant)
☐ GPU stress test
  ├─ 5 concurrent render jobs
  ├─ Measure queue depth + latency
  ├─ Monitor GPU utilization
  └─ Test failover to Fermat API
☐ Database connection pooling test
☐ Redis capacity test
☐ Generate performance report
```

### TEST-004: Security Audit
**Assignee:** DevOps + Security  
**Estimate:** 16h  
**Depends:** All features  

```
TASKS:
☐ OWASP Top 10 scan
  ├─ SQL injection (SQLAlchemy prepared statements)
  ├─ XSS (React auto-escapes, Content-Security-Policy)
  ├─ CSRF (CSRF tokens on state-changing operations)
  ├─ Authentication bypass (JWT validation)
  ├─ Authorization bypass (RBAC checks)
  ├─ Data exposure (encryption in transit/at rest)
  └─ etc.
☐ Dependency scanning (npm audit, pip audit)
☐ Container scanning (Snyk)
☐ Infrastructure security review
  ├─ Security groups (allow list principle)
  ├─ IAM roles (least privilege)
  ├─ S3 bucket policies (public access blocked)
  └─ Encryption (TLS 1.3, KMS keys)
☐ Generate security report + remediation plan
```

---

## SPRINT 7: DEPLOYMENT & LAUNCH (Week 19)

### DEPLOY-001: Production Deployment
**Assignee:** DevOps  
**Estimate:** 12h  
**Depends:** All tests pass  

```
TASKS:
☐ Build Docker images (backend + frontend + workers)
☐ Push to ECR
☐ Deploy to EKS (Kubernetes manifests)
  ├─ FastAPI deployment (3 replicas)
  ├─ Celery workers (GPU + CPU)
  ├─ RabbitMQ StatefulSet
  ├─ Nginx Ingress (rate limiting, WAF)
  └─ Horizontal Pod Autoscaler (based on CPU/memory)
☐ Database migrations (alembic)
☐ Seed initial data (brands, users)
☐ Blue-green deployment
  ├─ Deploy to blue (new version)
  ├─ Test health checks
  ├─ Switch ALB to blue
  ├─ Rollback plan (switch back to green)
☐ Monitor for errors (CloudWatch, DataDog)
☐ Smoke tests (automated)
```

### DEPLOY-002: User Training & Documentation
**Assignee:** Product + Support  
**Estimate:** 8h  
**Depends:** DEPLOY-001  

```
TASKS:
☐ Create user documentation
  ├─ Getting started guide (5 min onboarding)
  ├─ Feature tutorials (video + written)
  ├─ FAQ + troubleshooting
  ├─ API documentation (auto-generated OpenAPI)
  └─ FAQ (common issues)
☐ Train customer success team
  ├─ Demo session
  ├─ Onboarding checklist
  ├─ Support procedures
  ├─ Escalation paths
☐ Prepare first customer (pilot brand)
  ├─ Account setup
  ├─ Data seeding
  ├─ 1:1 training call
  └─ Feedback loop
```

### DEPLOY-003: Go-Live
**Assignee:** Product  
**Estimate:** 4h  
**Depends:** DEPLOY-002  

```
TASKS:
☐ Communicate release
  ├─ Release notes (features, known limitations)
  ├─ Email to pilot customers
  ├─ Slack announcement
☐ Monitor live traffic
  ├─ Error rate
  ├─ Latency
  ├─ GPU queue depth
  ├─ Database connections
  └─ Set up on-call rotation
☐ Gather initial feedback (Slack, email)
☐ Bug fixes (hotpatch if critical issues)
```

---

## END OF TASKS.MD
