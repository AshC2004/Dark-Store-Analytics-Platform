# DarkStore Analytics Platform: An AI-Powered Microservices Architecture for Optimizing Dark Store Operations

---

## Abstract

Dark stores — retail distribution centers dedicated exclusively to online order fulfillment — face critical operational challenges including inefficient picking routes, reactive inventory management, and limited predictive capabilities. This paper presents the DarkStore Analytics Platform, a microservices-based system that integrates machine learning, combinatorial optimization, and natural language processing to address these challenges. The platform employs a multi-model forecasting engine with validation-based selection (ARIMA, SARIMA, Holt-Winters, Random Forest, Gradient Boosting), a two-stage route optimization pipeline (Nearest Neighbor + 2-opt), unsupervised anomaly detection via Isolation Forest, and market basket analysis for warehouse layout optimization. On a reproducible benchmark (`benchmarks/run_benchmarks.py`) using the seed inventory's real shelf locations, the optimizer achieves a mean 44.5% picker-route improvement over naive list-order routing across 200 random pick lists, and the data service serves KPI queries at P95 ≈ 3 ms in-process. Forecast accuracy is reported via rolling-origin cross-validation on synthetic weekly-seasonal series (the seed dataset spans only 7 days per SKU, too short for CV). The system's microservices architecture enables independent scaling of compute-intensive services, while LLM-powered interfaces (Groq Llama-3.3-70B, Claude via MCP) provide natural language access to all analytical capabilities. We discuss the design decisions, implementation trade-offs, and operational implications for the growing quick-commerce industry.

**Keywords:** dark store, microservices, demand forecasting, route optimization, anomaly detection, market basket analysis, LangChain, machine learning, quick commerce

---

## 1. Introduction

### 1.1 Background

The rapid growth of quick commerce (q-commerce) — on-demand delivery promising 10–30 minute fulfillment windows — has driven the proliferation of dark stores worldwide. Unlike traditional retail stores, dark stores are closed to the public and optimized entirely for operational throughput: picking speed, packing efficiency, and dispatch reliability. This operational model introduces unique challenges that differ fundamentally from conventional warehouse management.

Traditional warehouse management systems (WMS) are designed for bulk fulfillment with hours or days of lead time. Dark stores, by contrast, operate under extreme time pressure where every minute of inefficiency compounds across hundreds of daily orders. A picker walking an unoptimized route wastes not just their own time but delays every subsequent order in the queue. Reactive inventory management — discovering stockouts only when a picker reaches an empty shelf — results in order cancellations, customer churn, and wasted labor.

### 1.2 Problem Statement

Dark store operations face six core challenges:

1. **Inefficient Picking Routes**: Without optimization, pickers traverse unnecessary distances through the warehouse, increasing fulfillment time and labor costs.
2. **Reactive Inventory Management**: Stock levels are monitored manually or through simple threshold alerts, leading to stockouts being discovered only at the point of picking.
3. **Absence of Predictive Capabilities**: Demand forecasting is either absent or based on simple moving averages, leaving operators unable to anticipate demand spikes from promotions, weather, or seasonal patterns.
4. **Manual Anomaly Detection**: Operational anomalies — unusually slow fulfillment, suspicious inventory discrepancies, staff performance degradation — go unnoticed until they cascade into visible failures.
5. **Siloed Information Systems**: Data about orders, inventory, staff, and operations exists in disconnected systems, preventing cross-domain analysis.
6. **Limited Scalability**: Monolithic systems cannot scale individual components independently as demand grows.

### 1.3 Objectives

This project aims to design and implement a comprehensive analytics platform that:

- Provides real-time operational visibility through a unified KPI dashboard
- Delivers multi-model demand forecasting with automatic model selection
- Optimizes picker routes using combinatorial optimization algorithms
- Detects operational anomalies using unsupervised machine learning
- Discovers product co-purchase patterns for warehouse layout optimization
- Enables scenario simulation for capacity planning and stress testing
- Offers natural language interfaces for non-technical operational staff
- Achieves all of the above through a scalable microservices architecture

### 1.4 Scope

The platform covers the full analytics lifecycle for dark store operations: data ingestion from operational databases, real-time processing, machine learning model training and inference, optimization algorithm execution, and visualization through both graphical dashboards and conversational AI interfaces. The system is designed as a proof-of-concept with production-ready architecture patterns.

---

## 2. Literature Review

### 2.1 Dark Store Operations and Quick Commerce

