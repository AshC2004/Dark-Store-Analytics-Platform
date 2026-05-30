import { useState, useMemo } from 'react'
import { fetchAffinityPairs } from '../../api/affinity'

interface Product {
  sku: string
  name: string
}

interface AffinityCalculatorProps {
  products: Product[]
}

interface AffinityResult {
  lift: number
  confidence: number
  support: number
  coOccurrences: number
  found: boolean
}

export default function AffinityCalculator({ products }: AffinityCalculatorProps) {
  const [skuA, setSkuA] = useState('')
  const [skuB, setSkuB] = useState('')
  const [result, setResult] = useState<AffinityResult | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const productA = useMemo(() => products.find(p => p.sku === skuA), [products, skuA])
  const productB = useMemo(() => products.find(p => p.sku === skuB), [products, skuB])

  const calculate = async () => {
    if (!skuA || !skuB || skuA === skuB) return
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      // Fetch all pairs and find the match
      const data = await fetchAffinityPairs(100, 0)
      const pair = data.pairs.find(
        p => (p.sku_a === skuA && p.sku_b === skuB) || (p.sku_a === skuB && p.sku_b === skuA)
      )
      if (pair) {
        setResult({
          lift: pair.lift,
          confidence: pair.confidence_a_to_b,
          support: pair.affinity_score,
          coOccurrences: pair.co_occurrences,
          found: true,
        })
      } else {
        setResult({ lift: 0, confidence: 0, support: 0, coOccurrences: 0, found: false })
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to calculate')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="panel">
      <div className="panel-head">
        <span className="idx">09 /</span>
        <span>Affinity Calculator</span>
        <div className="panel-meta">
          <span>pairwise analysis</span>
        </div>
      </div>
      <div className="panel-body">
        <div className="affinity-calc">
          <div className="affinity-calc-inputs">
            <div className="affinity-calc-field">
              <label>Product A</label>
              <select value={skuA} onChange={e => setSkuA(e.target.value)} className="forecast-select">
                <option value="">Select product{'\u2026'}</option>
                {products.map(p => (
                  <option key={p.sku} value={p.sku}>{p.sku} {'\u2014'} {p.name}</option>
                ))}
              </select>
            </div>
            <div className="affinity-calc-x">{'\u00D7'}</div>
            <div className="affinity-calc-field">
              <label>Product B</label>
              <select value={skuB} onChange={e => setSkuB(e.target.value)} className="forecast-select">
                <option value="">Select product{'\u2026'}</option>
                {products.filter(p => p.sku !== skuA).map(p => (
                  <option key={p.sku} value={p.sku}>{p.sku} {'\u2014'} {p.name}</option>
                ))}
              </select>
            </div>
            <button
              className="sim-run"
              style={{ marginTop: 0, width: 'auto', padding: '7px 20px' }}
              onClick={calculate}
              disabled={loading || !skuA || !skuB || skuA === skuB}
            >
              {loading ? 'Calculating\u2026' : 'Calculate'}
            </button>
          </div>

          {error && <div className="error-panel">{error}</div>}

          {result && (
            <div className="affinity-calc-result">
              <div className="affinity-calc-pair">
                {productA?.name ?? skuA}
                <span className="x">{'\u00D7'}</span>
                {productB?.name ?? skuB}
              </div>
              <div className="metric-row" style={{ marginTop: 12 }}>
                <div>
                  <div className="l">Lift</div>
                  <div className="v" style={{ color: result.lift > 1.5 ? 'var(--ok)' : 'var(--fg-0)' }}>
                    {result.lift.toFixed(2)}
                  </div>
                </div>
                <div>
                  <div className="l">Confidence</div>
                  <div className="v">{(result.confidence * 100).toFixed(1)}<span className="unit">%</span></div>
                </div>
                <div>
                  <div className="l">Support</div>
                  <div className="v">{(result.support * 100).toFixed(1)}<span className="unit">%</span></div>
                </div>
                <div>
                  <div className="l">Co-occurrences</div>
                  <div className="v">{result.coOccurrences}</div>
                </div>
              </div>
              {!result.found && (
                <div style={{ marginTop: 8, fontFamily: 'var(--mono)', fontSize: 11, color: 'var(--warn)' }}>
                  No co-occurrence data found for this pair in the dataset.
                </div>
              )}
              {result.found && result.lift === 0 && (
                <div style={{ marginTop: 8, fontFamily: 'var(--mono)', fontSize: 11, color: 'var(--fg-3)' }}>
                  Zero affinity {'\u2014'} these products are not bought together.
                </div>
              )}
              {result.lift > 2 && (
                <div style={{ marginTop: 8, fontFamily: 'var(--mono)', fontSize: 11, color: 'var(--ok)' }}>
                  {'\u2713'} Strong affinity detected {'\u2014'} consider co-locating these products.
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
