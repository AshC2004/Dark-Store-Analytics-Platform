interface HeatRow {
  d: string
  cells: number[]
}

interface AnomalyHeatmapProps {
  rows: HeatRow[]
}

const HEAT_THRESHOLDS = { anomaly: 0.85, high: 0.65, mid: 0.4, low: 0.2 } as const

function heatColor(v: number): string {
  if (v > HEAT_THRESHOLDS.anomaly) return 'var(--crit)'
  if (v > HEAT_THRESHOLDS.high) return 'var(--warn)'
  if (v > HEAT_THRESHOLDS.mid) return 'var(--accent-dim)'
  if (v > HEAT_THRESHOLDS.low) return 'var(--bg-3)'
  return 'var(--bg-2)'
}

export default function AnomalyHeatmap({ rows }: AnomalyHeatmapProps) {
  return (
    <div>
      <div className="heat" role="img" aria-label="Anomaly heatmap showing order volume by day and hour">
        {rows.map(row => (
          <div className="heat-row" key={row.d}>
            <div className="heat-label">{row.d}</div>
            {row.cells.map((v, i) => (
              <div
                key={i}
                className="heat-cell"
                style={{ background: heatColor(v), opacity: 0.35 + v * 0.65 }}
                title={`${row.d} ${String(i).padStart(2, '0')}:00 \u2014 score ${v.toFixed(2)}`}
              />
            ))}
          </div>
        ))}
      </div>
      <div className="heat-axis">
        <span />
        {Array.from({ length: 24 }, (_, i) => (
          <span key={i}>{i % 4 === 0 ? String(i).padStart(2, '0') : ''}</span>
        ))}
      </div>
      <div className="legend" style={{ justifyContent: 'flex-end' }}>
        <span style={{ color: 'var(--fg-3)' }}>score</span>
        <span><i style={{ background: 'var(--bg-3)' }} /> low</span>
        <span><i style={{ background: 'var(--accent-dim)' }} /> mid</span>
        <span><i style={{ background: 'var(--warn)' }} /> high</span>
        <span><i style={{ background: 'var(--crit)' }} /> anomaly</span>
      </div>
    </div>
  )
}
