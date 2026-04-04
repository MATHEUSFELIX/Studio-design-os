# Creative Commerce OS — Data.md

**Version:** 1.0  
**Last Updated:** 2025-04-03  
**For:** Claude Code / Kiro / Antygravity Code Agents

---

## 1. DATABASE SCHEMA (Complete DDL)

### 1.1 Core Tables (PostgreSQL)

```sql
-- ============================================================================
-- FOUNDATIONAL TABLES
-- ============================================================================

CREATE TABLE brands (
  brand_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  brand_name VARCHAR(255) NOT NULL,
  slug VARCHAR(100) UNIQUE NOT NULL,
  positioning VARCHAR(50) CHECK (positioning IN ('premium', 'fast-fashion', 'luxury', 'mid-market')),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE users (
  user_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  brand_id UUID NOT NULL REFERENCES brands(brand_id) ON DELETE CASCADE,
  user_name VARCHAR(255) NOT NULL,
  email VARCHAR(255) UNIQUE NOT NULL,
  role VARCHAR(50) CHECK (role IN ('designer', 'product_manager', 'commercial', 'admin')),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- DESIGN CREATION TABLES
-- ============================================================================

CREATE TABLE designs (
  design_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  brand_id UUID NOT NULL REFERENCES brands(brand_id) ON DELETE CASCADE,
  designer_id UUID NOT NULL REFERENCES users(user_id),
  sketch_url TEXT,
  sketch_upload_date TIMESTAMP,
  render_url TEXT,
  render_generated_at TIMESTAMP,
  flat_drawing_url TEXT,
  status VARCHAR(50) DEFAULT 'sketch' CHECK (status IN 
    ('sketch', 'render_generated', 'scored', 'approved', 'in_production', 'launched', 'archived')),
  metadata JSONB DEFAULT '{}',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_designs_brand_status ON designs(brand_id, status);
CREATE INDEX idx_designs_created_at ON designs(created_at DESC);
CREATE INDEX idx_designs_designer_id ON designs(designer_id);

CREATE TABLE design_attributes (
  design_id UUID NOT NULL REFERENCES designs(design_id) ON DELETE CASCADE,
  silhueta VARCHAR(50),
  comprimento VARCHAR(50),
  decote VARCHAR(50),
  manga VARCHAR(50),
  tecido_primario VARCHAR(50),
  peso_tecido VARCHAR(50),
  textura VARCHAR(50),
  cor_hex VARCHAR(7),
  cor_pantone VARCHAR(20),
  cor_familia VARCHAR(50),
  categoria VARCHAR(50),
  ocasiao JSONB DEFAULT '[]',  -- Array: ["formal", "casual"]
  sazonalidade VARCHAR(50),
  faixa_preco_min NUMERIC(10,2),
  faixa_preco_max NUMERIC(10,2),
  embedding_visual BYTEA,  -- 512 * float32 = 2KB
  embedding_conceitual BYTEA,  -- 768 * float32 = 3KB
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (design_id)
);

CREATE INDEX idx_design_attrs_categoria ON design_attributes(categoria);
CREATE INDEX idx_design_attrs_silhueta ON design_attributes(silhueta);

CREATE TABLE design_variations (
  variation_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  design_id UUID NOT NULL REFERENCES designs(design_id) ON DELETE CASCADE,
  variation_type VARCHAR(50) CHECK (variation_type IN 
    ('color_swap', 'material_swap', 'print', 'tryon', 'flat')),
  variation_render_url TEXT,
  variation_attributes JSONB DEFAULT '{}',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_design_variations_design_id ON design_variations(design_id);

-- ============================================================================
-- SCORING TABLES
-- ============================================================================

CREATE TABLE design_scores (
  design_id UUID NOT NULL REFERENCES designs(design_id) ON DELETE CASCADE,
  calculation_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  creative_score NUMERIC(5,2),
  commercial_score NUMERIC(5,2),
  brand_fit_score NUMERIC(5,2),
  risk_score NUMERIC(5,2),
  marketability_score NUMERIC(5,2),
  composite_score NUMERIC(5,2),
  creative_breakdown JSONB,
  commercial_breakdown JSONB,
  risk_breakdown JSONB,
  model_version VARCHAR(50),
  execution_time_ms INT,
  PRIMARY KEY (design_id, calculation_timestamp)
);

CREATE INDEX idx_design_scores_design_id ON design_scores(design_id);
CREATE INDEX idx_design_scores_composite ON design_scores(composite_score DESC);

CREATE TABLE design_recommendations (
  recommendation_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  design_id UUID NOT NULL REFERENCES designs(design_id) ON DELETE CASCADE,
  generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  recommendation_type VARCHAR(50) CHECK (recommendation_type IN ('VOLUME', 'CÁPSULA', 'TEST', 'REJECT')),
  recommendation_depth INT,
  rationale TEXT,
  strengths JSONB,
  alerts JSONB,
  next_action TEXT,
  narrative TEXT,
  model_version VARCHAR(50),
  confidence_score NUMERIC(5,2),
  UNIQUE(design_id, generated_at)
);

CREATE INDEX idx_design_recommendations_design_id ON design_recommendations(design_id);

CREATE TABLE design_similarities (
  design_id_1 UUID NOT NULL REFERENCES designs(design_id) ON DELETE CASCADE,
  design_id_2 UUID NOT NULL REFERENCES designs(design_id) ON DELETE CASCADE,
  similarity_score NUMERIC(5,4),
  similarity_type VARCHAR(50) CHECK (similarity_type IN ('visual', 'conceptual', 'semantic')),
  cannibalization_index NUMERIC(5,4),
  calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (design_id_1, design_id_2),
  CHECK (design_id_1 < design_id_2)  -- Avoid duplicates
);

-- ============================================================================
-- CUSTOM STYLES TABLE
-- ============================================================================

CREATE TABLE brand_custom_styles (
  style_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  brand_id UUID NOT NULL REFERENCES brands(brand_id) ON DELETE CASCADE,
  style_name VARCHAR(255),
  style_type VARCHAR(50) CHECK (style_type IN 
    ('moodboard', 'object', 'material', 'graphic', 'people')),
  training_images_count INT,
  embedding_vector BYTEA,  -- 512-dim average embedding
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  trained_at TIMESTAMP,
  model_version VARCHAR(50),
  model_weights_s3_path TEXT,
  is_active BOOLEAN DEFAULT FALSE,
  UNIQUE(brand_id, is_active)  -- Only one active style per brand
);

CREATE INDEX idx_custom_styles_brand_id ON brand_custom_styles(brand_id);

-- ============================================================================
-- COLLECTION TABLES
-- ============================================================================

CREATE TABLE collections (
  collection_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  brand_id UUID NOT NULL REFERENCES brands(brand_id) ON DELETE CASCADE,
  collection_name VARCHAR(255),
  collection_season VARCHAR(50),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  status VARCHAR(50) DEFAULT 'planning' CHECK (status IN 
    ('planning', 'approved', 'in_production', 'launched', 'closed')),
  planned_launch_date DATE,
  actual_launch_date DATE,
  num_designs_total INT DEFAULT 0,
  num_designs_approved INT DEFAULT 0,
  num_designs_launched INT DEFAULT 0,
  target_revenue NUMERIC(15,2),
  target_margin_pct NUMERIC(5,2),
  target_hit_rate_pct NUMERIC(5,2),
  actual_revenue NUMERIC(15,2),
  actual_margin_pct NUMERIC(5,2),
  actual_hit_rate_pct NUMERIC(5,2)
);

CREATE INDEX idx_collections_brand_season ON collections(brand_id, collection_season);

CREATE TABLE collection_designs (
  collection_id UUID NOT NULL REFERENCES collections(collection_id) ON DELETE CASCADE,
  design_id UUID NOT NULL REFERENCES designs(design_id) ON DELETE CASCADE,
  depth INT,
  price_point NUMERIC(10,2),
  recommendation_type VARCHAR(50),
  approved_by_user_id UUID REFERENCES users(user_id),
  approved_at TIMESTAMP,
  PRIMARY KEY (collection_id, design_id)
);

-- ============================================================================
-- AUDIT & COMPLIANCE
-- ============================================================================

CREATE TABLE audit_log (
  log_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  table_name VARCHAR(50),
  record_id TEXT,
  action VARCHAR(20) CHECK (action IN ('INSERT', 'UPDATE', 'DELETE')),
  changed_by_user_id UUID REFERENCES users(user_id),
  changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  old_values JSONB,
  new_values JSONB
);

CREATE INDEX idx_audit_log_changed_by ON audit_log(changed_by_user_id, changed_at DESC);
CREATE INDEX idx_audit_log_table ON audit_log(table_name, changed_at DESC);
```

