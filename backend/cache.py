"""Simple cache initializer for the backend.

This module provides `init_cache(redis_url)` which will try to connect
to a Redis server and expose a small `cache` object with ``get``, ``set``
and ``delete`` methods. If redis is not available, it falls back to a
process-local in-memory dict implementation so the application can run
without requiring Redis during development or while running tests.
"""
from typing import Any

cache = None


class SimpleDictCache:
    def __init__(self):
        self._store = {}

    def get(self, key: str):
        return self._store.get(key)

    def set(self, key: str, value: Any, ex: int = None):
        # ex ignored for in-memory fallback
        self._store[key] = value

    def delete(self, key: str):
        self._store.pop(key, None)


def init_cache(redis_url: str = None):
    """Initialize a cache backend.

    Args:
        redis_url: connection URL for redis (ignored by fallback)

    Returns: None. Exposes a module-level `cache` object.
    """
    global cache

    try:
        import redis

        # Use a simple redis client wrapper that provides get/set/delete
        class RedisCache:
            def __init__(self, url):
                self._client = redis.from_url(url) if url else redis.Redis()

            def get(self, key):
                v = self._client.get(key)
                return v.decode('utf-8') if isinstance(v, (bytes, bytearray)) else v

            def set(self, key, value, ex: int = None):
                self._client.set(key, value, ex=ex)

            def delete(self, key):
                self._client.delete(key)

        cache = RedisCache(redis_url)
    except Exception:
        # Redis not available — fall back to in-memory cache
        cache = SimpleDictCache()

    # Returning cache can be convenient for tests
    return cache
