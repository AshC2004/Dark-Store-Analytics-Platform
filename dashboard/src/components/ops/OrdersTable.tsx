import type { Order } from '../../types/data'

const STATUS_MAP: Record<string, { cls: string; lbl: string }> = {
  pending: { cls: 'warn', lbl: 'Pending' },
  picking: { cls: 'info', lbl: 'Picking' },
  packing: { cls: 'info', lbl: 'Packing' },
  delivered: { cls: 'ok', lbl: 'Delivered' },
}

const FILTERS = ['all', 'pending', 'picking', 'packing', 'delivered'] as const

interface OrdersTableProps {
  orders: Order[]
  filter: string
  setFilter: (f: string) => void
}

export default function OrdersTable({ orders, filter, setFilter }: OrdersTableProps) {
  const filtered = filter === 'all' ? orders : orders.filter(o => o.status.toLowerCase() === filter)

  return (
    <div className="panel">
      <div className="panel-head">
        <span className="idx">02 /</span>
        <span>Live Orders</span>
        <div className="panel-meta">
          <div className="tab-seg">
            {FILTERS.map(f => (
              <button key={f} className={filter === f ? 'on' : ''} onClick={() => setFilter(f)}>
                {f === 'all' ? 'All' : STATUS_MAP[f]?.lbl}
              </button>
            ))}
          </div>
          <span>streaming {'\u00B7'} {filtered.length} rows</span>
        </div>
      </div>
      <div className="scroll-y" style={{ maxHeight: 320 }}>
        <table className="table">
          <thead>
            <tr>
              <th>Order</th>
              <th>Placed</th>
              <th>Status</th>
              <th className="num">Items</th>
              <th className="num">Qty</th>
              <th className="num">Value</th>
              <th>Assigned</th>
              <th className="num">ETA</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map(o => {
              const statusKey = o.status.toLowerCase()
              const s = STATUS_MAP[statusKey] ?? { cls: 'ghost', lbl: o.status }
              const mins = Math.floor(o.fulfillment_time_minutes)
              const secs = Math.round((o.fulfillment_time_minutes - mins) * 60)
              const eta = statusKey === 'delivered'
                ? '00:00'
                : `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`
              return (
                <tr key={o.order_id}>
                  <td className="id">{o.order_id}</td>
                  <td className="muted">{o.timestamp.slice(11, 19)}</td>
                  <td>
                    <span className={`badge ${s.cls}`}>{s.lbl}</span>
                    {o.is_delayed && <span className="badge crit" style={{ marginLeft: 4 }}>SLA</span>}
                  </td>
                  <td className="num">{o.num_items}</td>
                  <td className="num">{o.total_quantity}</td>
                  <td className="num">{'\u20B9'}{o.total_value.toFixed(2)}</td>
                  <td>{o.assigned_staff || '\u2014'}</td>
                  <td className="num">{eta}</td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </div>
  )
}