### 1.2 Historical Data Tables (Databricks Delta Lake)

```sql
-- ============================================================================
-- HISTORICAL SKU DATA (for training scoring models)
-- ============================================================================

CREATE TABLE historical_skus (
  sku_id STRING PRIMARY KEY,
  brand_id STRING NOT NULL,
  collection_id STRING,
  sku_name STRING,
  category STRING,
  silhueta STRING,
  cor_hex STRING,
  tecido STRING,
  faixa_preco DECIMAL(10,2),
  units_produced INT,
  units_sold INT,
  units_returned INT,
  units_markdown INT,
  sell_through_rate DECIMAL(5,4),
  return_rate DECIMAL(5,4),
  markdown_rate DECIMAL(5,4),
  revenue DECIMAL(15,2),
  cost_of_goods DECIMAL(15,2),
  margin_pct DECIMAL(5,2),
  season STRING,
  year INT,
  launch_date DATE,
  end_of_life_date DATE,
  embedding_visual ARRAY<FLOAT>,  -- 512-dim
  hit_indicator BOOLEAN,
  created_at TIMESTAMP
);

CREATE TABLE sku_performance_analytics (
  sku_id STRING NOT NULL,
  metric_type STRING,
  metric_date DATE,
  metric_value DECIMAL(15,4),
  metric_unit STRING
);

-- ============================================================================
-- LEARNING LOOP TABLES
-- ============================================================================

CREATE TABLE learning_log (
  log_id STRING PRIMARY KEY,
  collection_id STRING NOT NULL,
  design_id STRING NOT NULL,
  sku_id STRING,
  predicted_composite_score DECIMAL(5,2),
  predicted_sell_through_rate DECIMAL(5,4),
  predicted_revenue DECIMAL(15,2),
  predicted_margin_pct DECIMAL(5,2),
  actual_sell_through_rate DECIMAL(5,4),
  actual_revenue DECIMAL(15,2),
  actual_margin_pct DECIMAL(5,2),
  actual_return_rate DECIMAL(5,4),
  error_sell_through DECIMAL(5,4),
  error_revenue DECIMAL(15,2),
  mape_sell_through DECIMAL(5,2),
  insights STRUCT<
    what_worked: ARRAY<STRING>,
    what_failed: ARRAY<STRING>,
    key_drivers: ARRAY<STRING>,
    pattern_detected: STRING
  >,
  recorded_at TIMESTAMP
);

CREATE TABLE model_accuracy_log (
  model_name STRING,
  evaluation_date DATE,
  metric_type STRING,
  metric_value DECIMAL(10,4),
  sample_size INT,
  filters STRUCT<
    category: ARRAY<STRING>,
    season: ARRAY<STRING>,
    designer: ARRAY<STRING>
  >,
  recorded_at TIMESTAMP
);
```

