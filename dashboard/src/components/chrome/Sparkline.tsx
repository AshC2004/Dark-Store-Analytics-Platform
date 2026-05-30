interface SparklineProps {
  values: number[]
  width?: number
  height?: number
  color?: string
  fill?: boolean
}

export default function Sparkline({ values, width = 80, height = 22, color = 'currentColor', fill = true }: SparklineProps) {
  if (!values || values.length === 0) {
    return <svg width={width} height={height} role="img" aria-label="No data" />
  }

  const max = Math.max(...values)
  const min = Math.min(...values)
  const range = (max - min) || 1
  const step = width / (values.length - 1)
  const pts = values.map((v, i) => [i * step, height - ((v - min) / range) * (height - 2) - 1])
  const d = pts.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(' ')
  const fillD = fill ? `${d} L${width},${height} L0,${height} Z` : null

  return (
    <svg width={width} height={height} style={{ overflow: 'visible' }} role="img" aria-label="Sparkline chart">
      {fillD && <path d={fillD} fill={color} opacity="0.12" />}
      <path d={d} fill="none" stroke={color} strokeWidth="1.25" />
    </svg>
  )
}
