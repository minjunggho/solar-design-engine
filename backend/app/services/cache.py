"""Thin async Redis JSON cache wrapper."""
from __future__ import annotations

import json
from typing import Any

import redis.asyncio as aioredis

from app.core.config import settings

_redis: aioredis.Redis | None = None


def get_redis() -> aioredis.Redis:
    global _redis
    if _redis is None:
        _redis = aioredis.from_url(
            settings.REDIS_URL, encoding="utf-8", decode_responses=True
        )
    return _redis


async def cache_get(key: str) -> Any | None:
    try:
        raw = await get_redis().get(key)
    except Exception:
        return None  # cache is best-effort; never block on it
    return json.loads(raw) if raw else None


async def cache_set(key: str, value: Any, ttl_seconds: int) -> None:
    try:
        await get_redis().set(key, json.dumps(value), ex=ttl_seconds)
    except Exception:
        pass  # best-effort
