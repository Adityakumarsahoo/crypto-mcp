import ccxt.async_support as ccxt_async
from app.exceptions import ExchangeError

_EXCHANGE_INSTANCES = {}

def get_exchange_instance(exchange_id: str):
    exchange_id = exchange_id.lower()
    if exchange_id in _EXCHANGE_INSTANCES:
        return _EXCHANGE_INSTANCES[exchange_id]
    if exchange_id not in ccxt_async.exchanges:
        raise ExchangeError(f"Exchange '{exchange_id}' not supported by ccxt.")
    exchange_cls = getattr(ccxt_async, exchange_id)
    instance = exchange_cls({'enableRateLimit': True})
    _EXCHANGE_INSTANCES[exchange_id] = instance
    return instance

async def fetch_ticker(exchange_id: str, symbol: str) -> dict:
    exchange = get_exchange_instance(exchange_id)
    try:
        ticker = await exchange.fetch_ticker(symbol)
        return {
            "exchange": exchange_id,
            "symbol": symbol,
            "timestamp": ticker.get("timestamp"),
            "datetime": ticker.get("datetime"),
            "bid": ticker.get("bid"),
            "ask": ticker.get("ask"),
            "last": ticker.get("last"),
            "high": ticker.get("high"),
            "low": ticker.get("low"),
            "baseVolume": ticker.get("baseVolume"),
            "info": ticker.get("info"),
        }
    except Exception as e:
        raise ExchangeError(f"Failed to fetch ticker: {str(e)}")

async def fetch_ohlcv(exchange_id: str, symbol: str, timeframe: str = "1m", since=None, limit=100):
    exchange = get_exchange_instance(exchange_id)
    try:
        ohlcv = await exchange.fetch_ohlcv(symbol, timeframe=timeframe, since=since, limit=limit)
        return {"exchange": exchange_id, "symbol": symbol, "ohlcv": ohlcv}
    except Exception as e:
        raise ExchangeError(f"Failed to fetch OHLCV: {str(e)}")

def supported_exchanges():
    return list(ccxt_async.exchanges)

async def close_all_exchanges():
    tasks = []
    for inst in list(_EXCHANGE_INSTANCES.values()):
        try:
            tasks.append(inst.close())
        except Exception:
            pass
    if tasks:
        import asyncio
        await asyncio.gather(*tasks, return_exceptions=True)
