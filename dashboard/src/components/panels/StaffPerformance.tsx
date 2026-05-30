import type { StaffPerformance as StaffPerf } from '../../types/data'

interface StaffPerformanceProps {
  staff: StaffPerf[]
}

function getStatus(delayRate: number): string {
  if (delayRate > 15) return 'crit'
  if (delayRate > 8) return 'warn'
  return 'ok'
}

export default function StaffPerformance({ staff }: StaffPerformanceProps) {
  if (staff.length === 0) {
    return (
      <div className="panel">
        <div className="panel-head">
          <span className="idx">06 /</span>
          <span>Staff {'\u00B7'} Shift A</span>
        </div>
        <div className="loading-panel">No staff data available</div>
      </div>
    )
  }

  const max = Math.max(...staff.map(s => s.orders_per_hour))

  return (
    <div className="panel">
      <div className="panel-head">
        <span className="idx">06 /</span>
        <span>Staff {'\u00B7'} Shift A</span>
        <div className="panel-meta">
          <span>orders / hr {'\u00B7'} delay %</span>
        </div>
      </div>
      <div className="staff-list">
        {staff.map(s => {
          const status = getStatus(s.delay_rate)
          const initials = s.name.split(' ').map(n => n[0]).join('').slice(0, 2)
          return (
            <div className="staff-item" key={s.staff_id}>
              <div className="av">{initials}</div>
              <div>
                <div className="name">{s.name}</div>
                <span className="role">{s.staff_id} {'\u00B7'} {s.role}</span>
              </div>
              <div className="rate">{s.orders_per_hour.toFixed(1)}<span className="u"> o/h</span></div>
              <div className={`staff-bar ${status === 'ok' ? '' : status}`}>
                <span style={{ width: `${(s.orders_per_hour / max) * 100}%` }} />
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
