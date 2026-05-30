/**
 * Tests for the API client — specifically that X-API-Key header is sent
 * and that auth headers are omitted when VITE_API_KEY is not set.
 */
import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest'

// We test the module-level behaviour by mocking fetch
const mockFetch = vi.fn()
vi.stubGlobal('fetch', mockFetch)

// Helper to load a fresh module with a given env
async function loadClient(apiKey: string | undefined) {
  vi.resetModules()
  if (apiKey !== undefined) {
    vi.stubEnv('VITE_API_KEY', apiKey)
  } else {
    vi.unstubAllEnvs()
  }
  return import('../api/client')
}

beforeEach(() => {
  mockFetch.mockResolvedValue({
    ok: true,
    json: async () => ({ data: 'ok' }),
  } as Response)
})

afterEach(() => {
  vi.resetAllMocks()
  vi.unstubAllEnvs()
})

describe('get()', () => {
  it('sends X-API-Key header when VITE_API_KEY is set', async () => {
    const { get } = await loadClient('my-secret-key')
    await get('/api/v1/data/kpis')

    const [, init] = mockFetch.mock.calls[0]
    expect((init as RequestInit).headers).toMatchObject({ 'X-API-Key': 'my-secret-key' })
  })

  it('omits X-API-Key header when VITE_API_KEY is empty', async () => {
    const { get } = await loadClient('')
    await get('/api/v1/data/kpis')

    const [, init] = mockFetch.mock.calls[0]
    const headers = (init as RequestInit).headers as Record<string, string>
    expect(headers['X-API-Key']).toBeFalsy()
  })

  it('throws on non-ok response', async () => {
    mockFetch.mockResolvedValueOnce({ ok: false, status: 401, statusText: 'Unauthorized' } as Response)
    const { get } = await loadClient('key')
    await expect(get('/api/v1/data/kpis')).rejects.toThrow('401')
  })
})

describe('post()', () => {
  it('sends Content-Type and X-API-Key headers', async () => {
    const { post } = await loadClient('my-key')
    await post('/api/v1/forecast/sku', { sku_id: 'SKU_001' })

    const [, init] = mockFetch.mock.calls[0]
    const headers = (init as RequestInit).headers as Record<string, string>
    expect(headers['Content-Type']).toBe('application/json')
    expect(headers['X-API-Key']).toBe('my-key')
  })
})