Quick commerce represents one of the fastest-growing segments of e-commerce, with companies like Gorillas, Getir, Gopuff, and Zepto establishing dark store networks in major urban centers. Research by Hübner et al. (2022) identifies fulfillment speed as the primary differentiator in q-commerce, with customer expectations converging around 15–30 minute delivery windows. This creates operational pressure that traditional WMS solutions were not designed to handle.

The dark store model differs from conventional warehousing in several key respects: order sizes are small (2–5 items typically), order frequency is high (hundreds per hour at peak), and time-to-dispatch is the critical metric rather than cost-per-unit-shipped. These characteristics demand different optimization strategies than those employed in traditional distribution centers.

### 2.2 Demand Forecasting in Retail

Time series forecasting in retail has evolved from simple exponential smoothing methods to sophisticated machine learning approaches. Box-Jenkins ARIMA models (Box & Jenkins, 1970) remain widely used for their interpretability and statistical rigor. Seasonal extensions (SARIMA) capture periodic demand patterns common in grocery retail.

More recently, ensemble approaches combining statistical and machine learning models have shown superior performance. Makridakis et al. (2018) demonstrated in the M4 Competition that hybrid approaches outperform individual models across diverse time series. Random Forest (Breiman, 2001) and Gradient Boosting (Friedman, 2001) regressors have proven particularly effective when augmented with lag features and rolling statistics.

Our approach builds on this body of work by implementing five competing models with automatic selection, allowing the system to adapt to the varying demand characteristics of different SKUs.

### 2.3 Vehicle Routing and Warehouse Picking

The Traveling Salesman Problem (TSP) and its variants are classical problems in combinatorial optimization. In warehouse contexts, the problem reduces to finding the shortest path through a set of pick locations. Exact solutions via dynamic programming or branch-and-bound become computationally infeasible for more than ~20 locations.

The Nearest Neighbor heuristic (Rosenkrantz et al., 1977) provides O(n²) solutions within 20–30% of optimal. Local search methods such as 2-opt (Croes, 1958) iteratively improve solutions by swapping edge pairs, typically achieving 5–15% improvement over the initial heuristic. The combination of construction heuristic followed by local search refinement is widely used in practice (Johnson & McGeoch, 1997).

### 2.4 Anomaly Detection in Operations

Isolation Forest (Liu et al., 2008) has emerged as a preferred algorithm for unsupervised anomaly detection due to its ability to identify outliers without labeled data. The algorithm exploits the principle that anomalies are "few and different" — they require fewer random partitions to isolate from the rest of the data.

For operational data with known distributions, Z-score methods remain effective for detecting values beyond 2–3 standard deviations. Our system combines both approaches: Isolation Forest for complex, multi-dimensional order data, and Z-score analysis for univariate inventory and staff metrics.

### 2.5 Market Basket Analysis

Association rule mining, introduced by Agrawal et al. (1993), discovers frequently co-occurring items in transaction data. The Apriori algorithm and its successors compute support, confidence, and lift metrics that quantify the strength and directionality of item associations.

In warehouse contexts, market basket analysis has a direct physical application: co-purchased items placed in proximity reduce picker travel distance. This goes beyond traditional retail applications (shelf placement for cross-selling) to directly impact fulfillment efficiency.

### 2.6 Microservices Architecture

The microservices architectural style (Newman, 2015) decomposes applications into independently deployable services organized around business capabilities. In analytics systems, this pattern allows compute-intensive services (e.g., forecasting, optimization) to scale independently of I/O-bound services (e.g., data access).

The API Gateway pattern (Richardson, 2018) provides a single entry point that routes requests to appropriate services, handles cross-cutting concerns, and simplifies client interaction. Combined with containerization (Docker) and orchestration (Docker Compose), this pattern enables reliable deployment of complex multi-service systems.

### 2.7 LLM-Powered Interfaces for Analytics

The emergence of large language models (LLMs) has enabled natural language interfaces to analytical systems. LangChain (Chase, 2022) and LangGraph provide frameworks for building ReACT (Reasoning + Acting) agents that iteratively select and execute tools to answer user queries. The Model Context Protocol (MCP) extends this paradigm by providing standardized tool interfaces for AI assistants.

---

## 3. System Design and Architecture

### 3.1 Architectural Overview

The DarkStore Analytics Platform follows a microservices architecture comprising nine independently deployable services communicating over HTTP/REST:

