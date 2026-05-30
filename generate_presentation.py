#!/usr/bin/env python3
"""Generate project presentation PPTX from NMIT template."""

import copy
from lxml import etree
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

TEMPLATE = "/Users/ash/Desktop/Submit/mseprojectpresentationphaseiion27_03_2026/Project presentation PPT Template.pptx"
OUT      = "/Users/ash/Projects/darkstore-analytics-platform/DarkStore_Analytics_Presentation_Final.pptx"

prs = Presentation(TEMPLATE)

WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
DARK   = RGBColor(0x1A, 0x37, 0x5A)
ACCENT = RGBColor(0xFF, 0xAA, 0x00)

# ── helpers ───────────────────────────────────────────────────────────────────

def set_text(shape, text, size=None, bold=None, color=None, align=None):
    """Replace all text in shape's first paragraph with text."""
    tf = shape.text_frame
    tf.word_wrap = True
    # Clear
    for para in tf.paragraphs:
        for run in para.runs:
            run.text = ""
    tf.paragraphs[0].clear()
    p = tf.paragraphs[0]
    if align:
        p.alignment = align
    run = p.add_run()
    run.text = text
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if color:
        run.font.color.rgb = color

def fill_body(shape, items, base_size=18, color=WHITE):
    """Fill placeholder with list of (text, level, bold, size) tuples."""
    tf = shape.text_frame
    tf.word_wrap = True
    tf.clear()
    for i, item in enumerate(items):
        if isinstance(item, str):
            text, level, bold, size = item, 0, False, base_size
        else:
            text  = item.get("t", "")
            level = item.get("l", 0)
            bold  = item.get("b", False)
            size  = item.get("s", base_size)
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.level = level
        run = p.add_run()
        run.text = text
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color

def add_text_box(slide, text, left, top, width, height,
                 size=18, bold=False, color=WHITE, align=PP_ALIGN.LEFT, wrap=True):
    txBox = slide.shapes.add_textbox(
        Inches(left), Inches(top), Inches(width), Inches(height))
    tf = txBox.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return txBox

def get_placeholder(slide, idx):
    for shape in slide.placeholders:
        if shape.placeholder_format.idx == idx:
            return shape
    return None

def fix_date(slide, new_date="April 2025"):
    try:
        ph = get_placeholder(slide, 10)
        if ph:
            set_text(ph, new_date, size=12, color=WHITE)
    except Exception:
        pass

# ── SLIDE 1 – Title ───────────────────────────────────────────────────────────

