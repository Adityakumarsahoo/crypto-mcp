import asyncio, json
from typing import Dict, Set
from fastapi import WebSocket
from app.exchange_client import fetch_ticker
from app.cache import get_cache, set_cache

class Broadcaster:
    def __init__(self):
        self.channels: Dict[str, Set[WebSocket]] = {}
        self._lock = asyncio.Lock()
        self._task = None
        self._running = False
        self.interval = 5

    async def start(self):
        if not self._running:
            self._running = True
            self._task = asyncio.create_task(self._poll_loop())

    async def stop(self):
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass

    async def subscribe(self, channel: str, websocket: WebSocket):
        async with self._lock:
            self.channels.setdefault(channel, set()).add(websocket)

    async def unsubscribe(self, channel: str, websocket: WebSocket):
        async with self._lock:
            if channel in self.channels:
                self.channels[channel].discard(websocket)
                if not self.channels[channel]:
                    del self.channels[channel]

    async def broadcast(self, channel: str, data: dict):
        connections = []
        async with self._lock:
            connections = list(self.channels.get(channel, set()))
        payload = json.dumps(data, default=str)
        for ws in connections:
            try:
                await ws.send_text(payload)
            except Exception:
                pass

    async def _poll_loop(self):
        while self._running:
            try:
                async with self._lock:
                    channels = list(self.channels.keys())
                for channel in channels:
                    try:
                        exchange, symbol = channel.split(':',1)
                    except Exception:
                        continue
                    cache_key = f"ticker:{exchange}:{symbol}"
                    try:
                        ticker = await fetch_ticker(exchange, symbol)
                    except Exception as e:
                        await self.broadcast(channel, {'error': str(e)})
                        continue
                    cached = get_cache(cache_key)
                    last = ticker.get('last')
                    if cached is None or cached.get('last') != last:
                        set_cache(cache_key, ticker)
                        await self.broadcast(channel, {'type': 'ticker', 'data': ticker})
                await asyncio.sleep(self.interval)
            except asyncio.CancelledError:
                break
            except Exception:
                await asyncio.sleep(self.interval)

broadcaster = Broadcaster()
