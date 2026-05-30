interface Stop {
  id: string
  x: number
  y: number
  type?: string
  hot?: boolean
}

interface HeatBlob {
  cx: number
  cy: number
  r: number
  v: number
}

interface Aisle {
  id: string
  y: number
}

interface WarehouseData {
  aisles: Aisle[]
  stops: Stop[]
  heat: HeatBlob[]
}

interface WarehouseMapProps {
  wh: WarehouseData
  accent: string
}

export default function WarehouseMap({ wh, accent }: WarehouseMapProps) {
  const { stops } = wh

  const pathD = (() => {
    let d = ''
    for (let i = 0; i < stops.length; i++) {
      const s = stops[i]
      if (i === 0) { d += `M${s.x},${s.y}`; continue }
      const prev = stops[i - 1]
      d += ` L${prev.x},${s.y} L${s.x},${s.y}`
    }
    return d
  })()

  return (
    <div className="map">
      <svg viewBox="0 0 100 100" preserveAspectRatio="none" role="img" aria-label="Warehouse route map showing optimized pick path">
        <defs>
          <pattern id="wgrid" width="5" height="5" patternUnits="userSpaceOnUse">
            <path d="M5 0 L0 0 0 5" fill="none" stroke="var(--line-soft)" strokeWidth="0.15" />
          </pattern>
          <radialGradient id="heat">
            <stop offset="0%" stopColor="var(--crit)" stopOpacity="0.7" />
            <stop offset="100%" stopColor="var(--crit)" stopOpacity="0" />
          </radialGradient>
          <radialGradient id="heatWarn">
            <stop offset="0%" stopColor="var(--warn)" stopOpacity="0.55" />
            <stop offset="100%" stopColor="var(--warn)" stopOpacity="0" />
          </radialGradient>
        </defs>

        <rect width="100" height="100" fill="url(#wgrid)" />

        {wh.aisles.map(a => (
          <g key={a.id}>
            <rect x="2" y={a.y - 3} width="96" height="6" fill="var(--bg-2)" stroke="var(--line)" strokeWidth="0.1" />
            <text x="3.5" y={a.y + 1.1} fontSize="2.2" fontFamily="var(--mono)" fill="var(--fg-3)">{a.id}</text>
          </g>
        ))}

        {wh.heat.map((h, i) => (
          <circle key={i} cx={h.cx} cy={h.cy} r={h.r} fill={h.v > 0.6 ? 'url(#heat)' : 'url(#heatWarn)'} />
        ))}

        <path d={pathD} fill="none" stroke={accent} strokeWidth="0.5" strokeDasharray="1.2 0.6" />
        <path d={pathD} fill="none" stroke={accent} strokeWidth="0.2" opacity="0.6" />

        {stops.map((s, i) => {
          const io = s.type === 'io'
          return (
            <g key={s.id}>
              {io ? (
                <rect x={s.x - 2} y={s.y - 2} width="4" height="4" fill="var(--fg-0)" />
              ) : (
                <>
                  <circle cx={s.x} cy={s.y} r="1.8" fill="var(--bg-0)" stroke={accent} strokeWidth="0.5" className="wh-stop" />
                  <text x={s.x} y={s.y + 0.5} fontSize="1.6" textAnchor="middle" fill={accent} fontFamily="var(--mono)" fontWeight="700">{i}</text>
                </>
              )}
              <text x={s.x + 2.5} y={s.y + 0.6} fontSize="1.8" fontFamily="var(--mono)" fill="var(--fg-1)">
                {s.id}
              </text>
              <title>Stop {i}: {s.id}</title>
            </g>
          )
        })}
      </svg>
      <div className="map-legend">
        <span><i style={{ background: 'var(--crit)' }} /> HOT ZONE</span>
        <span><i style={{ background: 'var(--warn)' }} /> CONGESTED</span>
        <span><i style={{ background: 'var(--accent)' }} /> OPT ROUTE</span>
        <span><i style={{ background: 'var(--fg-0)' }} /> I/O PORT</span>
      </div>
    </div>
  )
}