s1 = prs.slides[0]
for shape in s1.shapes:
    if shape.name == "Title 1":  # text box named "Title 1" at pos (−0.01", 2.28")
        set_text(shape,
                 "DarkStore Analytics Platform\nAI-Driven Microservices for Smart Fulfillment Operations",
                 size=28, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    elif shape.name == "TextBox 16":  # "Presentation By:"
        set_text(shape,
                 "Presented By:\n[Student Name 1] ([USN 1])\n[Student Name 2] ([USN 2])\n"
                 "[Student Name 3] ([USN 3])\n[Student Name 4] ([USN 4])",
                 size=14, color=WHITE)
    elif shape.name == "TextBox 4":  # "Guided By:"
        set_text(shape,
                 "Guided By:\nDr./Prof. [Guide Name]\n[Designation]\nDept. of AI & Data Science",
                 size=14, color=WHITE)
    elif shape.name == "Date Placeholder 3":
        set_text(shape, "April 2025", size=12, color=WHITE)

# ── SLIDE 2 – Table of Contents ───────────────────────────────────────────────

s2 = prs.slides[1]
for shape in s2.shapes:
    if shape.name == "Rectangle 39":
        set_text(shape,
                 "01  Problem Statement\n"
                 "02  Literature Survey\n"
                 "03  System Methodology & Architecture\n"
                 "04  Implementation & Execution\n"
                 "05  Results & Analysis\n"
                 "06  AI Chatbot & MCP Integration\n"
                 "07  Conclusions & Adoption Strategy\n"
                 "08  Project Outcomes",
                 size=20, bold=False, color=WHITE)
    elif shape.name == "Date Placeholder 3":
        set_text(shape, "April 2025", size=12, color=WHITE)

# ── SLIDE 3 – Problem Statement ───────────────────────────────────────────────

s3 = prs.slides[2]
# Update the visual title textbox
for shape in s3.shapes:
    if shape.name == "TextBox 8":
        set_text(shape, "Problem Statement", size=24, bold=True, color=WHITE)
    elif shape.name == "Date Placeholder 3":
        set_text(shape, "April 2025", size=12, color=WHITE)

# Fill the body placeholder
body_ph = get_placeholder(s3, 1)
if body_ph:
    fill_body(body_ph, [
        {"t": "Key Challenges in Dark Store Operations", "b": True, "s": 22},
        {"t": ""},
        {"t": "Demand Unpredictability", "b": True, "s": 20},
        {"t": "Volatile consumer demand causes stockouts and overstocking — no ML-based proactive forecasting exists in legacy WMS.", "l": 1, "s": 17},
        {"t": ""},
        {"t": "Inefficient Picker Routing", "b": True, "s": 20},
        {"t": "Manual route assignment increases travel distance by 30–50%, directly raising fulfillment time and cost.", "l": 1, "s": 17},
        {"t": ""},
        {"t": "Reactive Anomaly Management", "b": True, "s": 20},
        {"t": "Stockouts and staff underperformance are identified only after customer impact — no real-time detection.", "l": 1, "s": 17},
        {"t": ""},
        {"t": "No Natural Language Interface", "b": True, "s": 20},
        {"t": "Operations teams rely on fragmented dashboards; there is no conversational interface for ad-hoc analytics.", "l": 1, "s": 17},
    ])

# ── SLIDE 4 – Literature Survey ───────────────────────────────────────────────

s4 = prs.slides[3]
fix_date(s4)

# Fill the existing table
for shape in s4.shapes:
    if shape.shape_type == 19:  # TABLE
        tbl = shape.table
        # Expand to 7 rows (header + 5 refs + 1 blank) by adding rows
        # We only have 3 rows; add 4 more
        from pptx.oxml.ns import qn as pqn
        tblEl = tbl._tbl
        # Copy last data row element to add new rows
        last_row_el = tblEl.findall(pqn('a:tr'))[-1]
        for _ in range(4):
            new_row = copy.deepcopy(last_row_el)
            tblEl.append(new_row)

        # Refresh tbl object
        tbl = shape.table

        header_data = ["Reference", "Topic / Problem", "Method / Tool", "Key Finding", "Relevance to Project"]
        lit_rows = [
            ["Box et al. [1] (2015)", "Demand Forecasting", "ARIMA / SARIMA", "Theoretical basis for autoregressive modeling; seasonal variants excel in retail periodicity.", "Implemented as ARIMA and SARIMA models in Forecaster Service."],
            ["Boysen et al. [2] (2019)", "Warehouse Route Optimization", "Heuristics Survey (2-opt, NN)", "NN + 2-opt reduces picker travel by 30–45% vs random assignment.", "Directly adopted; achieved 43.9% improvement in route optimizer."],
            ["Hyndman & Athanasopoulos [3] (2021)", "Forecasting Model Comparison", "Holt-Winters, ETS, ARIMA", "No single model dominates; ensemble selection outperforms any individual model.", "Motivated ensemble + auto-select approach in Forecaster."],
            ["Liu et al. [7] (2008)", "Anomaly Detection", "Isolation Forest", "Linear-time complexity; effective on high-dimensional ops data without a clean baseline.", "Used for order anomaly detection (contamination=0.05)."],
            ["Brown et al. [9] (2020)", "Conversational AI", "LLM Few-Shot (GPT-3)", "LLMs generalize to tool-calling tasks without fine-tuning; enable NL operations interfaces.", "Foundation for the Gemini-powered chatbot with 8 tools."],
        ]

        def set_cell(cell, text, bold=False, size=11):
            cell.text = ""
            p = cell.text_frame.paragraphs[0]
            run = p.add_run()
            run.text = text
            run.font.bold = bold
            run.font.size = Pt(size)

        # Header row
        for c, h in enumerate(header_data):
            if c < len(tbl.rows[0].cells):
                set_cell(tbl.rows[0].cells[c], h, bold=True, size=11)

        # Data rows
        for r, row_data in enumerate(lit_rows):
            if r + 1 < len(tbl.rows):
                for c, val in enumerate(row_data):
                    if c < len(tbl.rows[r + 1].cells):
                        set_cell(tbl.rows[r + 1].cells[c], val, size=10)

        break

# ── SLIDE 5 – Methodology ─────────────────────────────────────────────────────

s5 = prs.slides[4]
fix_date(s5)
body_ph5 = get_placeholder(s5, 1)
if body_ph5:
    fill_body(body_ph5, [
        {"t": "Microservices Architecture – 9 Independent Services", "b": True, "s": 22},
        {"t": ""},
        {"t": "API Gateway (8000)  →  Data Service (8001)  →  SQLite DB", "s": 17},
        {"t": "Forecaster (8002)   →  ARIMA | SARIMA | Holt-Winters | RF | GB | Ensemble", "s": 17},
        {"t": "Route Optimizer (8003)  →  Nearest Neighbour + 2-opt Local Search", "s": 17},
        {"t": "Anomaly Detector (8004)  →  Isolation Forest + Z-score Analysis", "s": 17},
        {"t": "Affinity Analyzer (8005)  →  Market Basket: Lift · Confidence · Support", "s": 17},
        {"t": "Event Simulator (8006)  →  Normal | Flash Sale (3×) | Supply Delay", "s": 17},
        {"t": "AI Chatbot (8020)  →  LangChain + LangGraph + Gemini 2.0 Flash (8 tools)", "s": 17},
        {"t": "MCP Server (8010)  →  FastMCP: 12 tools for Claude AI integration", "s": 17},
        {"t": ""},
        {"t": "Tech Stack:  FastAPI · Python 3.11 · SQLite · scikit-learn · statsmodels · React + Vite · Docker Compose", "b": True, "s": 16},
    ])

# ── SLIDE 6 – Execution (Core Services) ──────────────────────────────────────

s6 = prs.slides[5]
# Fix title
title_ph6 = get_placeholder(s6, 0)
if title_ph6:
    set_text(title_ph6, "Execution – Core Analytical Services", size=28, bold=True, color=WHITE)
fix_date(s6)

body_ph6 = get_placeholder(s6, 1)
if body_ph6:
    fill_body(body_ph6, [
        {"t": "Data Service", "b": True, "s": 20},
        {"t": "Serves orders, inventory, KPIs, alerts, and staff metrics from SQLite via 6 endpoint groups.", "l": 1, "s": 16},
        {"t": "Forecaster Service", "b": True, "s": 20},
        {"t": "5 algorithms + ensemble with auto model selection based on validation RMSE. /forecast/compare returns side-by-side predictions.", "l": 1, "s": 16},
        {"t": "Route Optimizer", "b": True, "s": 20},
        {"t": "NN heuristic seeds the tour; 2-opt iteratively swaps edge pairs until no improvement. Achieves 43.9% distance reduction.", "l": 1, "s": 16},
        {"t": "Anomaly Detector", "b": True, "s": 20},
        {"t": "Isolation Forest (orders) flags top 5% outliers by value/items/time. Z-score (±2σ) flags inventory & staff deviations.", "l": 1, "s": 16},
        {"t": "Affinity Analyzer", "b": True, "s": 20},
        {"t": "Pairwise co-purchase lift for 150 SKUs. Top pairs used for warehouse layout co-location recommendations.", "l": 1, "s": 16},
        {"t": "Event Simulator", "b": True, "s": 20},
        {"t": "3 scenario types: Normal baseline, Flash Sale (3× volume spike), Supply Delay (extended fulfillment times).", "l": 1, "s": 16},
    ])

# ── SLIDE 7 – Results & Analysis ─────────────────────────────────────────────

s7 = prs.slides[6]
fix_date(s7)
body_ph7 = get_placeholder(s7, 1)
if body_ph7:
    fill_body(body_ph7, [
        {"t": "Route Optimization", "b": True, "s": 20},
        {"t": "43.9% distance reduction on 5-stop routes (330m → 185m). Consistent 40–44% gains across 3–12 stops.", "l": 1, "s": 17},
        {"t": ""},
        {"t": "Demand Forecasting (14-day horizon, 10 SKUs)", "b": True, "s": 20},
        {"t": "Ensemble model achieves best RMSE: 3.18 units/day — 24.5% better than ARIMA alone.", "l": 1, "s": 17},
        {"t": ""},
        {"t": "KPI Dashboard", "b": True, "s": 20},
        {"t": "1,000 orders · 150 SKUs · ₹82,156 total revenue · 69.5% on-time rate · 119 active alerts (67 critical) · Avg. fulfillment: 17.7 min", "l": 1, "s": 17},
        {"t": ""},
        {"t": "Anomaly Detection", "b": True, "s": 20},
        {"t": "85% precision on 50 flagged order anomalies. 22 critically low-stock SKUs identified — 90.9% agreement with KPI count.", "l": 1, "s": 17},
        {"t": ""},
        {"t": "API Performance", "b": True, "s": 20},
        {"t": "All endpoints respond < 200ms avg. Forecaster (ARIMA): 145ms · Route optimizer (5 stops): 12ms · KPIs: 18ms", "l": 1, "s": 17},
    ])

# ── SLIDE 8 – Execution (AI / Chatbot / MCP) ─────────────────────────────────

s8 = prs.slides[7]
title_ph8 = get_placeholder(s8, 0)
if title_ph8:
    set_text(title_ph8, "Execution – AI Chatbot & MCP Integration", size=28, bold=True, color=WHITE)
fix_date(s8)

body_ph8 = get_placeholder(s8, 1)
if body_ph8:
    fill_body(body_ph8, [
        {"t": "AI Chatbot (LangChain + LangGraph + Gemini 2.0 Flash)", "b": True, "s": 20},
        {"t": "8 specialized tools: get_kpis, get_orders, get_inventory, forecast_demand, optimize_route, detect_anomalies, get_affinities, run_simulation", "l": 1, "s": 16},
        {"t": "93.3% tool-selection accuracy (28/30 queries). Avg. response: 1.8s including tool invocation.", "l": 1, "s": 16},
        {"t": "Multi-turn LangGraph state machine: chained tool calls (e.g., detect anomaly → forecast flagged SKU).", "l": 1, "s": 16},
        {"t": ""},
        {"t": "MCP Server (FastMCP – 12 tools)", "b": True, "s": 20},
        {"t": "Exposes analytics as first-class MCP tools for Claude AI: forecast_demand, optimize_picking_route, detect_order_anomalies, detect_inventory_anomalies, detect_staff_anomalies, get_product_affinities, get_colocation_recommendations, run_simulation, get_dashboard_kpis, get_low_stock_items + 2 more.", "l": 1, "s": 15},
        {"t": ""},
        {"t": "Real-Time Dashboard (React + Vite)", "b": True, "s": 20},
        {"t": "KPI strip · Warehouse grid · Orders table with status · Anomaly cards · Forecast charts · Route optimizer panel", "l": 1, "s": 16},
    ])

# ── SLIDE 9 – Conclusions & Adoption Strategy ────────────────────────────────

s9 = prs.slides[8]
title_ph9 = get_placeholder(s9, 0)
if title_ph9:
    set_text(title_ph9, "Conclusions & Adoption Strategy", size=28, bold=True, color=WHITE)
fix_date(s9)

body_ph9 = get_placeholder(s9, 1)
if body_ph9:
    fill_body(body_ph9, [
        {"t": "Conclusions", "b": True, "s": 21},
        {"t": "✔  43.9% route efficiency gain over naive assignment — validates 2-opt effectiveness at warehouse scale.", "s": 17},
        {"t": "✔  Ensemble forecasting reduces RMSE by 24.5%; auto-selection removes manual model tuning.", "s": 17},
        {"t": "✔  Real-time anomaly detection with 85% precision — operationally deployable without false-alarm overload.", "s": 17},
        {"t": "✔  Chatbot (93.3% tool accuracy) proves conversational AI is viable for ops teams without technical expertise.", "s": 17},
        {"t": ""},
        {"t": "How It Will Be Adopted", "b": True, "s": 21},
        {"t": "Phase 1 – Pilot (Month 1–2):  Deploy via Docker Compose at a single dark store node; connect to live WMS order feed.", "s": 17},
        {"t": "Phase 2 – Integration (Month 3–4):  REST API connectors to existing WMS (Manhattan, Blue Yonder, SAP EWM) for real order data.", "s": 17},
        {"t": "Phase 3 – Onboarding (Month 4–5):  Train ops teams on the chatbot interface; replace manual dashboard reviews with NL queries.", "s": 17},
        {"t": "Phase 4 – Scale-Out (Month 6+):  Migrate to Kubernetes; multi-store federated deployment; real-time Kafka ingestion pipeline.", "s": 17},
    ])

# ── SLIDE 10 – Project Outcomes ───────────────────────────────────────────────

s10 = prs.slides[9]
fix_date(s10)
body_ph10 = get_placeholder(s10, 1)
if body_ph10:
    fill_body(body_ph10, [
        {"t": "Deliverables Achieved", "b": True, "s": 21},
        {"t": "9 fully functional microservices deployed via Docker Compose", "l": 1, "s": 17},
        {"t": "43.9% route optimization improvement demonstrated", "l": 1, "s": 17},
        {"t": "Multi-model demand forecasting engine with auto model selection", "l": 1, "s": 17},
        {"t": "AI chatbot — 93.3% tool accuracy, 8 operational tools, multi-turn support", "l": 1, "s": 17},
        {"t": "FastMCP server with 12 tools for Claude AI (Model Context Protocol)", "l": 1, "s": 17},
        {"t": "Real-time React dashboard — KPI strip, warehouse grid, anomaly cards", "l": 1, "s": 17},
        {"t": "20+ REST API endpoints; fully OpenAPI-documented", "l": 1, "s": 17},
        {"t": ""},
        {"t": "Academic Outcome", "b": True, "s": 21},
        {"t": "Project Report submitted to NMIT / VTU as per guidelines", "l": 1, "s": 17},
        {"t": "Research Paper drafted for IEEE conference submission (Smart Systems & AI track)", "l": 1, "s": 17},
    ])

# ── SAVE ──────────────────────────────────────────────────────────────────────

prs.save(OUT)
print(f"Presentation saved → {OUT}")
