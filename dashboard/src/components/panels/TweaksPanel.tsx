export interface TweakState {
  theme: string
  density: string
  accent: string
  model: string
  stream: string
}

const ACCENTS = [
  { k: 'blue', v: 'oklch(0.78 0.15 235)' },
  { k: 'amber', v: 'oklch(0.82 0.14 85)' },
  { k: 'violet', v: 'oklch(0.72 0.16 300)' },
  { k: 'cyan', v: 'oklch(0.82 0.13 200)' },
  { k: 'lime', v: 'oklch(0.85 0.17 130)' },
]

interface TweaksPanelProps {
  state: TweakState
  setState: (updater: (prev: TweakState) => TweakState) => void
}

export default function TweaksPanel({ state, setState }: TweaksPanelProps) {
  const set = (k: keyof TweakState, v: string) => setState(s => ({ ...s, [k]: v }))

  return (
    <div className="tweaks">
      <div className="tweaks-head">
        <span className="dot" />
        <span>Tweaks</span>
        <span style={{ marginLeft: 'auto', color: 'var(--fg-3)', fontSize: 10 }}>v2026.04</span>
      </div>
      <div className="tweaks-body">
        <div className="tweak-row">
          <label>Theme</label>
          <div className="tweak-seg">
            {['dark', 'light'].map(t => (
              <button key={t} className={state.theme === t ? 'on' : ''} onClick={() => set('theme', t)}>
                {t}
              </button>
            ))}
          </div>
        </div>
        <div className="tweak-row">
          <label>Density</label>
          <div className="tweak-seg">
            {['comfortable', 'compact'].map(t => (
              <button key={t} className={state.density === t ? 'on' : ''} onClick={() => set('density', t)}>
                {t}
              </button>
            ))}
          </div>
        </div>
        <div className="tweak-row">
          <label>Accent</label>
          <div className="accent-swatches">
            {ACCENTS.map(a => (
              <button
                key={a.k}
                className={state.accent === a.k ? 'on' : ''}
                style={{ background: a.v }}
                onClick={() => set('accent', a.k)}
                title={a.k}
              />
            ))}
          </div>
        </div>
        <div className="tweak-row">
          <label>Forecast model</label>
          <div className="tweak-seg">
            {['auto', 'arima', 'sarima', 'rf'].map(t => (
              <button key={t} className={state.model === t ? 'on' : ''} onClick={() => set('model', t)}>
                {t}
              </button>
            ))}
          </div>
        </div>
        <div className="tweak-row">
          <label>Data stream</label>
          <div className="tweak-seg">
            {['live', 'paused'].map(t => (
              <button key={t} className={state.stream === t ? 'on' : ''} onClick={() => set('stream', t)}>
                {t}
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
