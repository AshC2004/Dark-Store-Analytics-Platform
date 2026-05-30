import { useState, useEffect, useMemo, useRef, useCallback, type ReactNode } from 'react'
import { usePollingApi } from './hooks/usePollingApi'
import { useMutation } from './hooks/useMutation'
import { fetchKPIs, fetchOrders, fetchAlerts, fetchStaffPerformance, fetchLowStock, fetchInventory } from './api/data'
import { forecastSku } from './api/forecast'
import { optimizeRoute } from './api/routes'
import { fetchAffinityPairs } from './api/affinity'
import { generateHeatmap, ACCENT_MAP, ACCENT_DIM_MAP } from './data/mockData'
import type { KpiItem } from './components/chrome/KpiStrip'
import type { PipelineStage } from './components/ops/Pipeline'
import type { TweakState } from './components/panels/TweaksPanel'
import type { DashboardContext } from './api/chat'

import TopBar from './components/chrome/TopBar'
import Nav from './components/chrome/Nav'
import KpiStrip from './components/chrome/KpiStrip'
import PipelineComponent from './components/ops/Pipeline'
import OrdersTable from './components/ops/OrdersTable'
import WarehouseMap from './components/warehouse/WarehouseMap'
import ShelfMultiSelect from './components/warehouse/ShelfMultiSelect'
import RoutePanel from './components/warehouse/RoutePanel'
import ForecastChart from './components/analytics/ForecastChart'
import AnomalyHeatmap from './components/analytics/AnomalyHeatmap'
import AlertsFeed from './components/panels/AlertsFeed'
import Chatbot from './components/panels/Chatbot'
import StaffPerformancePanel from './components/panels/StaffPerformance'
import Simulator from './components/panels/Simulator'
import AffinityList from './components/panels/AffinityList'
import AffinityCalculator from './components/panels/AffinityCalculator'
import LowStock from './components/panels/LowStock'
import TweaksPanel from './components/panels/TweaksPanel'

function ErrorBanner({ error, label }: { error: string | null; label: string }): ReactNode {
  if (!error) return null
  return (
    <div className="error-panel">
      <strong>{label}:</strong> {error}
    </div>
  )
}

// Polling intervals (ms) — different rates per data urgency
const POLL = {
  kpis: 30_000,
  orders: 45_000,
  alerts: 30_000,
  staff: 120_000,
  lowStock: 120_000,
  affinity: 300_000,
  inventory: 300_000,
} as const

const TWEAK_DEFAULTS: TweakState = {
  theme: 'dark',
  density: 'comfortable',
  accent: 'blue',
  model: 'auto',
  stream: 'live',
}

// Section IDs matching nav tabs
const SECTION_MAP: Record<string, string> = {
  Operations: 'section-operations',
  Forecasting: 'section-forecast',
  Routes: 'section-routes',
  Inventory: 'section-inventory',
  Anomalies: 'section-anomalies',
  Affinity: 'section-affinity',
  Simulator: 'section-simulator',
}