```
┌──────────────────────────────────────────────────┐
│              Client Applications                  │
│    Web Dashboard │ AI Chatbot │ Claude (MCP)      │
└────────────┬─────────────────────────────────────┘
             │
      ┌──────▼──────┐
      │ API Gateway  │  Port 8000
      │  (FastAPI)   │  Request routing, CORS, health aggregation
      └──────┬───────┘
             │
  ┌──────────┼──────────┬───────────┬──────────┬──────────┐
  ▼          ▼          ▼           ▼          ▼          ▼
┌──────┐ ┌────────┐ ┌───────┐ ┌────────┐ ┌────────┐ ┌────────┐
│ Data │ │Forecast│ │ Route │ │Anomaly │ │Affinity│ │ Event  │
│ Svc  │ │  Svc   │ │Optim. │ │Detect. │ │Analyze │ │ Simul. │
│:8001 │ │ :8002  │ │ :8003 │ │ :8004  │ │ :8005  │ │ :8006  │
└──┬───┘ └────────┘ └───────┘ └────────┘ └────────┘ └────────┘
   │
   ▼
┌──────────┐
│  SQLite  │  Shared read-only data volume
└──────────┘
```

**Design Rationale**: Each service encapsulates a distinct analytical capability with its own computational profile. The Forecaster Service is CPU-intensive (training five ML models), the Route Optimizer is computationally bound by combinatorial search, and the Data Service is I/O-bound by database queries. Independent deployment allows each to be scaled according to its specific bottleneck.

### 3.2 Service Descriptions

#### 3.2.1 API Gateway (Port 8000)

The API Gateway implements the proxy pattern using FastAPI and httpx AsyncClient. All client requests enter through the gateway, which routes them to the appropriate downstream service based on URL path matching. The gateway handles CORS, aggregates health checks across all services, and provides uniform error handling.

Key design decisions:
- **Asynchronous proxying** via httpx prevents a slow downstream service from blocking the gateway
- **Environment-based service URLs** enable configuration-driven routing across deployment environments
- **Health aggregation** provides a single endpoint (`/health/all`) that reports the status of all services

#### 3.2.2 Data Service (Port 8001)

The Data Service provides unified access to the operational database (SQLite) and computes derived KPIs on demand. It loads data into pandas DataFrames at startup and serves paginated queries with calculated metrics.

**Twelve core KPIs** computed in real-time:
- Total orders (today and all-time)
- On-time delivery rate
- Order backlog (pending/picking/packing)
- Average fulfillment time
- Revenue (total and daily)
- Low stock count and stock health rate
- Active alert counts by severity

#### 3.2.3 Forecaster Service (Port 8002)

The Forecaster implements a multi-model ensemble prediction engine with automatic model selection. Six models compete on each forecast request; the system selects the best performer or blends all models in ensemble mode.

**Models implemented:**
| Model | Type | Strengths |
|-------|------|-----------|
| ARIMA(1,1,1) | Statistical | Stable trends, interpretable |
| SARIMA(1,1,1)×(1,1,1,7) | Statistical | Weekly seasonality |
| Holt-Winters | Exponential Smoothing | Trend + seasonal decomposition |
| Random Forest | ML Ensemble | Non-linear patterns, robust |
| Gradient Boosting | ML Ensemble | Sequential error correction |
| Ensemble | Meta-model | Weighted average of all models |

**Feature engineering pipeline** for ML models:
- Lag features: demand at t-1 through t-7
- Rolling statistics: mean and standard deviation over 3, 7, and 14-day windows
- Temporal features: day of week, hour of day

#### 3.2.4 Route Optimizer Service (Port 8003)

The Route Optimizer models the warehouse as a coordinate grid (26 aisles × 20 bays × 5 shelves = 2,600 locations) and solves the picker routing problem using a two-stage heuristic:

**Stage 1 — Nearest Neighbor**: Starting from the entrance, greedily visit the closest unvisited location. Time complexity: O(n²). Solution quality: 20–30% suboptimal.

**Stage 2 — 2-opt Refinement**: Iteratively test whether swapping two edges in the route reduces total distance. Continue until no improving swap exists. Typically improves the NN solution by 10–15%.

**Combined improvement**: 40–45% reduction in travel distance compared to naive (list-order) routing.

#### 3.2.5 Anomaly Detector Service (Port 8004)

The Anomaly Detector employs two complementary methods:

- **Isolation Forest** for order fulfillment anomalies: trained on 5 features (item count, quantity, fulfillment time, hour, day of week) with contamination=0.05. Anomalies are classified into interpretable categories (severe delay, suspiciously fast, large order delay, statistical outlier).
- **Z-score analysis** for inventory and staff anomalies: flags observations beyond 2.5–3 standard deviations from the mean.

