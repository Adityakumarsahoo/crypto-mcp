import React, { useEffect, useState, useRef } from 'react'
import { fetchTicker } from './services/api'
import './styles.css'

export default function App() {
  const [exchange, setExchange] = useState('binance')
  const [symbol, setSymbol] = useState('BTC/USDT')
  const [ticker, setTicker] = useState(null)
  const [log, setLog] = useState([])
  const [wsConnected, setWsConnected] = useState(false)
  const wsRef = useRef(null)

  useEffect(() => {
    return () => { if (wsRef.current) wsRef.current.close() }
  }, [])

  const lookup = async () => {
    try {
      const data = await fetchTicker(exchange, symbol)
      setTicker(data.data)
      setLog(l => [`Fetched: ${new Date().toLocaleTimeString()}`, ...l].slice(0,10))
    } catch (e) {
      setLog(l => [`Error: ${e.message}`, ...l].slice(0,10))
    }
  }

  const connectWs = () => {
    const apiHost = import.meta.env.VITE_API_HOST || window.location.hostname
    const apiPort = import.meta.env.VITE_API_PORT ? Number(import.meta.env.VITE_API_PORT) : 8000
    const wsUrl = `${window.location.protocol === 'https:' ? 'wss' : 'ws'}://${apiHost}:${apiPort}/api/ws/subscribe/${exchange}/${encodeURIComponent(symbol)}`
    if (wsRef.current) wsRef.current.close()
    const ws = new WebSocket(wsUrl)
    ws.onopen = () => { setWsConnected(true); setLog(l => ['WS connected', ...l].slice(0,10)) }
    ws.onmessage = (ev) => {
      try {
        const payload = JSON.parse(ev.data)
        if (payload.type === 'ticker') {
          setTicker(payload.data)
          setLog(l => [`WS: ${new Date().toLocaleTimeString()} ${payload.data.exchange} ${payload.data.symbol} ${payload.data.last}`, ...l].slice(0,10))
        } else if (payload.error) {
          setLog(l => [`WS error: ${payload.error}`, ...l].slice(0,10))
        }
      } catch (err) {
        setLog(l => [`WS parse err: ${err}`, ...l].slice(0,10))
      }
    }
    ws.onclose = () => { setWsConnected(false); setLog(l => ['WS closed', ...l].slice(0,10)) }
    ws.onerror = (e) => { setWsConnected(false); setLog(l => ['WS error', ...l].slice(0,10)) }
    wsRef.current = ws
  }

  return (
    <>
      <div className="header">
        <h1>Crypto MCP</h1>
        <div className="status"><span className={wsConnected ? 'pulse ok' : 'pulse'}></span>{wsConnected ? 'WS connected' : 'WS disconnected'}</div>
      </div>
      <div className="container">
        <div className="controls">
          <div className="field">
            <span className="label">Exchange</span>
            <input className="input" value={exchange} onChange={e=>setExchange(e.target.value)} />
          </div>
          <div className="field">
            <span className="label">Symbol</span>
            <input className="input" value={symbol} onChange={e=>setSymbol(e.target.value)} />
          </div>
          <div className="actions">
            <button className="btn btn-primary" onClick={lookup}>Fetch Ticker</button>
            <button className="btn btn-secondary" onClick={connectWs}>Connect WS</button>
          </div>
        </div>
        <div className="grid">
          <div className="card">
            <h2>Ticker</h2>
            <div className="card-body">
              {ticker ? (
                <>
                  <div className="price">{ticker.last ?? '-'} <span className="symbol">{ticker.exchange} • {ticker.symbol}</span></div>
                  <div className="ticker-meta">
                    <div>Bid {ticker.bid ?? '-'}</div>
                    <div>Ask {ticker.ask ?? '-'}</div>
                    <div>High {ticker.high ?? '-'}</div>
                    <div>Low {ticker.low ?? '-'}</div>
                  </div>
                  <div className="pre">{JSON.stringify(ticker, null, 2)}</div>
                </>
              ) : (
                <div className="symbol">No ticker yet. Click Fetch.</div>
              )}
            </div>
          </div>
          <div className="card">
            <h2>Activity Log</h2>
            <div className="card-body">
              <ul className="log-list">
                {log.map((l, i) => <li className="log-item" key={i}>{l}</li>)}
              </ul>
            </div>
          </div>
        </div>
        <div className="gif">
          <h2>Demo GIF</h2>
          <img src="/static/crypto_mcp_demo.gif" alt="demo gif" />
        </div>
      </div>
    </>
  )
}
