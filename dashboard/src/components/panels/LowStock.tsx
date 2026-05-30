import type { LowStockItem } from '../../types/data'

interface LowStockProps {
  items: LowStockItem[]
}

export default function LowStock({ items }: LowStockProps) {
  const low = items.slice(0, 7)

  return (
    <div className="panel">
      <div className="panel-head">
        <span className="idx">C /</span>
        <span>Low Stock</span>
        <div className="panel-meta">
          <span>{items.length} / 150 SKUs</span>
        </div>
      </div>
      <table className="table">
        <thead>
          <tr>
            <th>SKU</th>
            <th>Product</th>
            <th className="num">Stock</th>
          </tr>
        </thead>
        <tbody>
          {low.map(s => (
            <tr key={s.sku_id}>
              <td className="id">{s.sku_id}</td>
              <td style={{ maxWidth: 140, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }} title={s.product_name}>{s.product_name}</td>
              <td className="num">
                <span className={s.current_stock === 0 ? 'badge crit' : 'badge warn'}>
                  {s.current_stock}/{s.reorder_threshold}
                </span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
