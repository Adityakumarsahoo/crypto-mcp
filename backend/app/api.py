from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from typing import Optional
from app.exchange_client import fetch_ticker, fetch_ohlcv, supported_exchanges
from app.exceptions import ExchangeError
from app.cache import get_cache, set_cache
from app.broadcaster import broadcaster

router = APIRouter()

@router.get('/ping')
async def ping():
    return {'status':'ok','service':'crypto-mcp'}

@router.get('/exchanges')
async def list_exchanges():
    ex = supported_exchanges()
    return {'count': len(ex), 'exchanges': ex[:200]}

@router.get('/ticker/{exchange_id}/{symbol:path}')
async def ticker_endpoint(exchange_id: str, symbol: str, use_cache: bool = Query(True)):
    cache_key = f"ticker:{exchange_id}:{symbol}"
    if use_cache:
        cached = get_cache(cache_key)
        if cached:
            return {'from_cache': True, 'data': cached}
    try:
        ticker = await fetch_ticker(exchange_id, symbol)
        set_cache(cache_key, ticker)
        return {'from_cache': False, 'data': ticker}
    except ExchangeError as e:
        raise e

@router.get('/ohlcv/{exchange_id}/{symbol:path}')
async def ohlcv_endpoint(exchange_id: str, symbol: str, timeframe: str = Query('1m'), since: Optional[int] = Query(None), limit: Optional[int] = Query(100)):
    try:
        result = await fetch_ohlcv(exchange_id, symbol, timeframe=timeframe, since=since, limit=limit)
        return result
    except ExchangeError as e:
        raise e

@router.websocket('/ws/subscribe/{exchange_id}/{symbol:path}')
async def websocket_subscribe(websocket: WebSocket, exchange_id: str, symbol: str):
    channel = f'{exchange_id}:{symbol}'
    await websocket.accept()
    await broadcaster.subscribe(channel, websocket)
    try:
        while True:
            msg = await websocket.receive_text()
            if msg.lower() == 'ping':
                await websocket.send_text('{"pong": true}')
    except WebSocketDisconnect:
        await broadcaster.unsubscribe(channel, websocket)
    except Exception:
        await broadcaster.unsubscribe(channel, websocket)
        try:
            await websocket.close()
        except Exception:
            pass
