"""LangChain-powered AI Chatbot for DarkStore Analytics Platform."""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
import httpx
import os
import json

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

# Configuration
GATEWAY_URL = os.getenv("GATEWAY_URL", "http://localhost:8000")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

app = FastAPI(
    title="DarkStore AI Chatbot",
    description="LangChain-powered chatbot for darkstore analytics (Groq llama-3.3-70b-versatile)",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("DASHBOARD_ORIGIN", "http://localhost:3000")],
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type"],
)


# ==================== API Client ====================

def sync_api_call(method: str, path: str, json_data: dict = None, params: dict = None) -> str:
    """Synchronous API call for LangChain tools."""
    url = f"{GATEWAY_URL}{path}"
    try:
        with httpx.Client(timeout=60.0) as client:
            if method == "GET":
                response = client.get(url, params=params)
            else:
                response = client.post(url, json=json_data, params=params)

            if response.status_code >= 400:
                return json.dumps({"error": f"API error: {response.status_code}"})

            return json.dumps(response.json(), indent=2)
    except Exception as e:
        return json.dumps({"error": str(e)})


# ==================== LangChain Tools ====================

@tool
def get_kpis() -> str:
    """Get summary KPIs including order counts, on-time rate, revenue, and alerts."""
    return sync_api_call("GET", "/api/v1/data/kpis")


@tool
def get_low_stock(limit: int = 20) -> str:
    """Get items with low stock levels and reorder recommendations.

    Args:
        limit: Maximum number of items to return
    """
    return sync_api_call("GET", "/api/v1/data/inventory/low-stock", params={"limit": limit})


@tool
def forecast_demand(sku_id: str, forecast_days: int = 14) -> str:
    """Forecast demand for a specific SKU.

    Args:
        sku_id: The SKU identifier (e.g., 'SKU01000')
        forecast_days: Number of days to forecast
    """
    return sync_api_call("POST", "/api/v1/forecast/sku", json_data={
        "sku_id": sku_id,
        "forecast_days": forecast_days,
        "mode": "auto"
    })


@tool
def optimize_route(pick_list: str) -> str:
    """Optimize the picking route for shelf locations.

    Args:
        pick_list: Comma-separated shelf locations (e.g., 'A05-3,B12-2,C03-1')
    """
    locations = [loc.strip() for loc in pick_list.split(",")]
    return sync_api_call("POST", "/api/v1/routes/optimize", json_data={
        "pick_list": locations,
        "method": "nn+2opt"
    })


@tool
def detect_anomalies(anomaly_type: str = "orders") -> str:
    """Detect anomalies in operations.

    Args:
        anomaly_type: Type of anomalies to detect - 'orders', 'inventory', or 'staff'
    """
    if anomaly_type == "orders":
        return sync_api_call("POST", "/api/v1/anomalies/orders", json_data={"contamination": 0.05})
    elif anomaly_type == "inventory":
        return sync_api_call("GET", "/api/v1/anomalies/inventory")
    elif anomaly_type == "staff":
        return sync_api_call("GET", "/api/v1/anomalies/staff")
    else:
        return json.dumps({"error": "Invalid anomaly type. Use 'orders', 'inventory', or 'staff'"})


@tool
def get_product_pairs(top_n: int = 10) -> str:
    """Get frequently co-purchased product pairs.

    Args:
        top_n: Number of top pairs to return
    """
    return sync_api_call("GET", "/api/v1/affinity/pairs", params={"top_n": top_n, "min_lift": 1.0})


@tool
def get_alerts(limit: int = 20) -> str:
    """Get active alerts sorted by severity.

    Args:
        limit: Maximum number of alerts to return
    """
    return sync_api_call("GET", "/api/v1/data/alerts", params={"limit": limit})


@tool
def get_staff_performance() -> str:
    """Get staff performance metrics including orders completed, fulfillment times, and delay rates."""
    return sync_api_call("GET", "/api/v1/data/staff/performance")


# Tool list
tools = [
    get_kpis,
    get_low_stock,
    forecast_demand,
    optimize_route,
    detect_anomalies,
    get_product_pairs,
    get_alerts,
    get_staff_performance,
]


# ==================== Agent Setup ====================

SYSTEM_PROMPT = """You are an AI assistant for a DarkStore (dark warehouse) operations platform.
You help warehouse managers and analysts with:

1. **Operational Monitoring**: KPIs, alerts, and real-time status
2. **Demand Forecasting**: Predict future demand for SKUs
3. **Route Optimization**: Optimize picking routes in the warehouse
4. **Anomaly Detection**: Identify unusual patterns in orders, inventory, or staff
5. **Product Affinity**: Find frequently co-purchased items
6. **Inventory Management**: Track low stock and reorder needs

When answering:
- Be concise but informative
- Use actual data from the tools when available
- Provide actionable insights
- If data shows issues (delays, low stock, anomalies), highlight them
- Format numbers nicely (e.g., percentages, currency)

Available SKU format: SKU01000 to SKU01149
Shelf location format: A05-3 (Aisle A, Bay 05, Shelf 3)
"""

