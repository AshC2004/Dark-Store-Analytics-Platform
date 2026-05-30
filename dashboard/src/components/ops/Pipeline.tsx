export interface PipelineStage {
  name: string
  count: number
  pct: number
  tone: string
  sub: string
  trend: string
}

interface PipelineProps {
  data: PipelineStage[]
}

export default function Pipeline({ data }: PipelineProps) {
  return (
    <div className="pipeline">
      {data.map(s => (
        <div key={s.name} className={`pipe-stage ${s.tone}`}>
          <div className="pipe-head">
            <span>{s.name}</span>
            <span>{s.pct}%</span>
          </div>
          <div className="pipe-count">{s.count}</div>
          <div className="pipe-bar"><span style={{ width: s.pct + '%' }} /></div>
          <div className="pipe-foot">
            <span>{s.sub}</span>
            <span>{s.trend}</span>
          </div>
        </div>
      ))}
    </div>
  )
}
