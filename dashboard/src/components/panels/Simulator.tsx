import { useState, useEffect } from 'react'
import { runSimulation } from '../../api/simulator'
import { fetchStaffPerformance } from '../../api/data'
import type { SimulationRequest, SimulationResponse } from '../../types/simulator'
import type { StaffPerformance } from '../../types/data'

const SCENARIOS = [
  { k: 'normal' as const, t: 'Baseline', d: 'Normal load' },
  { k: 'flash_sale' as const, t: 'Flash Sale', d: '3\u00D7 order volume' },
  { k: 'supply_delay' as const, t: 'Supply Delay', d: 'Fulfillment +40%' },
]

const SHIFTS = ['A', 'B', 'C']

export default function Simulator() {
  const [sc, setSc] = useState<SimulationRequest['scenario_type']>('flash_sale')
  const [hrs, setHrs] = useState(2)
  const [running, setRunning] = useState(false)
  const [result, setResult] = useState<SimulationResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  // Staff and shift state
  const [staffList, setStaffList] = useState<StaffPerformance[]>([])
  const [selectedStaff, setSelectedStaff] = useState('all')
  const [selectedShift, setSelectedShift] = useState('A')

  useEffect(() => {
    fetchStaffPerformance()
      .then(data => setStaffList(data.staff))
      .catch(() => {})
  }, [])

  const run = async () => {
    setRunning(true)
    setError(null)
    setResult(null)
    try {
      const req: SimulationRequest = {
        scenario_type: sc,
        duration_hours: hrs,
      }
      if (sc === 'flash_sale') req.uplift_factor = 3
      if (sc === 'supply_delay') req.delay_days = 2
      const res = await runSimulation(req)
      setResult(res)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Simulation failed')
    } finally {
      setRunning(false)
    }
  }

  return (
    <div className="panel">
      <div className="panel-head">
        <span className="idx">07 /</span>
        <span>Event Simulator</span>
        <div className="panel-meta"><span>/simulate/scenario</span></div>
      </div>
      <div className="panel-body">
        <div className="sim-options">
          {SCENARIOS.map(o => (
            <button key={o.k} className={`sim-opt ${sc === o.k ? 'on' : ''}`} onClick={() => setSc(o.k)}>
              <div className="t">{o.t}</div>
              <div className="d">{o.d}</div>
            </button>
          ))}
        </div>

        {/* Staff + Shift selectors */}
        <div className="sim-selectors">
          <div className="sim-select-group">
            <label>Staff</label>
            <select value={selectedStaff} onChange={e => setSelectedStaff(e.target.value)} className="forecast-select">
              <option value="all">All Staff</option>
              {staffList.map(s => (
                <option key={s.staff_id} value={s.staff_id}>{s.staff_id} {'\u2014'} {s.name}</option>
              ))}
            </select>
          </div>
          <div className="sim-select-group">
            <label>Shift</label>
            <div className="tweak-seg" style={{ width: 'auto' }}>
              {SHIFTS.map(s => (
                <button key={s} className={selectedShift === s ? 'on' : ''} onClick={() => setSelectedShift(s)}>
                  {s}
                </button>
              ))}
            </div>
          </div>
        </div>

        <div className="sim-controls">
          <span>DURATION</span>
          <input type="range" min="1" max="8" value={hrs} onChange={e => setHrs(+e.target.value)} />
          <span style={{ color: 'var(--fg-0)' }}>{hrs}h</span>
        </div>
        <button className="sim-run" onClick={run} disabled={running || hrs < 1} aria-label="Run simulation">
          {running ? 'Running\u2026' : 'Run simulation \u2192'}
        </button>
        {error && <div className="error-panel">{error}</div>}
        {result && (
          <div className="sim-results">
            <div className="sim-results-header">
              <span className="badge ok">COMPLETE</span>
              <span>{result.scenario_type.replace('_', ' ').toUpperCase()} {'\u2014'} {hrs}h</span>
            </div>
            <div className="metric-row" style={{ marginTop: 8 }}>
              <div>
                <div className="l">Total Events</div>
                <div className="v">{result.metrics.total_events}</div>
              </div>
              <div>
                <div className="l">Orders</div>
                <div className="v">{result.metrics.total_orders}</div>
              </div>
              <div>
                <div className="l">Avg Pick Time</div>
                <div className="v">{result.metrics.avg_pick_time_minutes.toFixed(1)}<span className="unit"> min</span></div>
              </div>
              <div>
                <div className="l">Alerts Generated</div>
                <div className="v" style={{ color: result.metrics.total_alerts > 5 ? 'var(--crit)' : 'var(--fg-0)' }}>
                  {result.metrics.total_alerts}
                </div>
              </div>
            </div>
            {/* Event breakdown */}
            {Object.keys(result.metrics.event_counts).length > 0 && (
              <div className="sim-event-breakdown">
                <div className="l" style={{ marginBottom: 6, marginTop: 10 }}>Event Breakdown</div>
                {Object.entries(result.metrics.event_counts).map(([type, count]) => (
                  <div key={type} className="sim-event-row">
                    <span className="sim-event-type">{type.replace(/_/g, ' ')}</span>
                    <span className="sim-event-bar-wrap">
                      <span
                        className="sim-event-bar"
                        style={{ width: `${(count / result.metrics.total_events) * 100}%` }}
                      />
                    </span>
                    <span className="sim-event-count">{count}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
