import { get } from './client'
import type { AffinityPairsResponse } from '../types/affinity'

export const fetchAffinityPairs = (topN = 20, minLift = 1.0) =>
  get<AffinityPairsResponse>(`/api/v1/affinity/pairs?top_n=${topN}&min_lift=${minLift}`)
