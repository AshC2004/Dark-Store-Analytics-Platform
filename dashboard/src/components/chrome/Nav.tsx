const TABS = ['Operations', 'Forecasting', 'Routes', 'Inventory', 'Anomalies', 'Affinity', 'Simulator']

interface NavProps {
  tab: string
  setTab: (tab: string) => void
  serviceCount?: number
  latency?: number
  qps?: number
}

export default function Nav({ tab, setTab, serviceCount = 7, latency = 42, qps = 318 }: NavProps) {
  return (
    <nav className="nav">
      {TABS.map(t => (
        <button key={t} className={tab === t ? 'active' : ''} onClick={() => setTab(t)}>
          {t}
        </button>
      ))}
      <div className="nav-spacer" />
      <div className="nav-meta">
        <span className="status-dot" />
        <span>{serviceCount} / {serviceCount} SERVICES HEALTHY</span>
        <span>{'\u00B7'}</span>
        <span>{latency}ms p50 {'\u00B7'} {qps} rps</span>
      </div>
    </nav>
  )
}
