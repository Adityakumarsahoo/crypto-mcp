from cachetools import TTLCache
from threading import RLock
from typing import Any

_CACHE = TTLCache(maxsize=1000, ttl=10)
_LOCK = RLock()

def get_cache(key: str) -> Any:
    with _LOCK:
        return _CACHE.get(key)

def set_cache(key: str, value: Any, ttl: int | None = None):
    with _LOCK:
        _CACHE[key] = value

def clear_cache():
    with _LOCK:
        _CACHE.clear()