---

## 2. DATA FLOW & PIPELINE

### 2.1 Design Lifecycle Data Flow

```
┌─ Designer uploads sketch
│  └─ INSERT designs (sketch_url, status='sketch')
│     └─ generate_embedding_visual(sketch) → CALL ML service
│        └─ UPDATE design_attributes (embedding_visual)
│
├─ Render generated
│  └─ UPDATE designs (render_url, status='render_generated')
│     └─ Cache in Redis: designs:{design_id}
│
├─ Variations created
│  └─ INSERT design_variations (per variation)
│     └─ Cache in Redis: variations:{design_id}
│
├─ Scores calculated (async)
│  ├─ INSERT design_scores
│  ├─ INSERT design_recommendations
│  ├─ Cache in Redis: scores:{design_id}
│  └─ UPDATE designs (status='scored')
│
├─ Design approved
│  └─ UPDATE designs (status='approved')
│
└─ Added to collection → launched → closed
   └─ Trigger learning loop ETL job
      └─ INSERT learning_log
      └─ CALL retraining pipelines
```

### 2.2 Data Synchronization (PostgreSQL ↔ Databricks)

```
ETL PIPELINE (Daily, 2am UTC):
├─ EXTRACT historical_skus from ERP/sales system
│  └─ Source: SQL Server / SAP / Shopify API
│  └─ Incremental load: WHERE updated_date > last_run_date
│
├─ TRANSFORM in Spark
│  ├─ Calculate sell_through_rate = units_sold / units_produced
│  ├─ Calculate return_rate = units_returned / units_sold
│  ├─ Calculate markdown_rate = units_markdown / units_sold
│  ├─ Aggregate by category, season, designer
│  └─ Generate features for ML models
│
└─ LOAD into Delta Lake
   └─ Append-only (immutable historical record)
   └─ Partition by year, season
   └─ Optimize table (OPTIMIZE sku_history ZORDER BY brand_id)

ANALYTICS VIEWS (Generated via dbt):
├─ category_performance_by_season
│  └─ SELECT category, season, AVG(sell_through), AVG(margin), COUNT(*) hits
│
├─ designer_accuracy
│  └─ SELECT designer_id, AVG(hit_rate), COUNT(*) designs
│
└─ sku_similarity_groups
   └─ CLUSTER historical_skus BY embedding_visual
```

