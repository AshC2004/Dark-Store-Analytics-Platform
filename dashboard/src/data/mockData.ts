/** Static/fallback data for the Control Room dashboard.
 *  Used for warehouse layout and anomaly heatmap seed data. */

export const WAREHOUSE = {
  aisles: [
    { id: 'A', y: 18 },
    { id: 'B', y: 32 },
    { id: 'C', y: 46 },
    { id: 'D', y: 60 },
    { id: 'E', y: 74 },
    { id: 'F', y: 88 },
  ],
  stops: [
    { id: 'ENTRANCE', x: 5, y: 96, type: 'io' as const },
    { id: 'A05-3', x: 28, y: 18, hot: true },
    { id: 'C03-1', x: 20, y: 46 },
    { id: 'B12-2', x: 55, y: 32, hot: true },
    { id: 'D08-4', x: 42, y: 60 },
    { id: 'E15-2', x: 70, y: 74 },
    { id: 'PACKING', x: 94, y: 96, type: 'io' as const },
  ],
  heat: [
    { cx: 55, cy: 32, r: 8, v: 0.9 },
    { cx: 50, cy: 60, r: 11, v: 0.7 },
    { cx: 28, cy: 18, r: 7, v: 0.85 },
    { cx: 20, cy: 46, r: 6, v: 0.35 },
    { cx: 70, cy: 74, r: 7, v: 0.5 },
  ],
}

export function generateHeatmap(): { d: string; cells: number[] }[] {
  const days = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN']
  return days.map((d, r) => {
    const cells = Array.from({ length: 24 }, (_, h) => {
      const peak = (h >= 8 && h <= 11) || (h >= 18 && h <= 21)
      const mid = h >= 12 && h <= 17
      let v = peak ? 0.55 + Math.random() * 0.25 : mid ? 0.35 + Math.random() * 0.2 : 0.1 + Math.random() * 0.15
      if (r >= 5 && peak) v += 0.15
      if (r === 2 && h === 14) v = 0.95
      if (r === 4 && h === 19) v = 0.92
      if (r === 6 && h === 10) v = 0.88
      return Math.min(1, v)
    })
    return { d, cells }
  })
}

export const ACCENT_MAP: Record<string, string> = {
  blue: 'oklch(0.78 0.15 235)',
  amber: 'oklch(0.82 0.14 85)',
  violet: 'oklch(0.72 0.16 300)',
  cyan: 'oklch(0.82 0.13 200)',
  lime: 'oklch(0.85 0.17 130)',
}

export const ACCENT_DIM_MAP: Record<string, string> = {
  blue: 'oklch(0.50 0.10 235)',
  amber: 'oklch(0.55 0.10 85)',
  violet: 'oklch(0.50 0.11 300)',
  cyan: 'oklch(0.55 0.09 200)',
  lime: 'oklch(0.58 0.12 130)',
}
