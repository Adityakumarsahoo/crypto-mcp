const apiHost = import.meta.env.VITE_API_HOST || window.location.hostname
const apiPort = import.meta.env.VITE_API_PORT ? Number(import.meta.env.VITE_API_PORT) : 8000

export async function fetchTicker(exchange, symbol) {
  const enc = encodeURIComponent(symbol)
  const url = `http://${apiHost}:${apiPort}/api/ticker/${exchange}/${enc}`
  const res = await fetch(url)
  if (!res.ok) throw new Error(`HTTP ${res.status}`)
  return await res.json()
}
