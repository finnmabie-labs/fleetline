"""Optional Redis read-through cache for shipment lookups (REDIS_URL)."""

from __future__ import annotations

import json
import os


class NoCache:
    def get(self, key: str) -> dict | None:
        return None

    def set(self, key: str, value: dict, ttl: int = 30) -> None:
        return None

    def drop(self, key: str) -> None:
        return None


class RedisCache:
    def __init__(self, url: str) -> None:
        import redis

        self._r = redis.Redis.from_url(url)

    def get(self, key: str) -> dict | None:
        raw = self._r.get(key)
        return json.loads(raw) if raw else None

    def set(self, key: str, value: dict, ttl: int = 30) -> None:
        self._r.set(key, json.dumps(value), ex=ttl)

    def drop(self, key: str) -> None:
        self._r.delete(key)


def from_env():
    url = os.environ.get("REDIS_URL")
    return RedisCache(url) if url else NoCache()
