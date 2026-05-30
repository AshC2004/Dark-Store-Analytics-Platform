import type { AffinityPair } from '../../types/affinity'

interface AffinityListProps {
  pairs: AffinityPair[]
}

export default function AffinityList({ pairs }: AffinityListProps) {
  return (
    <div className="panel">
      <div className="panel-head">
        <span className="idx">08 /</span>
        <span>Product Affinity</span>
        <div className="panel-meta">
          <span>top pairs {'\u00B7'} min lift 1.0</span>
        </div>
      </div>
      <div className="affinity-list">
        {pairs.map((p, i) => (
          <div className="aff-row" key={i}>
            <div className="pair">
              {p.product_a}<span className="x">{'\u00D7'}</span>{p.product_b}
            </div>
            <div className="m"><span className="l">lift</span>{p.lift.toFixed(2)}</div>
            <div className="m"><span className="l">conf</span>{(p.confidence_a_to_b * 100).toFixed(0)}%</div>
            <div className="m"><span className="l">supp</span>{(p.affinity_score * 100).toFixed(0)}%</div>
          </div>
        ))}
      </div>
    </div>
  )
}