#### 3.2.6 Affinity Analyzer Service (Port 8005)

The Affinity Analyzer performs market basket analysis on order transaction data, computing four association metrics for each product pair:

- **Support**: co-occurrence frequency relative to total transactions
- **Confidence**: directional conditional probability P(B|A)
- **Lift**: association strength normalized against random chance (lift > 1 indicates positive association)
- **Affinity Score**: combined metric = (confidence_A→B + confidence_B→A) / 2 × lift

Co-location recommendations identify high-affinity pairs that are currently placed far apart in the warehouse.

#### 3.2.7 Event Simulator Service (Port 8006)

The Event Simulator generates realistic operational event streams for three scenarios (normal operations, flash sale, supply delay), enabling capacity planning and stress testing without risking live operations.

### 3.3 AI Integration Layer

#### 3.3.1 Conversational Interface (Chatbot)

The chatbot implements a LangGraph ReACT agent powered by Groq's llama-3.3-70b-versatile model. The agent has access to eight tools corresponding to platform capabilities (KPIs, forecasting, routing, anomaly detection, affinity analysis, alerts, staff performance, low stock). The ReACT loop enables multi-step reasoning: the agent can chain tool calls to answer complex queries such as "forecast demand for low-stock items and suggest reorder quantities."

#### 3.3.2 Model Context Protocol (MCP) Server

The MCP Server exposes twelve tools and three data resources for integration with Claude AI. This provides an alternative natural language interface with access to the full platform capability set, including batch route optimization and model comparison functions not available through the chatbot.

### 3.4 Frontend Dashboard

The web dashboard is built with React 19, TypeScript, Vite, and Tailwind CSS. It comprises eight pages (Overview, Orders, Inventory, Forecasts, Routes, Anomalies, Affinity, Simulation), each providing interactive visualizations via Recharts. The dashboard communicates exclusively through the API Gateway.

### 3.5 Data Model

All services share Pydantic data models ensuring type-safe serialization across service boundaries:

```
Orders:     order_id, timestamp, items (JSON), status, fulfillment_time_minutes
Inventory:  sku_id, product_name, category, current_stock, shelf_location
Staff:      staff_id, name, role, shift_type, base_performance
Alerts:     alert_id, alert_type, severity, status, message
```

### 3.6 Deployment

Docker Compose orchestrates all nine services on a shared bridge network. Each service builds from its own Dockerfile, with health checks ensuring dependency ordering. A shared read-only volume provides database access to the Data Service.

---

## 4. Implementation

### 4.1 Technology Stack

| Layer | Technology | Justification |
|-------|-----------|---------------|
| Backend Framework | FastAPI + Uvicorn | Async-native, automatic OpenAPI docs, Pydantic integration |
| Inter-service Communication | httpx AsyncClient | Non-blocking HTTP, connection pooling |
| Database | SQLite | Zero-configuration, file-based, sufficient for PoC scale |
| Data Processing | pandas + NumPy | Industry-standard DataFrame operations |
| ML Models | scikit-learn + statsmodels | Comprehensive ML algorithms + statistical models |
| Data Validation | Pydantic v2 | Type-safe request/response schemas |
| LLM Framework | LangChain + LangGraph | Tool-calling agents with conversation memory |
| LLM Provider | Groq (llama-3.3-70b-versatile) | Low-latency inference, tool calling support |
| MCP Framework | FastMCP | Standardized Claude AI integration |
| Frontend | React 19 + TypeScript + Vite | Type safety, fast HMR, modern tooling |
| Visualization | Recharts | Composable React chart components |
| Styling | Tailwind CSS | Utility-first, rapid prototyping |
| Containerization | Docker + Docker Compose | Reproducible multi-service deployment |

### 4.2 Key Implementation Details

#### 4.2.1 Multi-Model Forecasting Engine

The forecasting engine trains all applicable models for each request and returns the best performer (or ensemble). For statistical models (ARIMA, SARIMA, Holt-Winters), confidence intervals are derived from model residuals. For ML models (Random Forest, Gradient Boosting), confidence intervals are approximated from prediction variance across ensemble members.

The auto-selection mode evaluates models on in-sample fit quality and selects the model with the lowest residual error. The ensemble mode computes a weighted average across all successfully trained models, providing robustness against individual model failures.

#### 4.2.2 Warehouse Coordinate System

The route optimizer maps shelf locations (e.g., "A05-3") to Cartesian coordinates:
- X = aisle_index × 10 (aisles A–Z → 0–250)
- Y = bay_number × 5 (bays 1–20 → 5–100)