def create_agent():
    """Create the LangGraph agent with Groq."""
    if not GROQ_API_KEY:
        return None

    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0,
        groq_api_key=GROQ_API_KEY
    )

    agent = create_react_agent(llm, tools, prompt=SYSTEM_PROMPT)
    return agent


def create_llm():
    """Create a direct LLM (no tools) for context-aware responses."""
    if not GROQ_API_KEY:
        return None
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0,
        groq_api_key=GROQ_API_KEY
    )


# Global instances
agent_graph = None
direct_llm = None

# Conversation history storage (in-memory, per-session)
conversation_histories = {}


# ==================== API Endpoints ====================

class ChatRequest(BaseModel):
    message: str = Field(..., description="User message")
    session_id: str = Field(default="default", description="Session ID for conversation history")
    context: Optional[dict] = Field(default=None, description="Dashboard context (KPIs, alerts, stock, orders)")


class ChatResponse(BaseModel):
    response: str
    session_id: str


@app.on_event("startup")
async def startup():
    global agent_graph, direct_llm
    agent_graph = create_agent()
    direct_llm = create_llm()
    if agent_graph is None:
        print("WARNING: GROQ_API_KEY not set. Chatbot will not function.")


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "chatbot",
        "agent_ready": agent_graph is not None,
        "model": "llama-3.3-70b-versatile"
    }


def _format_context(ctx: dict) -> str:
    """Format dashboard context into a concise text summary for the LLM."""
    parts = []
    kpis = ctx.get("kpis")
    if kpis:
        parts.append(
            f"KPIs: {kpis.get('total_orders_today', '?')} orders today, "
            f"on-time {kpis.get('on_time_rate', '?')}%, "
            f"backlog {kpis.get('backlog', '?')}, "
            f"avg fulfillment {kpis.get('avg_fulfillment_minutes', '?')} min, "
            f"revenue ₹{kpis.get('revenue_today', '?')}, "
            f"{kpis.get('active_alerts', '?')} alerts ({kpis.get('critical_alerts', '?')} critical)"
        )
    orders = ctx.get("order_summary")
    if orders:
        parts.append(
            f"Orders: {orders.get('total', 0)} total — "
            f"{orders.get('pending', 0)} pending, {orders.get('picking', 0)} picking, "
            f"{orders.get('packing', 0)} packing, {orders.get('delivered', 0)} delivered"
        )
    alerts = ctx.get("alerts")
    if alerts:
        top = alerts[:5]
        alert_str = "; ".join(f"[{a.get('severity', '?')}] {a.get('message', '')}" for a in top)
        parts.append(f"Top alerts: {alert_str}")
    low = ctx.get("low_stock_items")
    if low:
        count = ctx.get("low_stock_count", len(low))
        items_str = ", ".join(f"{i.get('sku_id')} ({i.get('current_stock')} units)" for i in low[:5])
        parts.append(f"Low stock ({count} items): {items_str}")
    return "\n".join(parts)[:2000]


def _live_fetch(tool_name: str) -> Optional[str]:
    """Try to call a backend API tool directly for data the context doesn't have."""
    try:
        tool_map = {t.name: t for t in tools}
        if tool_name in tool_map:
            result = tool_map[tool_name].invoke({} if tool_name != "get_product_pairs" else {"top_n": 10})
            return result
    except Exception:
        pass
    return None


