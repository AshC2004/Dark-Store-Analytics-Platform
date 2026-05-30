interface TopBarProps {
  clock: string
  onSearchClick?: () => void
}

export default function TopBar({ clock, onSearchClick }: TopBarProps) {
  return (
    <header className="topbar">
      <div className="brand">
        <div className="brand-mark">{'\u25EB'}</div>
        <div>DARKSTORE / OPS</div>
        <div className="brand-sep">{'\u00B7'}</div>
        <div className="brand-sub">control</div>
      </div>
      <div className="topbar-center">
        <span className="facility-pill">
          <span className="dot" />
          DS-07 MUMBAI {'\u00B7'} ANDHERI EAST {'\u00B7'} 4,200 SQ FT
        </span>
        <div className="search" onClick={onSearchClick} style={{ cursor: 'pointer' }}>
          <span style={{ color: 'var(--fg-3)' }}>{'\u203A'}</span>
          <span>Search SKU, order, picker, shelf{'\u2026'}</span>
          <kbd>{'\u2318'}K</kbd>
        </div>
      </div>
      <div className="topbar-right">
        <span className="clock-label">SHIFT A</span>
        <span className="clock">{clock}</span>
        <span className="user-chip">
          <span className="avatar">SC</span>
          <span>s.chen</span>
        </span>
      </div>
    </header>
  )
}
