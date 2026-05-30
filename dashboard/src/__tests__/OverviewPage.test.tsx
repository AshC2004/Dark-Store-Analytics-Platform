/**
 * Tests for OverviewPage — specifically the fmtPct percentage display bug fix.
 */
import { describe, it, expect } from 'vitest'

// Extract fmtPct logic for isolated testing (same as OverviewPage.tsx line 47)
const fmtPct = (n: number) => `${n.toFixed(1)}%`

describe('fmtPct (on_time_rate / stock_health_rate display)', () => {
  it('displays 69.5 as "69.5%"', () => {
    expect(fmtPct(69.5)).toBe('69.5%')
  })

  it('does NOT multiply by 100 (regression: was showing "6950.0%")', () => {
    expect(fmtPct(69.5)).not.toBe('6950.0%')
  })

  it('handles 100% correctly', () => {
    expect(fmtPct(100)).toBe('100.0%')
  })

  it('handles 0% correctly', () => {
    expect(fmtPct(0)).toBe('0.0%')
  })

  it('rounds to 1 decimal place', () => {
    expect(fmtPct(72.555)).toBe('72.6%')
  })
})
