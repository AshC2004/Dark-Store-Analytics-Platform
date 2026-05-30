import { chatPost } from './client'

export interface DashboardContext {
  kpis?: {
    total_orders_today: number
    on_time_rate: number
    backlog: number
    avg_fulfillment_minutes: number
    revenue_today: number
    active_alerts: number
    critical_alerts: number
  }
  alerts?: { severity: string; message: string }[]
  low_stock_count?: number
  low_stock_items?: { sku_id: string; product_name: string; current_stock: number }[]
  order_summary?: { total: number; pending: number; picking: number; packing: number; delivered: number }
}

export interface ChatResponse {
  response: string
  mode?: 'ai' | 'fallback'
  [key: string]: unknown
}

export const sendMessage = (message: string, context?: DashboardContext) =>
  chatPost<ChatResponse>('/chat', { message, context })
