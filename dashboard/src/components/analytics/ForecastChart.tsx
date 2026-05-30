interface ForecastData {
  hist: number[]
  fcst: number[]
  upper: number[]
  lower: number[]
}

interface ForecastChartProps {
  data: ForecastData
  model: string
}

export default function ForecastChart({ data, model }: ForecastChartProps) {
  const { hist, fcst, upper, lower } = data

  if (hist.length === 0 || fcst.length === 0) {
    return <div className="loading-panel">No forecast data available</div>
  }

  // Compute Y range from all series with padding
  const allVals = [...hist, ...fcst, ...(upper.length > 0 ? upper : []), ...(lower.length > 0 ? lower : [])]
  if (allVals.length === 0) {
    return <div className="loading-panel">No forecast data available</div>
  }
  const dataMax = Math.max(...allVals)
  const dataMin = Math.min(...allVals)
  const yPad = (dataMax - dataMin) * 0.15 || 5
  const max = dataMax + yPad
  const min = Math.max(0, dataMin - yPad)

  const W = 720, H = 200
  const padL = 40, padR = 16, padT = 16, padB = 26
  const innerW = W - padL - padR, innerH = H - padT - padB

  const totalPts = hist.length + fcst.length
  const x = (i: number) => padL + (i / Math.max(totalPts - 1, 1)) * innerW
  const y = (v: number) => {
    const range = max - min
    if (range === 0) return padT + innerH / 2
    return padT + innerH - ((v - min) / range) * innerH
  }

  const bridgeX0 = hist.length - 1

  // Historical line
  const histD = hist.map((v, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)},${y(v).toFixed(1)}`).join(' ')

  // Forecast line
  const fcstD = fcst.map((v, i) => {
    const idx = bridgeX0 + 1 + i
    return `${i ? 'L' : 'M'}${x(idx).toFixed(1)},${y(v).toFixed(1)}`
  }).join(' ')

  // Bridge from last historical point to first forecast point
  const bridge = `M${x(bridgeX0).toFixed(1)},${y(hist[hist.length - 1]).toFixed(1)} L${x(bridgeX0 + 1).toFixed(1)},${y(fcst[0]).toFixed(1)}`

  // Confidence band polygon (upper forward, lower reversed)
  const bandD = (() => {
    if (upper.length === 0 || lower.length === 0) return ''
    const upPts = upper.map((v, i) => {
      const px = x(bridgeX0 + 1 + i).toFixed(1)
      const py = y(v).toFixed(1)
      return `${i === 0 ? 'M' : 'L'}${px},${py}`
    }).join(' ')
    const loPts = lower.slice().reverse().map((v, i) => {
      const origIdx = lower.length - 1 - i
      const px = x(bridgeX0 + 1 + origIdx).toFixed(1)
      const py = y(v).toFixed(1)
      return `L${px},${py}`
    }).join(' ')
    return `${upPts} ${loPts} Z`
  })()

  // Y-axis ticks (5 ticks for better readability)
  const tickCount = 5
  const ticks = Array.from({ length: tickCount }, (_, i) => {
    const v = min + ((max - min) * i) / (tickCount - 1)
    return Math.round(v)
  })

  // X-axis labels
  const histLabel = hist.length > 14 ? `-${hist.length}d` : `-${hist.length}d`
  const fcstLabel = `+${fcst.length}d`
  const days = Array.from({ length: totalPts }, (_, i) => {
    if (i === 0) return histLabel
    if (i === bridgeX0) return 'NOW'
    if (i === totalPts - 1) return fcstLabel
    return ''
  })

  return (
    <div>
      <svg viewBox={`0 0 ${W} ${H}`} className="chart" preserveAspectRatio="xMidYMid meet" role="img" aria-label={`Demand forecast chart using ${model} model`}>
        {/* Grid lines */}
        {ticks.map((t, i) => (
          <g key={i}>
            <line x1={padL} x2={W - padR} y1={y(t)} y2={y(t)} stroke="var(--line-soft)" strokeWidth="0.5" />
            <text x={padL - 6} y={y(t) + 3} fontSize="9" textAnchor="end" fill="var(--fg-3)" fontFamily="var(--mono)">{t}</text>
          </g>
        ))}

        {/* NOW vertical line */}
        <line x1={x(bridgeX0)} x2={x(bridgeX0)} y1={padT} y2={padT + innerH}
          stroke="var(--fg-3)" strokeWidth="1" strokeDasharray="2 3" />
        <text x={x(bridgeX0) + 4} y={padT + 10} fontSize="9" fill="var(--fg-3)" fontFamily="var(--mono)">NOW</text>

        {/* Confidence band */}
        {bandD && <path d={bandD} fill="var(--accent)" opacity="0.12" />}

        {/* Historical line */}
        <path d={histD} fill="none" stroke="var(--fg-0)" strokeWidth="1.5" />

        {/* Bridge */}
        <path d={bridge} fill="none" stroke="var(--accent)" strokeWidth="1.5" />

        {/* Forecast line (dashed) */}
        <path d={fcstD} fill="none" stroke="var(--accent)" strokeWidth="1.5" strokeDasharray="4 3" />

        {/* Historical dots */}
        {hist.map((v, i) => (
          <circle key={`h${i}`} cx={x(i)} cy={y(v)} r="2" fill="var(--fg-0)" />
        ))}

        {/* Forecast dots */}
        {fcst.map((v, i) => (
          <circle key={`f${i}`} cx={x(bridgeX0 + 1 + i)} cy={y(v)} r="2.5" fill="var(--accent)" />
        ))}

        {/* X labels */}
        {days.map((lbl, i) => lbl && (
          <text key={i} x={x(i)} y={H - 6} fontSize="9" textAnchor="middle" fill="var(--fg-3)" fontFamily="var(--mono)">{lbl}</text>
        ))}
      </svg>
      <div className="legend">
        <span><i style={{ background: 'var(--fg-0)' }} /> actual</span>
        <span><i className="dashed" style={{ color: 'var(--accent)' }} /> {model.toLowerCase()} forecast</span>
        <span><i style={{ background: 'var(--accent)', opacity: 0.25 }} /> 95% CI</span>
      </div>
    </div>
  )
}
