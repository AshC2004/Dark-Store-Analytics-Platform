# DarkStore Analytics Platform

> An AI-powered, microservices-based analytics platform for **dark store** (dark warehouse) operations — featuring demand forecasting, route optimization, anomaly detection, product-affinity analysis, event simulation, an LLM chatbot, and an MCP server for Claude integration.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-microservices-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-dashboard-61DAFB?logo=react&logoColor=black)
![Docker](https://img.shields.io/badge/Docker-compose-2496ED?logo=docker&logoColor=white)

---

## Overview

A **dark store** is a retail distribution center that exclusively fulfills online orders. It is not open to the public and is optimized for rapid order picking and last-mile fulfillment. This platform gives dark-store operators a single pane of glass for monitoring, predicting, and optimizing those operations.

### What it does

- **Real-time KPI monitoring** — orders, fulfillment rates, revenue, and alerts
- **Demand forecasting** — multiple ML models (ARIMA, SARIMA, Holt-Winters, Random Forest, Gradient Boosting)
- **Route optimization** — picker-path optimization through the warehouse (Nearest Neighbor + 2-opt)
- **Anomaly detection** — unusual patterns in orders, inventory, and staff performance
- **Product affinity analysis** — frequently co-purchased items for smarter warehouse layout
- **Event simulation** — model scenarios such as flash sales or supply delays
- **AI chatbot** — natural-language interface over the platform data (LLM-powered: Groq / Google Gemini)
- **MCP server** — exposes analytics to Claude and other MCP clients

---

## Architecture

The platform is composed of independent **FastAPI** microservices behind an **API gateway**, a **React + Vite** dashboard, a chatbot service, and an MCP server. Services communicate over HTTP and share a common library (`shared/`).

![Architecture](architecture_diagram.png)

### Services & default ports

| Service | Port | Responsibility |
|---|---|---|
| API Gateway | 8000 | Auth, routing, and aggregation for all downstream services |
| Data Service | 8001 | Core data access, KPIs, and the SQLite store |
| Forecaster Service | 8002 | Demand forecasting (ARIMA/SARIMA/Holt-Winters/RF/GB) |
| Route Optimizer Service | 8003 | Picker-route optimization (Nearest Neighbor + 2-opt) |
| Anomaly Detector Service | 8004 | Anomaly detection across orders, inventory, staff |
| Affinity Analyzer Service | 8005 | Product-affinity / market-basket analysis |
| Event Simulator Service | 8006 | Scenario simulation (flash sales, supply delays) |
| Dashboard | 3000 | React + Vite analytics UI |

> The gateway authenticates external clients via API keys and forwards an `INTERNAL_SERVICE_KEY` to downstream services so they only accept gateway-originated traffic. See [`.env.example`](.env.example).

---

## Tech stack

- **Backend:** Python, FastAPI, Uvicorn
- **ML / Analytics:** statsmodels, scikit-learn, pandas, NumPy
- **Frontend:** React, Vite
- **Data:** SQLite (seed dataset included at `data/dark_store.db`)
- **AI:** LLM chatbot (Groq / Google Gemini), Model Context Protocol (MCP) server
- **Ops:** Docker Compose, Makefile, pytest

---

## Repository structure

```
.
├── services/          # FastAPI microservices (gateway, data, forecaster, ...)
├── shared/            # Shared library used across services
├── dashboard/         # React + Vite frontend
├── chatbot/           # LLM chatbot service
├── mcp-server/        # MCP server for Claude integration
├── bin/               # Launch / stop helper scripts
├── data/              # Seed SQLite database
├── tests/             # Unit / integration / e2e tests
├── scenarios/         # Simulation scenario definitions
├── docker-compose.yml # Multi-service orchestration
├── Makefile           # Common dev commands (see `make help`)
└── docs + paper       # PROJECT_DOCUMENTATION.md, RESEARCH_PAPER*, PRESENTATION.md
```

---

## Quick start

### Prerequisites

- Python 3.10+
- Node.js 18+ (for the dashboard)
- Docker & Docker Compose (optional, for containerized runs)

### 1. Configure environment

```bash
cp .env.example .env
# Edit .env and set your API keys (GROQ_API_KEY / GOOGLE_API_KEY) and secrets.
```

### 2. Install dependencies

```bash
make install
```

### 3. Run everything

```bash
make launch        # start all backend services
make run-dashboard # start the React dashboard (separate terminal)
```

Or run a single service, e.g.:

```bash
make run-gateway
make run-forecaster
```

Run `make help` to see all available targets.

### Run with Docker

```bash
make docker-up      # build & start the full stack
make health-check   # verify services are healthy
make docker-down    # stop the stack
```

---

## Testing

```bash
make test            # full suite
make test-unit
make test-integration
make test-e2e
make coverage        # coverage report
```

---

## Documentation

- [`PROJECT_DOCUMENTATION.md`](PROJECT_DOCUMENTATION.md) — full platform documentation, API reference, and walkthrough
- [`RESEARCH_PAPER.md`](RESEARCH_PAPER.md) / [`RESEARCH_PAPER_IEEE.pdf`](RESEARCH_PAPER_IEEE.pdf) — research paper (IEEE format)
- [`PRESENTATION.md`](PRESENTATION.md) — presentation notes
- `DarkStore_Project_Report.docx` — detailed project report

---

## Author

**Ashish Chhabra**

- GitHub: [@AshC2004](https://github.com/AshC2004)
- LinkedIn: [chhabra-ashish-be](https://www.linkedin.com/in/chhabra-ashish-be)

---

## License

This project is shared for academic and demonstration purposes. Add a `LICENSE` file to specify reuse terms before any production or commercial use.
