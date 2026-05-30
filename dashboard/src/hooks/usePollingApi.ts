import { useState, useEffect, useCallback, useRef } from 'react'

interface UsePollingApiResult<T> {
  data: T | null
  loading: boolean
  error: string | null
  lastUpdated: Date | null
  refetch: () => void
}

export function usePollingApi<T>(
  fetcher: () => Promise<T>,
  deps: unknown[] = [],
  options: { intervalMs: number; enabled: boolean } = { intervalMs: 30000, enabled: true }
): UsePollingApiResult<T> {
  const [data, setData] = useState<T | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null)
  const fetcherRef = useRef(fetcher)
  fetcherRef.current = fetcher
  const reqId = useRef(0)

  const load = useCallback(async (isBackground = false) => {
    const id = ++reqId.current
    if (!isBackground) setLoading(true)
    try {
      const result = await fetcherRef.current()
      // Discard stale responses
      if (id !== reqId.current) return
      setData(result)
      setError(null)
      setLastUpdated(new Date())
    } catch (err) {
      if (id !== reqId.current) return
      setError(err instanceof Error ? err.message : 'Unknown error')
    } finally {
      if (id === reqId.current && !isBackground) setLoading(false)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps)

  // Initial fetch
  useEffect(() => {
    load(false)
  }, [load])

  // Polling
  useEffect(() => {
    if (!options.enabled || options.intervalMs <= 0) return
    const id = setInterval(() => load(true), options.intervalMs)
    return () => clearInterval(id)
  }, [load, options.enabled, options.intervalMs])

  return { data, loading, error, lastUpdated, refetch: () => load(false) }
}