def _fallback_response(message: str, ctx: Optional[dict]) -> str:
    """Generate a smart response using context + live API calls when AI is unavailable."""
    msg_lower = message.lower()

    # ---- Affinity / co-purchase queries → fetch live from API ----
    if any(w in msg_lower for w in ["bought with", "affinity", "pair", "co-purchase", "together", "bundle"]):
        raw = _live_fetch("get_product_pairs")
        if raw:
            try:
                data = json.loads(raw)
                pairs = data.get("pairs", data) if isinstance(data, dict) else data
                if isinstance(pairs, list) and pairs:
                    # Try to find specific product mentions
                    search_terms = [w for w in msg_lower.replace("show", "").replace("products", "").replace("bought", "").replace("with", "").split() if len(w) > 2]
                    matched = []
                    for p in pairs[:20]:
                        name_a = p.get("product_a", p.get("sku_a", "")).lower()
                        name_b = p.get("product_b", p.get("sku_b", "")).lower()
                        if any(t in name_a or t in name_b for t in search_terms):
                            matched.append(p)
                    show = matched[:5] if matched else pairs[:5]
                    lines = []
                    for p in show:
                        a = p.get("product_a", p.get("sku_a", "?"))
                        b = p.get("product_b", p.get("sku_b", "?"))
                        lift = p.get("lift", 0)
                        co = p.get("co_occurrences", "?")
                        lines.append(f"• {a} × {b}  (lift: {lift:.2f}, {co} co-purchases)")
                    header = "Matching product pairs:" if matched else "Top co-purchased pairs:"
                    return f"{header}\n" + "\n".join(lines)
            except (json.JSONDecodeError, TypeError):
                pass
        return "Could not fetch affinity data. Try the Affinity panel (section 08) for pairwise analysis."

    # ---- Forecast queries → direct API call ----
    if any(w in msg_lower for w in ["forecast", "predict", "demand", "future"]):
        # Extract SKU if mentioned
        import re
        sku_match = re.search(r'sku\d{4,}', msg_lower)
        if sku_match:
            sku = sku_match.group().upper()
            raw = sync_api_call("POST", "/api/v1/forecast/sku", json_data={"sku_id": sku, "forecast_days": 7, "mode": "auto"})
            try:
                data = json.loads(raw)
                if "error" not in data:
                    return (
                        f"Forecast for {sku} ({data.get('product_name', '?')}):\n"
                        f"• Model: {data.get('model_used', '?')}\n"
                        f"• Trend: {data.get('trend', '?')}\n"
                        f"• Avg daily demand: {data.get('avg_forecast_daily', '?')}\n"
                        f"• Stock: {data.get('current_stock', '?')} / reorder at {data.get('reorder_threshold', '?')}\n"
                        f"• Reorder needed: {'Yes' if data.get('needs_reorder') else 'No'}"
                    )
            except (json.JSONDecodeError, TypeError):
                pass
        return "Specify a SKU for forecast (e.g., 'Forecast SKU01042 for 14 days'). Use the Forecast panel (section 04) for charts."

    # ---- Staff queries → direct API call ----
    if any(w in msg_lower for w in ["staff", "picker", "employee", "worker", "performance", "delay"]):
        raw = _live_fetch("get_staff_performance")
        if raw:
            try:
                data = json.loads(raw)
                staff = data.get("staff", [])
                if staff:
                    lines = []
                    for s in staff[:6]:
                        status = "⚠️" if s.get("delay_rate", 0) > 10 else "✓"
                        lines.append(f"• {status} {s.get('name', '?')} — {s.get('orders_per_hour', '?')} o/h, {s.get('delay_rate', '?')}% delay")
                    return f"Staff performance ({len(staff)} total):\n" + "\n".join(lines)
            except (json.JSONDecodeError, TypeError):
                pass

    # ---- Route queries → extract shelf locations and optimize ----
    if any(w in msg_lower for w in ["route", "optimize", "path", "pick"]):
        import re
        shelves = re.findall(r'[A-Za-z]\d{1,3}-\d{1,2}', message)
        if shelves:
            pick_csv = ",".join(shelves)
            raw = sync_api_call("POST", "/api/v1/routes/optimize", json_data={
                "pick_list": shelves, "method": "nn+2opt"
            })
            try:
                data = json.loads(raw)
                if "error" not in data:
                    ordered = data.get("optimized_route", data.get("route", shelves))
                    dist = data.get("total_distance", data.get("distance", "?"))
                    method = data.get("method", "nn+2opt")
                    savings = data.get("savings_pct", None)
                    lines = [f"Optimized route ({method}):"]
                    lines.append(" → ".join(ordered))
                    lines.append(f"Total distance: {dist}")
                    if savings is not None:
                        lines.append(f"Savings: {savings}%")
                    return "\n".join(lines)
            except (json.JSONDecodeError, TypeError):
                pass
            return f"Route optimization failed for shelves: {', '.join(shelves)}. Try the Route Optimizer panel (section 03)."
        return "Specify shelf locations to optimize. Example: 'Optimize route A05-3, B12-2, C03-1'"

    # ---- Context-based responses for common queries ----
    if not ctx:
        return "I can answer questions about KPIs, alerts, stock, orders, forecasts, staff, and product affinity. Try asking about a specific topic!"

    summary = _format_context(ctx)

    if any(w in msg_lower for w in ["kpi", "status", "how", "overview", "summary", "hello", "hi"]):
        return f"Dashboard summary:\n\n{summary}"
    if any(w in msg_lower for w in ["alert", "issue", "problem", "warning"]):
        alerts = ctx.get("alerts", [])
        if alerts:
            lines = [f"• [{a.get('severity', '?')}] {a.get('message', '')}" for a in alerts[:5]]
            return f"Active alerts:\n" + "\n".join(lines) + f"\n\nTotal: {ctx.get('kpis', {}).get('active_alerts', '?')} alerts ({ctx.get('kpis', {}).get('critical_alerts', '?')} critical)"
        return "No alert data available."
    if any(w in msg_lower for w in ["stock", "inventory", "reorder", "low"]):
        items = ctx.get("low_stock_items", [])
        if items:
            lines = [f"• {i.get('sku_id')} — {i.get('product_name', '?')}: {i.get('current_stock')} units" for i in items[:7]]
            return f"Low stock ({ctx.get('low_stock_count', len(items))}):\n" + "\n".join(lines)
        return "No low stock data available."
    if any(w in msg_lower for w in ["order", "pending", "backlog", "deliver"]):
        orders = ctx.get("order_summary")
        if orders:
            return (
                f"Orders: {orders.get('total', 0)} total\n"
                f"• Pending: {orders.get('pending', 0)}\n"
                f"• Picking: {orders.get('picking', 0)}\n"
                f"• Packing: {orders.get('packing', 0)}\n"
                f"• Delivered: {orders.get('delivered', 0)}"
            )

    return f"Dashboard summary:\n\n{summary}"


