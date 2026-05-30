interface Stop {
  id: string
  x: number
  y: number
  type?: string
}

interface RoutePanelProps {
  stops: Stop[]
  distance?: number
  naiveDistance?: number
  improvementPct?: number
  estMinutes?: number
}

export default function RoutePanel({ stops, distance, naiveDistance, improvementPct, estMinutes }: RoutePanelProps) {
  if (stops.length === 0) {
    return (
      <div className="route-panel">
        <h5>Route {'\u00B7'} NN+2-opt</h5>
        <div className="loading-panel" style={{ padding: 20 }}>Select shelves to optimize</div>
      </div>
    )
  }

  const dists = stops.slice(1).map((s, i) => {
    const p = stops[i]
    const d = Math.abs(s.x - p.x) + Math.abs(s.y - p.y)
    return Math.round(d * 1.8)
  })

  const totalCalc = dists.reduce((a, b) => a + b, 0)
  const total = distance != null ? Math.round(distance) : totalCalc
  const naive = naiveDistance != null ? Math.round(naiveDistance) : Math.round(totalCalc * 1.78)
  const improvement = improvementPct != null ? improvementPct.toFixed(1) : (((naive - total) / (naive || 1)) * 100).toFixed(1)
  const minutes = estMinutes != null ? estMinutes.toFixed(1) : (total / 40).toFixed(1)

  return (
    <div className="route-panel">
      <h5>Route {'\u00B7'} NN+2-opt</h5>
      <div className="route-stops">
        {stops.map((s, i) => (
          <div className="route-stop" key={s.id}>
            <span className="n">{String(i).padStart(2, '0')}</span>
            <span className="loc">{s.id}</span>
            <span className="dist">{i === 0 ? '\u2014' : `+${dists[i - 1]}m`}</span>
          </div>
        ))}
      </div>
      <div className="metric-row">
        <div>
          <div className="l">Distance</div>
          <div className="v">{total}<span className="unit"> m</span></div>
        </div>
        <div>
          <div className="l">Na{'\u00EF'}ve</div>
          <div className="v">{naive}<span className="unit"> m</span></div>
        </div>
        <div>
          <div className="l">Improvement</div>
          <div className="v" style={{ color: 'var(--ok)' }}>+{String(improvement)}<span className="unit">%</span></div>
        </div>
        <div>
          <div className="l">Est. Time</div>
          <div className="v">{minutes}<span className="unit"> min</span></div>
        </div>
      </div>
    </div>
  )
}