### 2.3 Cache Invalidation Strategy

```
REDIS CACHE:
├─ designs:{design_id} → Invalidate when PATCH /designs/{id}
├─ scores:{design_id} → Invalidate when scores recalculated
├─ search:* → Invalidate when any design created/updated
├─ custom_style:{style_id} → Never invalidate (model is immutable)
└─ session:{token} → Invalidate on logout
   
INVALIDATION CODE:
def invalidate_design(design_id):
    redis.delete(f"designs:{design_id}")
    redis.delete(f"scores:{design_id}")
    redis.delete(f"render:{design_id}:*")
    redis.delete("search:*")  # Wildcard pattern

CDN (CloudFront):
├─ Invalidate when new render generated
├─ Invalidate when design deleted
└─ Pattern: /renders/{design_id}/*
```

---

## 3. VECTOR STORE (Qdrant) SCHEMA

### 3.1 Collections & Embeddings

```
COLLECTION: design_embeddings (searchable)
├─ Embedding type: CLIP-based (512 dimensions)
├─ Distance metric: Cosine
├─ Points per brand: ~1,000 active designs
│
└─ Point structure:
   {
     "id": "design_abc123",
     "vector": [0.12, -0.45, ..., 0.78],  // 512-dim
     "payload": {
       "design_id": "design_abc123",
       "brand_id": "brand_001",
       "category": "dresses",
       "silhoueta": "A-line",
       "cor_familia": "red",
       "status": "approved",
       "composite_score": 78,
       "created_at": "2025-04-03T10:00:00Z"
     }
   }

QUERY: Find similar designs
POST /qdrant/collections/design_embeddings/points/search
{
  "vector": [...],  // Query embedding
  "limit": 10,
  "with_payload": true,
  "score_threshold": 0.7
}

Response:
{
  "result": [
    {
      "id": "design_xyz",
      "score": 0.92,  // Similarity score
      "payload": {...}
    }
  ]
}
```

---

## 4. FEATURE ENGINEERING FOR ML

### 4.1 Features for Commercial Score Model

```
FEATURE SET (for LightGBM):

Categorical Features:
├─ silhoueta (one-hot: A-line, straight, fitted, oversized, etc)
├─ categoria (one-hot: dresses, tops, bottoms, etc)
├─ cor_familia (one-hot: red, blue, black, neutral, etc)
├─ tecido (one-hot: silk, cotton, wool, etc)
├─ ocasiao (multi-hot: formal, casual, evening, sport)
├─ sazonalidade (one-hot: spring/summer, fall/winter)

Numeric Features:
├─ faixa_preco (average of min + max)
├─ color_complexity (entropy of color distribution)
├─ design_complexity (laplacian variance of render)
├─ brand_return_rate_baseline (from brand metadata)
├─ category_baseline_sell_through (historical average)

Encoded Features:
├─ trend_signal (0-1 from WGSN/Pinterest trends)
├─ seasonality_fit (0-1 based on current month + occasion)
├─ historical_analog_sell_through (from most similar SKU)

Target Variable:
└─ sell_through_rate (0-1, units_sold / units_produced)

FEATURE PREPROCESSING:
├─ Scaling: StandardScaler for numeric features
├─ Encoding: OneHotEncoder for categorical
├─ Handling NaNs: Impute with median/mode
├─ Outlier removal: Remove if sell_through > 2 std
```

### 4.2 Features for Risk Score Model

