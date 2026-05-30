import Sparkline from './Sparkline'

export interface KpiItem {
  label: string
  value: string
  unit: string
  delta: string
  deltaClass: string
  alert?: string
  sparkColor?: string
  spark?: number[]
}

interface KpiStripProps {
  kpis: KpiItem[]
}

export default function KpiStrip({ kpis }: KpiStripProps) {
  return (
    <div className="kpi-strip">
      {kpis.map((k, i) => (
        <div key={k.label} className={`kpi ${k.alert ?? ''}`}>
          <div className="kpi-label">
            <span className="lead">K{String(i + 1).padStart(2, '0')}</span>
            <span>{k.label}</span>
          </div>
          <div className="kpi-value">
            {k.value}
            {k.unit && <span className="unit">{k.unit}</span>}
          </div>
          <div className={`kpi-delta ${k.deltaClass}`}>{k.delta}</div>
          {k.spark && (
            <div className="kpi-spark">
              <Sparkline
                values={k.spark}
                color={k.sparkColor ?? 'var(--accent)'}
                width={72}
                height={20}
              />
            </div>
          )}
        </div>
      ))}
    </div>
  )
}
