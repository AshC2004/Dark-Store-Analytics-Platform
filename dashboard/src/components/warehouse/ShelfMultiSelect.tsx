import { useState, useRef, useEffect } from 'react'

interface ShelfMultiSelectProps {
  available: string[]
  selected: string[]
  onAdd: (loc: string) => void
  onRemove: (loc: string) => void
}

export default function ShelfMultiSelect({ available, selected, onAdd, onRemove }: ShelfMultiSelectProps) {
  const [open, setOpen] = useState(false)
  const [filter, setFilter] = useState('')
  const wrapRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLInputElement>(null)

  // Click outside to close
  useEffect(() => {
    if (!open) return
    const handler = (e: MouseEvent) => {
      if (wrapRef.current && !wrapRef.current.contains(e.target as Node)) {
        setOpen(false)
      }
    }
    document.addEventListener('mousedown', handler)
    return () => document.removeEventListener('mousedown', handler)
  }, [open])

  // Keyboard handling
  const onKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Escape') setOpen(false)
  }

  const q = filter.toUpperCase()
  const filtered = available.filter(l => l.toUpperCase().includes(q))

  return (
    <div className="shelf-selector" ref={wrapRef}>
      <div className="shelf-tags">
        {selected.map(s => (
          <span key={s} className="shelf-tag">
            {s}
            <button onClick={() => onRemove(s)}>{'\u00D7'}</button>
          </span>
        ))}
        <button
          className="shelf-add-btn"
          onClick={() => { setOpen(o => !o); setTimeout(() => inputRef.current?.focus(), 30) }}
          aria-label="Add shelf location"
        >
          + Add shelf
        </button>
      </div>

      {open && (
        <div className="shelf-multi-dropdown" onKeyDown={onKeyDown}>
          <input
            ref={inputRef}
            value={filter}
            onChange={e => setFilter(e.target.value)}
            placeholder="Filter shelves\u2026"
            className="shelf-filter-input"
            autoFocus
          />
          <div className="shelf-multi-list">
            {filtered.length === 0 && (
              <div className="shelf-multi-empty">No matching shelves</div>
            )}
            {filtered.map(loc => {
              const isSelected = selected.includes(loc)
              return (
                <button
                  key={loc}
                  className={`shelf-multi-item ${isSelected ? 'on' : ''}`}
                  onClick={() => {
                    if (isSelected) onRemove(loc)
                    else onAdd(loc)
                  }}
                >
                  <span className="shelf-multi-check">{isSelected ? '\u2713' : ''}</span>
                  {loc}
                </button>
              )
            })}
          </div>
        </div>
      )}
    </div>
  )
}