```
FEATURES (for Causal Inference):

Treatment Variables (what causes risk):
├─ silhoueta (fitted = higher return risk than straight)
├─ tecido (delicate materials = higher return risk)
├─ categoria (basics = lower markdown risk than trend items)
├─ ocasiao (formal = lower markdown risk if in-season)
├─ faixa_preco (price elasticity affects demand)

Control Variables (confounders to adjust for):
├─ brand_id (different brands have different return rates)
├─ season (seasonality is a confound)
├─ year (year-over-year trends)
├─ historical_return_rate (baseline per category)

Outcome Variables:
├─ return_rate (units_returned / units_sold)
├─ markdown_rate (units_markdown / units_produced)
├─ cannibalization (similarity-weighted demand overlap)

CAUSAL MODELS:
├─ DiD (Difference-in-Differences):
│  └─ Estimate return_risk = effect of material type
│     Using: before/after treatment, treated/control groups
│
├─ RDD (Regression Discontinuity):
│  └─ Estimate markdown_risk = effect of being out-of-season
│     Using: discontinuity around season boundary
│
└─ IPW (Inverse Probability Weighting):
   └─ Adjust for confounding variables
      Using: propensity scores
```

---

## 5. DATA QUALITY & VALIDATION

### 5.1 Input Validation Rules

```
DESIGN ATTRIBUTES VALIDATION:
├─ cor_hex: Must match regex ^#[0-9A-F]{6}$
├─ faixa_preco_min: ≥ 50 EUR (min price)
├─ faixa_preco_max: ≥ faixa_preco_min
├─ ocasiao: At least one occasion selected
├─ silhoueta: Value must exist in predefined list
├─ categoria: Value must exist in predefined list
├─ embedding_visual: Shape must be (512,)
├─ embedding_conceitual: Shape must be (768,)

DESIGN CONSTRAINT CHECKS:
├─ Brand rules: Check against brand.metadata.constraints
├─ No duplicate designs: CHECK (SELECT COUNT(*) < 2)
├─ Valid transitions: status changes allowed (e.g., sketch → render, but not render → sketch)

HISTORICAL SKU VALIDATION:
├─ sell_through_rate: 0 ≤ value ≤ 1
├─ return_rate: 0 ≤ value ≤ 1
├─ margin_pct: -50 ≤ value ≤ 100
├─ units_produced ≥ units_sold ≥ units_returned
├─ revenue = units_sold * price_point (must match ±5%)
```

### 5.2 Data Anomaly Detection

```
MONITORING QUERIES:
├─ Unusual sell-through: SELECT * FROM historical_skus 
     WHERE sell_through_rate > 1.5 * (SELECT AVG(...))
├─ Negative returns: SELECT * WHERE units_returned < 0
├─ Duplicate designs: SELECT design_id, COUNT(*) FROM designs 
     GROUP BY brand_id, content_hash HAVING COUNT(*) > 1
├─ Orphaned variations: SELECT * FROM design_variations 
     WHERE design_id NOT IN (SELECT design_id FROM designs)

ALERTING:
├─ If any validation fails: Log + alert + quarantine record
├─ If null count > 5% in any column: Data quality alarm
├─ If model accuracy drops >20% month-over-month: Retrain required
```

---

## 6. BACKUP & DISASTER RECOVERY

### 6.1 Backup Strategy

```
PostgreSQL:
├─ Daily full backup (3am UTC)
├─ Hourly incremental backups
├─ 7-day retention (7 days × 25 backups ≈ 175 GB)
├─ Restore time: ~30 minutes (tested quarterly)
├─ Location: AWS S3 + cross-region replication

S3 (Images):
├─ Versioning enabled (keep all versions)
├─ Cross-region replication (us-east-1 + eu-west-1)
├─ Lifecycle: Delete old versions after 90 days
├─ MFA delete: Enabled for production bucket

Qdrant (Vector Search):
├─ Snapshot every 24 hours
├─ Stored in S3
├─ Rebuild from PostgreSQL if needed (~1 hour)

Databricks:
├─ Automatic backup (UC catalog)
├─ 30-day retention
├─ Can restore individual tables
```

### 6.2 Disaster Recovery Plan

```
SCENARIOS:
├─ Data center outage: Failover to secondary region (5 min RTO)
├─ Database corruption: Restore from backup (30 min RTO)
├─ S3 bucket deleted: Restore from cross-region replica (1 hour RTO)
├─ Model weights lost: Retrain from training data (2-4 hours)

RECOVERY TESTING:
├─ Monthly backup restoration test
├─ Quarterly full disaster recovery drill
├─ RTO documented and monitored
```

---

## END OF DATA.MD
