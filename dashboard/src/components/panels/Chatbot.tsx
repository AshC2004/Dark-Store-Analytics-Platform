import { useState, useRef, useEffect } from 'react'
import { sendMessage, type ChatResponse, type DashboardContext } from '../../api/chat'

interface ChatMsg {
  role: 'user' | 'bot'
  body: string
}

interface ChatbotProps {
  context?: DashboardContext | null
}

const SUGGESTIONS = [
  'Forecast SKU01042 for 14 days',
  'Optimize route A05-3, B12-2, C03-1',
  'Any staff anomalies this shift?',
  'Show products bought with milk',
]

export default function Chatbot({ context }: ChatbotProps) {
  const [log, setLog] = useState<ChatMsg[]>([
    { role: 'bot', body: 'Ready. Ask about KPIs, forecasts, routes, anomalies, or inventory.' },
  ])
  const [text, setText] = useState('')
  const [sending, setSending] = useState(false)
  const logRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (logRef.current) {
      logRef.current.scrollTop = logRef.current.scrollHeight
    }
  }, [log])

  const send = async () => {
    const msg = text.trim()
    if (!msg || sending) return
    setText('')
    setLog(prev => [...prev, { role: 'user', body: msg }])
    setSending(true)
    try {
      const res: ChatResponse = await sendMessage(msg, context ?? undefined)
      setLog(prev => [...prev, { role: 'bot', body: res.response }])
    } catch (err) {
      let errMsg = err instanceof Error ? err.message : 'Request failed'
      // Strip raw JSON/API details for cleaner display
      const jsonIdx = errMsg.indexOf('{')
      if (jsonIdx > 0) errMsg = errMsg.slice(0, jsonIdx).trim()
      if (errMsg.length > 120) errMsg = errMsg.slice(0, 120) + '\u2026'
      setLog(prev => [...prev, { role: 'bot', body: `Service unavailable: ${errMsg}. Check backend API key configuration.` }])
    } finally {
      setSending(false)
    }
  }

  return (
    <div className="panel">
      <div className="panel-head">
        <span className="idx">B /</span>
        <span>Ops Assistant</span>
        <div className="panel-meta">
          <span>groq {'\u00B7'} 8 tools</span>
        </div>
      </div>
      <div className="chat">
        <div className="chat-log" ref={logRef}>
          {log.map((m, i) =>
            m.role === 'user' ? (
              <div key={i} className="chat-msg user">{m.body}</div>
            ) : (
              <div key={i} className="chat-msg bot">
                <div className="who">Assistant</div>
                <div className="body">{m.body}</div>
              </div>
            )
          )}
          {sending && (
            <div className="chat-msg bot">
              <div className="who">Assistant</div>
              <div className="body" style={{ color: 'var(--fg-3)' }}>Thinking{'\u2026'}</div>
            </div>
          )}
        </div>
        <div className="chat-suggest">
          {SUGGESTIONS.map(s => (
            <button key={s} onClick={() => setText(s)} aria-label={`Suggest: ${s}`}>{s}</button>
          ))}
        </div>
        <form className="chat-input" onSubmit={e => { e.preventDefault(); send() }}>
          <span style={{ color: 'var(--fg-3)', fontFamily: 'var(--mono)' }}>{'\u203A'}</span>
          <input
            value={text}
            onChange={e => setText(e.target.value)}
            placeholder="Ask about operations\u2026"
          />
          <button type="submit" className="send" disabled={sending}>SEND</button>
        </form>
      </div>
    </div>
  )
}