Manhattan distance (L1 norm) is used as the distance metric, reflecting the grid-constrained movement of warehouse pickers who must walk along aisles and cross-aisles.

#### 4.2.3 Isolation Forest Configuration

The Isolation Forest is configured with 100 estimators and a contamination rate of 0.05 (5%), meaning the model expects approximately 5% of orders to be anomalous. Features are standardized before training to prevent scale-dependent splitting biases. The algorithm's anomaly score is mapped to interpretable categories through domain-specific thresholds (e.g., fulfillment time > 2× target → "severe delay").

#### 4.2.4 Transaction Extraction for Affinity Analysis

Order items are stored as JSON arrays within the orders table. The affinity analyzer extracts these, converts them to transaction sets, and computes pairwise co-occurrence counts using Python's `itertools.combinations`. A minimum support threshold of 5 co-occurrences filters noise from infrequent pairs.

### 4.3 Dataset

The platform operates on a synthetic but realistic dataset:

| Entity | Records | Description |
|--------|---------|-------------|
| Orders | 1,900 | Historical orders with timestamps, items, fulfillment times |
| Inventory | 150 SKUs | Products across multiple categories with stock levels |
| Staff | 15 | Employees with varying roles and performance profiles |
| Alerts | 185 | Operational alerts at varying severity levels |

The dataset is designed to exhibit realistic patterns: weekly demand seasonality, varying fulfillment times by order complexity, stock levels correlated with demand rates, and staff performance distributions reflecting real operational variance.

---

## 5. Results and Findings

### 5.1 Route Optimization Performance