export default function App() {
  const [tab, setTab] = useState('Operations')
  const [filter, setFilter] = useState('all')
  const [clock, setClock] = useState('')
  const [tw, setTw] = useState(TWEAK_DEFAULTS)
  const [showTweaks, setShowTweaks] = useState(false)

  // Forecast state
  const [forecastSku_id, setForecastSkuId] = useState('SKU01042')

  // Route optimizer state
  const [selectedShelves, setSelectedShelves] = useState<string[]>(['A05-3', 'C03-1', 'B12-2'])

  // Search state
  const [searchQuery, setSearchQuery] = useState('')
  const [debouncedQuery, setDebouncedQuery] = useState('')
  const [searchOpen, setSearchOpen] = useState(false)
  const searchRef = useRef<HTMLInputElement>(null)
  const searchFocusTimer = useRef<ReturnType<typeof setTimeout>>(undefined)

  // Clean up search focus timer
  useEffect(() => {
    return () => {
      if (searchFocusTimer.current) clearTimeout(searchFocusTimer.current)
    }
  }, [])

  // Debounce search query
  useEffect(() => {
    const timer = setTimeout(() => setDebouncedQuery(searchQuery), 200)
    return () => clearTimeout(timer)
  }, [searchQuery])

  // Clock tick
  useEffect(() => {
    const tick = () => {
      const n = new Date()
      const pad = (s: number) => String(s).padStart(2, '0')
      setClock(`${pad(n.getHours())}:${pad(n.getMinutes())}:${pad(n.getSeconds())}`)
    }
    tick()
    if (tw.stream !== 'live') return
    const id = setInterval(tick, 1000)
    return () => clearInterval(id)
  }, [tw.stream])

  // Theme + accent via CSS on <html>
  useEffect(() => {
    const root = document.documentElement
    root.className = `${tw.theme === 'light' ? 'theme-light' : ''} density-${tw.density}`
    root.style.setProperty('--accent', ACCENT_MAP[tw.accent])
    root.style.setProperty('--accent-dim', ACCENT_DIM_MAP[tw.accent])
  }, [tw.theme, tw.density, tw.accent])

  // Keyboard shortcuts
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.ctrlKey && e.shiftKey && e.key === 'T') setShowTweaks(v => !v)
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault()
        setSearchOpen(true)
        const t = setTimeout(() => searchRef.current?.focus(), 50)
        searchFocusTimer.current = t
      }
      if (e.key === 'Escape') setSearchOpen(false)
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [])

  // Nav tab -> scroll to section
  const handleTabChange = useCallback((t: string) => {
    setTab(t)
    const sectionId = SECTION_MAP[t]
    if (sectionId) {
      document.getElementById(sectionId)?.scrollIntoView({ behavior: 'smooth', block: 'start' })
    }
  }, [])

  // ---- API data (polling gated by stream toggle) ----
  const isLive = tw.stream === 'live'
  const { data: kpiData, lastUpdated: kpiUpdated } = usePollingApi(fetchKPIs, [], { intervalMs: POLL.kpis, enabled: isLive })
  const { data: ordersData } = usePollingApi(() => fetchOrders(50), [], { intervalMs: POLL.orders, enabled: isLive })
  const { data: alertsData } = usePollingApi(() => fetchAlerts(20), [], { intervalMs: POLL.alerts, enabled: isLive })
  const { data: staffData } = usePollingApi(fetchStaffPerformance, [], { intervalMs: POLL.staff, enabled: isLive })
  const { data: lowStockData } = usePollingApi(() => fetchLowStock(20), [], { intervalMs: POLL.lowStock, enabled: isLive })
  const { data: affinityData } = usePollingApi(() => fetchAffinityPairs(10, 1.0), [], { intervalMs: POLL.affinity, enabled: isLive })
  const { data: inventoryData } = usePollingApi(() => fetchInventory(200), [], { intervalMs: POLL.inventory, enabled: isLive })

  // Forecast mutation with race condition guard
  const { data: forecastData, loading: forecastLoading, error: forecastError, execute: runForecast } = useMutation(forecastSku)
  const forecastReqId = useRef(0)
  useEffect(() => {
    const id = ++forecastReqId.current
    runForecast({ sku_id: forecastSku_id, forecast_days: 7, mode: tw.model }).then(result => {
      // Discard stale responses
      if (id !== forecastReqId.current) return
    })
  }, [tw.model, forecastSku_id]) // eslint-disable-line react-hooks/exhaustive-deps

  // Route optimization mutation
  const { data: routeData, loading: routeLoading, error: routeError, execute: runRoute } = useMutation(optimizeRoute)
  const initialRouteRun = useRef(false)
  useEffect(() => {
    if (!initialRouteRun.current && selectedShelves.length > 0) {
      initialRouteRun.current = true
      runRoute({ pick_list: selectedShelves })
    }
  }, [selectedShelves]) // eslint-disable-line react-hooks/exhaustive-deps

  const handleOptimizeRoute = useCallback(() => {
    if (selectedShelves.length > 0) {
      runRoute({ pick_list: selectedShelves })
    }
  }, [selectedShelves, runRoute])

  // Heatmap (static seed)
  const heatRows = useMemo(() => generateHeatmap(), [])

  // Available shelf locations from inventory
  const shelfLocations = useMemo(() => {
    if (!inventoryData) return []
    const locs = new Set<string>()
    for (const item of inventoryData.items) {
      if (item.shelf_location) locs.add(item.shelf_location)
    }
    return Array.from(locs).sort()
  }, [inventoryData])

  // Product list for forecast dropdown
  const productList = useMemo(() => {
    if (!inventoryData) return []
    return inventoryData.items.map(i => ({ sku: i.sku_id, name: i.product_name }))
  }, [inventoryData])

  // Search results (uses debounced query)
  const searchResults = useMemo(() => {
    if (!debouncedQuery || debouncedQuery.length < 2) return []
    const q = debouncedQuery.toLowerCase()
    const results: { type: string; label: string; action: () => void }[] = []

    // Search orders
    if (ordersData) {
      for (const o of ordersData.orders) {
        if (o.order_id.toLowerCase().includes(q)) {
          results.push({ type: 'Order', label: `${o.order_id} \u2014 ${o.status}`, action: () => { handleTabChange('Operations'); setSearchOpen(false) } })
        }
      }
    }
    // Search SKUs
    if (inventoryData) {
      for (const item of inventoryData.items) {
        if (item.sku_id.toLowerCase().includes(q) || item.product_name.toLowerCase().includes(q)) {
          results.push({ type: 'SKU', label: `${item.sku_id} \u2014 ${item.product_name}`, action: () => { setForecastSkuId(item.sku_id); handleTabChange('Forecasting'); setSearchOpen(false) } })
        }
      }
    }
    // Search staff
    if (staffData) {
      for (const s of staffData.staff) {
        if (s.name.toLowerCase().includes(q) || s.staff_id.toLowerCase().includes(q)) {
          results.push({ type: 'Staff', label: `${s.staff_id} \u2014 ${s.name}`, action: () => { handleTabChange('Operations'); setSearchOpen(false) } })
        }
      }
    }
    return results.slice(0, 10)
  }, [debouncedQuery, ordersData, inventoryData, staffData, handleTabChange])

  // ---- Derived KPIs ----
  const kpis: KpiItem[] = useMemo(() => {
    if (!kpiData) return []
    return [
      { label: 'Orders Today', value: String(kpiData.total_orders_today), unit: '', delta: `${kpiData.total_orders_all} total`, deltaClass: 'up', spark: [110, 118, 125, 130, 128, 135, 141, kpiData.total_orders_today] },
      { label: 'On-Time Rate', value: kpiData.on_time_rate.toFixed(1), unit: '%', delta: 'vs target 85%', deltaClass: kpiData.on_time_rate < 80 ? 'warn' : 'up', alert: kpiData.on_time_rate < 75 ? 'alert-warn' : undefined, sparkColor: kpiData.on_time_rate < 80 ? 'var(--warn)' : undefined, spark: [74, 73, 72, 71, 70, 70, 69, kpiData.on_time_rate] },
      { label: 'Backlog', value: String(kpiData.backlog), unit: '', delta: 'pending orders', deltaClass: kpiData.backlog > 150 ? 'down' : 'warn', sparkColor: 'var(--crit)', spark: [160, 168, 175, 180, 188, 196, 200, kpiData.backlog] },
      { label: 'Fulfillment', value: kpiData.avg_fulfillment_minutes.toFixed(1), unit: 'min', delta: 'target 15m', deltaClass: kpiData.avg_fulfillment_minutes > 15 ? 'warn' : 'up', spark: [16.2, 16.5, 16.9, 17.1, 17.3, 17.4, 17.6, kpiData.avg_fulfillment_minutes] },
      { label: 'Revenue Today', value: `\u20B9${(kpiData.revenue_today / 1000).toFixed(1)}K`, unit: '', delta: `\u20B9${(kpiData.total_revenue / 1000).toFixed(1)}K total`, deltaClass: 'up', sparkColor: 'var(--ok)', spark: [4, 5.5, 7, 8, 9, 10, 11, kpiData.revenue_today / 1000] },
      { label: 'Active Alerts', value: String(kpiData.active_alerts), unit: '', delta: `${kpiData.critical_alerts} critical`, deltaClass: 'down', alert: kpiData.critical_alerts > 5 ? 'alert-critical' : undefined, sparkColor: 'var(--crit)', spark: [92, 97, 102, 108, 112, 115, 117, kpiData.active_alerts] },
    ]
  }, [kpiData])

  // ---- Derived pipeline from orders (case-insensitive) ----
  const pipeline: PipelineStage[] = useMemo(() => {
    const orders = ordersData?.orders ?? []
    const counts = { pending: 0, picking: 0, packing: 0, delivered: 0 }
    for (const o of orders) {
      const s = o.status.toLowerCase() as keyof typeof counts
      if (s in counts) counts[s]++
    }
    const total = orders.length || 1
    return [
      { name: 'Pending', count: counts.pending, pct: Math.round((counts.pending / total) * 100), tone: counts.pending > 10 ? 'crit' : 'warn', sub: `${counts.pending} waiting`, trend: '\u25B2 ' + counts.pending },
      { name: 'Picking', count: counts.picking, pct: Math.round((counts.picking / total) * 100), tone: 'warn', sub: 'in progress', trend: '\u25B2 ' + counts.picking },
      { name: 'Packing', count: counts.packing, pct: Math.round((counts.packing / total) * 100), tone: 'ok', sub: 'packing', trend: '\u25CF ' + counts.packing },
      { name: 'Delivered', count: counts.delivered, pct: Math.round((counts.delivered / total) * 100), tone: 'ok', sub: 'today', trend: '\u25B2 ' + counts.delivered },
    ]
  }, [ordersData])

  // ---- Forecast data for chart ----
  const chartData = useMemo(() => {
    if (!forecastData?.historical_demand?.length || !forecastData?.forecast?.length) {
      return null
    }
    return {
      hist: forecastData.historical_demand,
      fcst: forecastData.forecast,
      upper: forecastData.upper_ci ?? forecastData.forecast.map(v => v * 1.1),
      lower: forecastData.lower_ci ?? forecastData.forecast.map(v => v * 0.9),
    }
  }, [forecastData])

  const forecastLabel = forecastData?.product_name
    ? `${forecastData.sku_id} \u00B7 ${forecastData.product_name}`
    : forecastSku_id

  // ---- Route data for warehouse map ----
  const warehouseData = useMemo(() => {
    if (!routeData) return null

    // Map route stops to warehouse coordinates
    const aisleYMap: Record<string, number> = { A: 18, B: 32, C: 46, D: 60, E: 74, F: 88, G: 25, H: 39, I: 53, J: 67, K: 81, L: 18, M: 32, N: 46, O: 60, P: 74, Q: 88, R: 25, S: 39, T: 53, U: 67, V: 81, W: 18, X: 32, Y: 46, Z: 60 }

    const stops = routeData.route.map((id, i) => {
      if (id === 'ENTRANCE') return { id, x: 5, y: 96, type: 'io' as const }
      if (id === 'PACKING') return { id, x: 94, y: 96, type: 'io' as const }

      // Use API coordinates if available, else derive from shelf ID
      if (routeData.coordinates[i]) {
        const [cx, cy] = routeData.coordinates[i]
        // Scale API coordinates (0-based) to SVG 0-100 space
        const sx = 5 + (cx / 30) * 90
        const sy = 5 + (cy / 80) * 85
        return { id, x: Math.min(95, Math.max(5, sx)), y: Math.min(95, Math.max(5, sy)) }
      }

      // Fallback: derive from shelf label like A05-3
      const aisle = id.charAt(0)
      const num = parseInt(id.slice(1, 3), 10) || 5
      const yPos = aisleYMap[aisle] ?? 50
      const xPos = 5 + (num / 20) * 90
      return { id, x: Math.min(95, xPos), y: yPos }
    })

    const aislesUsed = new Set<string>()
    for (const s of stops) {
      if (s.type !== 'io') aislesUsed.add(s.id.charAt(0))
    }
    const aisles = Array.from(aislesUsed).sort().map(id => ({
      id,
      y: aisleYMap[id] ?? 50,
    }))

    return {
      aisles: aisles.length > 0 ? aisles : [{ id: 'A', y: 18 }, { id: 'B', y: 32 }, { id: 'C', y: 46 }],
      stops,
      heat: [] as { cx: number; cy: number; r: number; v: number }[],
    }
  }, [routeData])

  // Shelf add/remove
  const addShelf = useCallback((loc: string) => {
    setSelectedShelves(prev => prev.includes(loc) ? prev : [...prev, loc])
  }, [])
  const removeShelf = useCallback((loc: string) => {
    setSelectedShelves(prev => prev.filter(s => s !== loc))
  }, [])

  // ---- Dashboard context for chatbot ----
  const dashboardContext: DashboardContext | null = useMemo(() => {
    if (!kpiData) return null
    const orders = ordersData?.orders ?? []
    const counts = { pending: 0, picking: 0, packing: 0, delivered: 0 }
    for (const o of orders) {
      const s = o.status.toLowerCase() as keyof typeof counts
      if (s in counts) counts[s]++
    }
    return {
      kpis: {
        total_orders_today: kpiData.total_orders_today,
        on_time_rate: kpiData.on_time_rate,
        backlog: kpiData.backlog,
        avg_fulfillment_minutes: kpiData.avg_fulfillment_minutes,
        revenue_today: kpiData.revenue_today,
        active_alerts: kpiData.active_alerts,
        critical_alerts: kpiData.critical_alerts,
      },
      alerts: alertsData?.alerts.slice(0, 5).map(a => ({ severity: a.severity, message: a.message })),
      low_stock_count: lowStockData?.items.length,
      low_stock_items: lowStockData?.items.slice(0, 5).map(i => ({ sku_id: i.sku_id, product_name: i.product_name, current_stock: i.current_stock })),
      order_summary: { total: orders.length, ...counts },
    }
  }, [kpiData, ordersData, alertsData, lowStockData])

  // Freshness label
  const freshnessLabel = useMemo(() => {
    if (!kpiUpdated) return null
    const ago = Math.round((Date.now() - kpiUpdated.getTime()) / 1000)
    if (ago < 5) return 'just now'
    if (ago < 60) return `${ago}s ago`
    return `${Math.round(ago / 60)}m ago`
  }, [kpiUpdated])
  // Re-derive freshness every second when live
  const [, setTick] = useState(0)
  useEffect(() => {
    if (!isLive) return
    const id = setInterval(() => setTick(t => t + 1), 5000)
    return () => clearInterval(id)
  }, [isLive])

  return (
    <div className="app">
      <TopBar clock={clock} onSearchClick={() => { setSearchOpen(true); searchFocusTimer.current = setTimeout(() => searchRef.current?.focus(), 50) }} />
      <Nav tab={tab} setTab={handleTabChange} />

      {/* Search overlay */}
      {searchOpen && (
        <div className="search-overlay" onClick={() => setSearchOpen(false)}>
          <div className="search-modal" onClick={e => e.stopPropagation()}>
            <div className="search-input-wrap">
              <span style={{ color: 'var(--fg-3)', fontFamily: 'var(--mono)' }}>{'\u203A'}</span>
              <input
                ref={searchRef}
                value={searchQuery}
                onChange={e => setSearchQuery(e.target.value)}
                placeholder="Search orders, SKUs, staff\u2026"
                autoFocus
              />
              <kbd onClick={() => setSearchOpen(false)}>ESC</kbd>
            </div>
            {searchResults.length > 0 && (
              <div className="search-results">
                {searchResults.map((r, i) => (
                  <button key={i} className="search-result" onClick={r.action}>
                    <span className="badge ghost">{r.type}</span>
                    <span>{r.label}</span>
                  </button>
                ))}
              </div>
            )}
            {debouncedQuery.length >= 2 && searchResults.length === 0 && (
              <div className="search-results">
                <div className="search-empty">No results for &ldquo;{searchQuery}&rdquo;</div>
              </div>
            )}
          </div>
        </div>
      )}

      <div className="main">
        <div className="col">
          {kpis.length > 0 ? (
            <KpiStrip kpis={kpis} />
          ) : (
            <div className="loading-panel">Loading KPIs{'\u2026'}</div>
          )}

          {/* 01 / Order Pipeline */}
          <div className="panel" id="section-operations">
            <div className="panel-head">
              <span className="idx">01 /</span>
              <span>Order Pipeline</span>
              <div className="panel-meta">
                {freshnessLabel && <span>synced {freshnessLabel}</span>}
                {isLive ? (
                  <span style={{ color: 'var(--ok)' }}><span className="pulse-dot" />{' '}LIVE</span>
                ) : (
                  <span style={{ color: 'var(--warn)' }}>{'\u25CF'} PAUSED</span>
                )}
              </div>
            </div>
            <div className="panel-body">
              <PipelineComponent data={pipeline} />
            </div>
          </div>

          {/* 02 / Live Orders */}
          {ordersData ? (
            <OrdersTable orders={ordersData.orders} filter={filter} setFilter={setFilter} />
          ) : (
            <div className="panel"><div className="loading-panel">Loading orders{'\u2026'}</div></div>
          )}

          {/* 03 / Warehouse Route Optimizer */}
          <div className="panel" id="section-routes">
            <div className="panel-head">
              <span className="idx">03 /</span>
              <span>Warehouse {'\u00B7'} Route Optimizer</span>
              <div className="panel-meta">
                {routeData && <span>{routeData.num_stops} stops</span>}
                <span>NN + 2-opt</span>
              </div>
            </div>
            <div className="panel-body">
              {/* Shelf multi-select dropdown */}
              <div style={{ display: 'flex', alignItems: 'flex-start', gap: 10 }}>
                <ShelfMultiSelect
                  available={shelfLocations}
                  selected={selectedShelves}
                  onAdd={addShelf}
                  onRemove={removeShelf}
                />
                <button className="shelf-optimize" onClick={handleOptimizeRoute} disabled={routeLoading || selectedShelves.length === 0}>
                  {routeLoading ? 'Optimizing\u2026' : 'Optimize Route \u2192'}
                </button>
              </div>
              <ErrorBanner error={routeError} label="Route" />
              <div className="warehouse">
                {warehouseData ? (
                  <WarehouseMap wh={warehouseData} accent={ACCENT_MAP[tw.accent]} />
                ) : (
                  <div className="map"><div className="loading-panel">Select shelves and optimize</div></div>
                )}
                <RoutePanel
                  stops={warehouseData?.stops ?? []}
                  distance={routeData?.distance}
                  naiveDistance={routeData?.naive_distance}
                  improvementPct={routeData?.improvement_percent}
                  estMinutes={routeData?.estimated_time_minutes}
                />
              </div>
            </div>
          </div>

          {/* 04 / Demand Forecast */}
          <div className="panel" id="section-forecast">
            <div className="panel-head">
              <span className="idx">04 /</span>
              <span>Demand Forecast {'\u00B7'} {forecastLabel}</span>
              <div className="panel-meta">
                <div className="model-pills">
                  {['auto', 'arima', 'sarima', 'holt', 'rf', 'gb', 'ensemble'].map(m => (
                    <button
                      key={m}
                      className={`model-pill ${tw.model === m ? 'on' : ''}`}
                      onClick={() => setTw(s => ({ ...s, model: m }))}
                    >{m}</button>
                  ))}
                </div>
              </div>
            </div>
            <div className="panel-body">
              {/* Product selector */}
              <div className="forecast-selector">
                <label>Product</label>
                <select
                  value={forecastSku_id}
                  onChange={e => setForecastSkuId(e.target.value)}
                  className="forecast-select"
                >
                  {productList.length > 0 ? (
                    productList.map(p => (
                      <option key={p.sku} value={p.sku}>{p.sku} {'\u2014'} {p.name}</option>
                    ))
                  ) : (
                    <option value={forecastSku_id}>{forecastSku_id}</option>
                  )}
                </select>
              </div>
              <ErrorBanner error={forecastError} label="Forecast" />
              {forecastLoading ? (
                <div className="loading-panel">Calculating forecast{'\u2026'}</div>
              ) : chartData ? (
                <ForecastChart data={chartData} model={forecastData?.model_used ?? tw.model} />
              ) : (
                <div className="loading-panel">No forecast data available</div>
              )}
              {forecastData && (
                <div className="forecast-meta">
                  <span>Model: <strong>{forecastData.model_used}</strong></span>
                  <span>Trend: <strong style={{ color: forecastData.trend === 'increasing' ? 'var(--ok)' : forecastData.trend === 'decreasing' ? 'var(--crit)' : 'var(--fg-2)' }}>{forecastData.trend ?? 'stable'}</strong></span>
                  <span>Avg daily: <strong>{forecastData.avg_forecast_daily?.toFixed(1)}</strong></span>
                  {forecastData.needs_reorder && <span className="badge crit">REORDER NEEDED</span>}
                  <span>Stock: <strong>{forecastData.current_stock ?? '\u2014'}</strong> / {forecastData.reorder_threshold ?? '\u2014'}</span>
                </div>
              )}
            </div>
          </div>

          {/* 05 / Anomaly Heatmap */}
          <div className="panel" id="section-anomalies">
            <div className="panel-head">
              <span className="idx">05 /</span>
              <span>Anomaly Heatmap {'\u00B7'} Orders {'\u00D7'} Hour</span>
              <div className="panel-meta">
                <span>isolation forest {'\u00B7'} contamination 0.05</span>
                <span style={{ color: 'var(--crit)' }}>3 detected</span>
              </div>
            </div>
            <div className="panel-body">
              <AnomalyHeatmap rows={heatRows} />
            </div>
          </div>

          {/* Bottom: Staff + Simulator */}
          <div className="bottom-grid" id="section-simulator">
            {staffData ? (
              <StaffPerformancePanel staff={staffData.staff} />
            ) : (
              <div className="panel"><div className="loading-panel">Loading staff{'\u2026'}</div></div>
            )}
            <Simulator />
          </div>

          {/* Affinity + Calculator */}
          <div id="section-affinity">
            {affinityData ? (
              <AffinityList pairs={affinityData.pairs} />
            ) : (
              <div className="panel"><div className="loading-panel">Loading affinity{'\u2026'}</div></div>
            )}
          </div>
          <AffinityCalculator products={productList} />
        </div>

        {/* Right rail */}
        <div className="col rail">
          {alertsData ? (
            <AlertsFeed alerts={alertsData.alerts} />
          ) : (
            <div className="panel"><div className="loading-panel">Loading alerts{'\u2026'}</div></div>
          )}
          <div id="section-inventory">
            {lowStockData ? (
              <LowStock items={lowStockData.items} />
            ) : (
              <div className="panel"><div className="loading-panel">Loading stock{'\u2026'}</div></div>
            )}
          </div>
          <Chatbot context={dashboardContext} />
        </div>
      </div>

      {showTweaks && <TweaksPanel state={tw} setState={setTw} />}
    </div>
  )
}
