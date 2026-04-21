import redis.asyncio as redis
from typing import Optional, Any
import json
from app.config import settings


class CacheService:
    def __init__(self):
        self.redis_url = settings.REDIS_URL
        self._client: Optional[redis.Redis] = None

    async def get_client(self) -> redis.Redis:
        if self._client is None:
            self._client = redis.from_url(
                self.redis_url,
                encoding="utf-8",
                decode_responses=False
            )
        return self._client

    async def close(self):
        if self._client is not None:
            await self._client.close()
            self._client = None

    async def get(self, key: str) -> Optional[Any]:
        client = await self.get_client()
        data = await client.get(key)
        if data is None:
            return None
        try:
            return json.loads(data)
        except (json.JSONDecodeError, TypeError):
            return data

    async def set(self, key: str, value: Any, expire: int = 3600) -> bool:
        client = await self.get_client()
        try:
            if isinstance(value, (dict, list)):
                value = json.dumps(value)
            elif not isinstance(value, (str, bytes)):
                value = str(value)
            await client.setex(key, expire, value)
            return True
        except Exception:
            return False

    async def delete(self, key: str) -> bool:
        client = await self.get_client()
        result = await client.delete(key)
        return result > 0

    async def exists(self, key: str) -> bool:
        client = await self.get_client()
        result = await client.exists(key)
        return result > 0

    async def get_or_set(
        self,
        key: str,
        fallback_func,
        expire: int = 3600
    ) -> Any:
        cached = await self.get(key)
        if cached is not None:
            return cached
        value = await fallback_func()
        if value is not None:
            await self.set(key, value, expire)
        return value


cache_service = CacheService()


async def get_cache_service() -> CacheService:
    return cache_service