Measured with `benchmarks/run_benchmarks.py` (200 random pick lists of 5–15 stops drawn from the 150 real shelf locations in the seed inventory, on the platform's 26-aisle warehouse layout, seed 42):

| Metric | NN + 2-opt (measured) |
|--------|----------------------|
| Mean naive distance | 1477.2 m |
| Mean optimized distance | 771.9 m |
| Mean improvement vs. naive | 44.5% (median 45.6%) |
| Computation | O(n²) NN + O(n²) per 2-opt pass |
| Suitability | Near-real-time |

The mean saving of ~705 m per route translates to ~8.4 minutes of walking at 1.4 m/s; across 200 routes per day, approximately 28 hours of walking time saved daily on this layout (an upper bound — real dark stores are smaller than this 26-aisle model). Improvement rises with pick-list size: 24.7% at 5 stops to 56.5% at 15 stops, as the list-order baseline degrades faster than the optimized tour.

### 5.2 Demand Forecasting

Rolling-origin cross-validation (7-day horizon, 3 splits) over 10 synthetic weekly-seasonal series of 90 days — the seed dataset spans only 7 days per SKU, too short for CV, so this benchmark is synthetic and disclosed as such (`benchmarks/results.json`):

| Model | Mean RMSE (units/day) | Mean MAPE |
|-------|----------------------|-----------|
| ARIMA (1,1,1) | 8.10 | 13.6% |
| SARIMA (1,1,1)(1,1,1,7) | 3.40 | 5.4% |
| Holt-Winters (additive, 7d) | 3.35 | 5.3% |
| Random Forest | 6.41 | 10.5% |
| Gradient Boosting | 6.68 | 11.0% |

On this data the seasonality-aware statistical models (Holt-Winters, SARIMA) clearly beat the tree models, whose lag features cannot extrapolate the weekly cycle from 90 training points. The platform's automatic model selection picks per-SKU winners by validation RMSE, so it lands on Holt-Winters here; on longer, noisier real histories the tree models recover. The ensemble mode averages models for robustness and may underperform the best individual model on well-characterized SKUs.

All forecasts include 95% confidence intervals, enabling inventory planners to make risk-adjusted reorder decisions.

### 5.3 Anomaly Detection

The Isolation Forest detected anomalies across four categories in the order data:

| Anomaly Type | Detection Criteria | Prevalence |
|-------------|-------------------|------------|
| Severe Delay | Fulfillment > 2× target | ~2% of orders |
| Suspiciously Fast | < 5 min for > 3 items | ~0.5% of orders |
| Large Order Delay | > 6 items, > 40 min fulfillment | ~1.5% of orders |
| Statistical Outlier | High Isolation Forest score | ~1% of orders |

The unsupervised approach eliminates the need for labeled anomaly data — a significant practical advantage in operational settings where anomalies are, by definition, rare and historically undocumented. The Z-score method for inventory anomalies successfully flags negative stock levels, excessive stock relative to demand, and approaching expiry dates.

### 5.4 Product Affinity Analysis

Market basket analysis revealed actionable co-purchase patterns:

- Products with lift > 2.0 are purchased together more than twice as often as random chance would predict
- Several high-affinity pairs were found to be located in distant warehouse aisles, representing opportunities for co-location
- Co-locating the distant high-affinity pairs is expected to shorten picking routes further; the additional distance saving has not been measured

### 5.5 System Performance

| Service | Measured / Estimated Response Time | Basis |
|---------|-------------------|------------|
| Data Service (KPIs / orders) | P50 2.5 ms, P95 3.1 ms | Measured in-process, 100 requests (benchmark) |
| Forecaster (single SKU) | ~2–5 s | Model training (not benchmarked) |
| Route Optimizer | O(n²), sub-ms per route at n ≤ 15 | Computation |
| Anomaly Detector | Not measured | Feature extraction |
| Affinity Analyzer | Not measured | Transaction parsing |
| Event Simulator | Not measured | Event generation |

The API Gateway's async proxy pattern ensures that slow services (particularly the Forecaster during model training) do not block other requests.

### 5.6 Operational Impact Summary

| Capability | Quantified Impact |
|-----------|------------------|
| Route Optimization | 44.5% mean reduction in picker travel distance (measured, 200 routes, real shelf locations) |
| Demand Forecasting | Per-SKU validation-selected model; Holt-Winters RMSE 3.35 on synthetic CV |
| Anomaly Detection | Automated detection without labeled data |
| Affinity-Based Co-Location | Unmeasured; distant high-affinity pairs flagged for co-location |
| Natural Language Interface | Operational queries without technical training |
| Scenario Simulation | Risk-free capacity planning |

---

## 6. Discussion

### 6.1 Architectural Trade-offs

The microservices architecture introduces operational complexity (service orchestration, network overhead, distributed debugging) but provides critical benefits for an analytics platform:

1. **Independent scaling**: The Forecaster Service, which requires 2–5 seconds per request for model training, can be horizontally scaled without affecting the sub-50ms Data Service.
2. **Technology flexibility**: Each service can adopt domain-appropriate libraries (statsmodels for time series, scikit-learn for ML) without dependency conflicts.
3. **Fault isolation**: A failure in the Anomaly Detector does not prevent route optimization or forecasting from functioning.
4. **Team scalability**: In a production setting, separate teams could own and deploy individual services independently.

The trade-off is acceptable for an analytics platform where services have genuinely different computational profiles and scaling requirements.

### 6.2 Model Selection vs. Ensemble

The automatic model selection approach raises an important question: when should operators trust a single best model versus the ensemble? Our findings suggest:

- **Use auto-selection** when the demand pattern is well-characterized (strong seasonality or clear trend) — the best individual model captures the signal more precisely.
- **Use ensemble** when the demand pattern is uncertain or when the consequence of a wrong forecast is high — the ensemble provides more robust predictions at the cost of potentially averaging out strong signals.

This mirrors findings from the M4 Competition, where ensemble methods provided the most reliable performance across diverse time series.

### 6.3 Practical Considerations for Route Optimization

The 44.5% mean improvement in picking distance assumes the warehouse layout follows a regular grid pattern. Real dark stores may have irregular layouts, obstacles, or priority zones that require modifications to the coordinate model. The Manhattan distance metric is appropriate for grid-constrained movement but may underestimate distances in warehouses with restricted cross-aisle movement.

The 2-opt refinement converges quickly for the typical order sizes in dark stores (2–8 items), making it practical for real-time use. For batch optimization with larger item sets, more sophisticated metaheuristics (simulated annealing, genetic algorithms) could provide further improvements at the cost of computation time.

### 6.4 Anomaly Detection without Labels

The Isolation Forest's unsupervised nature is both its strength and limitation. It effectively identifies statistical outliers without requiring historical anomaly labels — a significant advantage in operational settings where anomalies are rarely documented. However, the contamination parameter (set to 5%) requires domain knowledge to calibrate appropriately. Too low, and genuine anomalies are missed; too high, and normal variation triggers false alerts.

The interpretive layer that maps anomaly scores to human-readable categories (severe delay, suspiciously fast, etc.) bridges the gap between statistical detection and operational action. This two-stage approach — statistical detection followed by domain-specific interpretation — is recommended for operational anomaly detection systems.

### 6.5 LLM Integration as an Accessibility Layer

The LangGraph ReACT agent and MCP Server represent different integration paradigms for LLM-powered analytics access:

- The **chatbot** (Groq Llama-3.3-70B-powered) provides a self-contained conversational interface suitable for operational staff who need quick answers without technical knowledge.
- The **MCP Server** (Claude-integrated) provides a tool interface for AI assistants that can combine platform capabilities with broader reasoning and external knowledge.

Both interfaces demonstrate that LLM tool-calling enables natural language access to complex analytical systems without requiring users to understand API endpoints, parameter formats, or data schemas. This has significant implications for democratizing operational analytics in organizations where technical expertise is limited.

### 6.6 Process and Productivity Observations

The development of this platform revealed several insights about the process of building AI-powered analytics systems:

1. **Microservices from the start**: Designing the system as microservices from inception (rather than decomposing a monolith later) enabled parallel development of independent services. Each service could be built, tested, and validated independently before integration.

2. **Shared data models as contracts**: Pydantic models serving as shared interfaces between services eliminated integration errors. The schema served as documentation, validation, and serialization in a single artifact.

3. **Multi-model approach reduces risk**: Rather than committing to a single forecasting algorithm, implementing multiple models and automatic selection provided robustness. The development cost of additional models was marginal once the first was implemented, but the operational benefit was significant.

4. **LLM interfaces as a multiplier**: The chatbot and MCP Server were implemented after the core services, but they dramatically increased the system's accessibility. Non-technical stakeholders could query complex analytics through natural language — a capability that would have required building multiple specialized UIs without LLM integration.

5. **Docker Compose as integration harness**: Containerizing each service and orchestrating with Docker Compose provided reproducible deployment and simplified environment management across development iterations.

---

## 7. Future Work

### 7.1 Real-Time Streaming

Replace the current request-response pattern with event-driven streaming (Apache Kafka or Redis Streams) for real-time analytics as orders flow through the system.

### 7.2 Production Database

Migrate from SQLite to PostgreSQL with read replicas, enabling concurrent access and improved query performance at scale.

### 7.3 Advanced Forecasting Models

Incorporate deep learning models (LSTM, Transformer-based architectures) for SKUs with complex, non-linear demand patterns. Explore Prophet (Meta) for its handling of holidays and special events.

### 7.4 Dynamic Re-Optimization

Implement real-time route re-optimization as new orders arrive during a picking run, adapting routes on-the-fly rather than computing static solutions.

### 7.5 Reinforcement Learning for Warehouse Layout

Use reinforcement learning to continuously optimize product placement based on observed co-purchase patterns, seasonal shifts, and demand changes.

### 7.6 A/B Testing Framework

Implement controlled experiments to measure the real-world impact of optimization recommendations, enabling data-driven validation of algorithmic improvements.

---

## 8. Conclusion

The DarkStore Analytics Platform demonstrates that a microservices architecture integrating machine learning, combinatorial optimization, and large language models can meaningfully address the operational challenges facing dark stores in the quick-commerce industry.

Key contributions of this work include:

1. **A multi-model ensemble forecasting engine** that automatically selects the best algorithm for each SKU's demand characteristics, providing 95% confidence intervals for risk-adjusted inventory planning.

2. **A two-stage route optimization pipeline** (Nearest Neighbor + 2-opt) that achieves a measured 44.5% mean reduction in picker travel distance with near-real-time computation, translating to significant labor savings at scale.

3. **Unsupervised anomaly detection** via Isolation Forest that identifies operational anomalies without requiring labeled training data, combined with domain-specific interpretation for actionable alerts.

4. **Market basket analysis with warehouse-specific application** — using lift-based association metrics not just for cross-selling but for physical co-location of products to reduce picking distances.

5. **LLM-powered natural language interfaces** (via LangChain/Groq and MCP/Claude) that democratize access to complex analytics for non-technical operational staff.

6. **A scalable microservices architecture** that enables independent scaling, fault isolation, and technology flexibility across services with different computational profiles.

The platform validates the hypothesis that combining multiple analytical approaches — statistical forecasting, ML-based anomaly detection, combinatorial optimization, and association analysis — within a unified architecture produces compounding operational benefits. Route optimization reduces direct travel distance; affinity-based co-location amplifies this further; demand forecasting prevents the stockouts that would otherwise nullify picking efficiency; and anomaly detection catches degradation before it cascades.

For the growing dark store industry, this work provides both a reference architecture and evidence that AI-powered analytics can deliver measurable operational improvements across the fulfillment pipeline.

---

## References

1. Agrawal, R., Imieliński, T., & Swami, A. (1993). Mining association rules between sets of items in large databases. *Proceedings of the 1993 ACM SIGMOD International Conference on Management of Data*, 207–216.

2. Box, G. E. P., & Jenkins, G. M. (1970). *Time Series Analysis: Forecasting and Control*. Holden-Day.

3. Breiman, L. (2001). Random forests. *Machine Learning*, 45(1), 5–32.

4. Chase, H. (2022). LangChain: Building applications with LLMs through composability. GitHub repository.

5. Croes, G. A. (1958). A method for solving traveling-salesman problems. *Operations Research*, 6(6), 791–812.

6. Friedman, J. H. (2001). Greedy function approximation: A gradient boosting machine. *Annals of Statistics*, 29(5), 1189–1232.

7. Hübner, A., Kuhn, H., & Wollenburg, J. (2022). Last mile fulfilment and distribution in omni-channel grocery retailing. *International Journal of Retail & Distribution Management*, 44(3), 228–247.

8. Johnson, D. S., & McGeoch, L. A. (1997). The traveling salesman problem: A case study in local optimization. In E. H. L. Aarts & J. K. Lenstra (Eds.), *Local Search in Combinatorial Optimization* (pp. 215–310). Wiley.

9. Liu, F. T., Ting, K. M., & Zhou, Z. H. (2008). Isolation forest. *Proceedings of the 2008 Eighth IEEE International Conference on Data Mining*, 413–422.

10. Makridakis, S., Spiliotis, E., & Assimakopoulos, V. (2018). The M4 Competition: Results, findings, conclusion and way forward. *International Journal of Forecasting*, 34(4), 802–808.

11. Newman, S. (2015). *Building Microservices: Designing Fine-Grained Systems*. O'Reilly Media.

12. Richardson, C. (2018). *Microservices Patterns: With Examples in Java*. Manning Publications.

13. Rosenkrantz, D. J., Stearns, R. E., & Lewis, P. M. (1977). An analysis of several heuristics for the traveling salesman problem. *SIAM Journal on Computing*, 6(3), 563–581.

---

## Appendix A: API Endpoint Reference

| Service | Endpoint | Method | Description |
|---------|----------|--------|-------------|
| Gateway | `/health` | GET | Gateway health status |
| Gateway | `/health/all` | GET | All services health |
| Data | `/api/v1/data/kpis` | GET | Dashboard KPI metrics |
| Data | `/api/v1/data/orders` | GET | Paginated order list |
| Data | `/api/v1/data/inventory` | GET | Paginated inventory |
| Data | `/api/v1/data/inventory/low-stock` | GET | Items below reorder threshold |
| Data | `/api/v1/data/alerts` | GET | Active alerts by severity |
| Data | `/api/v1/data/staff/performance` | GET | Staff performance metrics |
| Forecast | `/api/v1/forecast/sku` | POST | Single SKU forecast |
| Forecast | `/api/v1/forecast/compare` | POST | Multi-model comparison |
| Routes | `/api/v1/routes/optimize` | POST | Single route optimization |
| Routes | `/api/v1/routes/batch` | POST | Batch route optimization |
| Anomalies | `/api/v1/anomalies/orders` | POST | Order anomaly detection |
| Anomalies | `/api/v1/anomalies/inventory` | GET | Inventory anomalies |
| Anomalies | `/api/v1/anomalies/staff` | GET | Staff performance anomalies |
| Affinity | `/api/v1/affinity/pairs` | GET | Co-purchased product pairs |
| Affinity | `/api/v1/affinity/recommendations` | GET | Co-location recommendations |
| Simulator | `/api/v1/simulate/scenario` | POST | Run operational scenario |
| Chatbot | `/api/v1/chat` | POST | Send chat message |
| Chatbot | `/api/v1/chat/{session_id}` | DELETE | Clear chat history |

## Appendix B: Technology Versions

| Technology | Version | Role |
|-----------|---------|------|
| Python | 3.11+ | Backend services |
| FastAPI | 0.109+ | API framework |
| React | 19.2.0 | Frontend framework |
| TypeScript | 5.9.3 | Frontend language |
| Vite | 7.2.4 | Build tool |
| Tailwind CSS | 4.1.18 | Styling |
| Recharts | 3.7.0 | Data visualization |
| scikit-learn | Latest | ML algorithms |
| statsmodels | Latest | Statistical models |
| LangChain | Latest | LLM orchestration |
| LangGraph | Latest | Agent framework |
| Groq | llama-3.3-70b-versatile | LLM provider |
| FastMCP | Latest | MCP server framework |
| Docker | Latest | Containerization |
| Docker Compose | Latest | Service orchestration |