@app.post("/api/v1/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Send a message to the chatbot and get a response."""
    import asyncio

    # No API key at all → template fallback
    if agent_graph is None and direct_llm is None:
        fallback = _fallback_response(request.message, request.context)
        return ChatResponse(response=fallback, session_id=request.session_id)

    # Get or create conversation history
    if request.session_id not in conversation_histories:
        conversation_histories[request.session_id] = []
    chat_history = conversation_histories[request.session_id]

    try:
        # When dashboard context is provided, use fast direct LLM (no tool calls)
        # This is much faster than the agent which makes HTTP calls to backend services
        if request.context and direct_llm is not None:
            ctx_summary = _format_context(request.context)
            system_msg = (
                f"{SYSTEM_PROMPT}\n\n"
                f"[LIVE DASHBOARD DATA]\n{ctx_summary}\n\n"
                "Use this data to answer the user's question directly. "
                "Be concise and highlight any issues or actionable insights."
            )

            from langchain_core.messages import SystemMessage
            recent_history = chat_history[-10:] if len(chat_history) > 10 else chat_history
            messages = [SystemMessage(content=system_msg)] + recent_history + [HumanMessage(content=request.message)]

            loop = asyncio.get_event_loop()
            result = await asyncio.wait_for(
                loop.run_in_executor(None, lambda: direct_llm.invoke(messages)),
                timeout=8.0
            )
            response_text = result.content

        # No context → use full agent with tools (slower, but can fetch its own data)
        elif agent_graph is not None:
            user_content = request.message
            recent_history = chat_history[-10:] if len(chat_history) > 10 else chat_history
            messages = recent_history + [HumanMessage(content=user_content)]

            loop = asyncio.get_event_loop()
            result = await asyncio.wait_for(
                loop.run_in_executor(None, lambda: agent_graph.invoke({"messages": messages})),
                timeout=25.0
            )
            response_text = result["messages"][-1].content

        else:
            # Shouldn't reach here, but just in case
            return ChatResponse(
                response=_fallback_response(request.message, request.context),
                session_id=request.session_id
            )

        # Update conversation history
        chat_history.append(HumanMessage(content=request.message))
        chat_history.append(AIMessage(content=response_text))
        if len(chat_history) > 20:
            chat_history = chat_history[-20:]
        conversation_histories[request.session_id] = chat_history

        return ChatResponse(response=response_text, session_id=request.session_id)

    except asyncio.TimeoutError:
        fallback = _fallback_response(request.message, request.context)
        return ChatResponse(
            response=f"{fallback}\n\n(AI timed out — showing data summary instead)",
            session_id=request.session_id
        )

    except Exception as e:
        error_str = str(e).lower()
        if any(k in error_str for k in ["429", "rate", "quota", "resource_exhausted", "exceeded"]):
            fallback = _fallback_response(request.message, request.context)
            return ChatResponse(
                response=f"{fallback}\n\n(AI rate limited — showing data summary)",
                session_id=request.session_id
            )
        # Any other error → graceful fallback, never crash
        fallback = _fallback_response(request.message, request.context)
        return ChatResponse(
            response=f"{fallback}\n\n(AI temporarily unavailable)",
            session_id=request.session_id
        )


@app.delete("/api/v1/chat/{session_id}")
async def clear_history(session_id: str):
    """Clear conversation history for a session."""
    if session_id in conversation_histories:
        del conversation_histories[session_id]
    return {"message": f"History cleared for session {session_id}"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8020)
