import type { Alert } from '../../types/data'

function mapSeverity(sev: string): string {
  const s = sev.toLowerCase()
  if (s === 'critical') return 'crit'
  if (s === 'high') return 'high'
  return 'med'
}

interface AlertsFeedProps {
  alerts: Alert[]
}

export default function AlertsFeed({ alerts }: AlertsFeedProps) {
  return (
    <div className="panel">
      <div className="panel-head">
        <span className="idx">A /</span>
        <span>Alerts</span>
        <div className="panel-meta">
          <span style={{ color: 'var(--crit)' }}>{'\u25CF'} {alerts.filter(a => a.severity.toLowerCase() === 'critical').length} CRIT</span>
          <span style={{ color: 'var(--warn)' }}>{'\u25CF'} {alerts.filter(a => a.severity.toLowerCase() === 'high').length} HIGH</span>
          <span>{alerts.length} open</span>
        </div>
      </div>
      <div className="scroll-y" style={{ maxHeight: 280 }}>
        {alerts.map((a, i) => {
          const sev = mapSeverity(a.severity)
          const ts = a.timestamp.slice(11, 16)
          const ref = a.related_sku ?? a.related_order ?? a.alert_id
          return (
            <div className="alert-item" key={i}>
              <span className={`sev ${sev}`}>{sev}</span>
              <div>
                <div className="msg">{a.message}</div>
                <div className="meta">ref {'\u00B7'} {ref}</div>
              </div>
              <span className="ts">{ts}</span>
            </div>
          )
        })}
      </div>
    </div>
  )
}
