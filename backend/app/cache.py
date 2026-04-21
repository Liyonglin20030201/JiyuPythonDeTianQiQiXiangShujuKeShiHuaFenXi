from typing import Optional, Any, Dict
import json
import time
from app.config import settings


class MemoryCache:
    def __init__(self):
        self._cache: Dict[str, Any] = {}
        self._expiry: Dict[str, float] = {}

    async def get(self, key: str) -> Optional[Any]:
        if key in self._expiry and time.time() > self._expiry[key]:
            del self._cache[key]
            del self._expiry[key]
            return None
        
        if key in self._cache:
            try:
                return json.loads(self._cache[key])
            except (json.JSONDecodeError, TypeError):
                return self._cache[key]
        return None

    async def set(self, key: str, value: Any, expire: int = 3600) -> bool:
        try:
            if isinstance(value, (dict, list)):
                value = json.dumps(value)
            elif not isinstance(value, (str, bytes)):
                value = str(value)
            
            self._cache[key] = value
            self._expiry[key] = time.time() + expire
            return True
        except Exception:
            return False

    async def delete(self, key: str) -> bool:
        if key in self._cache:
            del self._cache[key]
            if key in self._expiry:
                del self._expiry[key]
            return True
        return False

    async def exists(self, key: str) -> bool:
        if key in self._expiry and time.time() > self._expiry[key]:
            del self._cache[key]
            del self._expiry[key]
            return False
        return key in self._cache

    async def flushdb(self):
        self._cache.clear()
        self._expiry.clear()

    async def close(self):
        pass


class RedisCache:
    def __init__(self, redis_url: str):
        self.redis_url = redis_url
        self._client = None

    async def _get_client(self):
        if self._client is None:
            import redis.asyncio as redis
            self._client = redis.from_url(
                self.redis_url,
                encoding="utf-8",
                decode_responses=False
            )
        return self._client

    async def get(self, key: str) -> Optional[Any]:
        try:
            client = await self._get_client()
            data = await client.get(key)
            if data is None:
                return None
            try:
                return json.loads(data)
            except (json.JSONDecodeError, TypeError):
                return data
        except Exception:
            return None

    async def set(self, key: str, value: Any, expire: int = 3600) -> bool:
        try:
            client = await self._get_client()
            if isinstance(value, (dict, list)):
                value = json.dumps(value)
            elif not isinstance(value, (str, bytes)):
                value = str(value)
            await client.setex(key, expire, value)
            return True
        except Exception:
            return False

    async def delete(self, key: str) -> bool:
        try:
            client = await self._get_client()
            result = await client.delete(key)
            return result > 0
        except Exception:
            return False

    async def exists(self, key: str) -> bool:
        try:
            client = await self._get_client()
            result = await client.exists(key)
            return result > 0
        except Exception:
            return False

    async def flushdb(self):
        try:
            client = await self._get_client()
            await client.flushdb()
        except Exception:
            pass

    async def close(self):
        if self._client is not None:
            try:
                await self._client.close()
            except Exception:
                pass
            self._client = None


class CacheService:
    def __init__(self):
        if settings.use_redis:
            self._backend = RedisCache(settings.REDIS_URL)
        else:
            self._backend = MemoryCache()

    async def get(self, key: str) -> Optional[Any]:
        return await self._backend.get(key)

    async def set(self, key: str, value: Any, expire: int = 3600) -> bool:
        return await self._backend.set(key, value, expire)

    async def delete(self, key: str) -> bool:
        return await self._backend.delete(key)

    async def exists(self, key: str) -> bool:
        return await self._backend.exists(key)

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

    async def clear(self):
        await self._backend.flushdb()

    async def close(self):
        await self._backend.close()


cache_service = CacheService()


async def get_cache_service() -> CacheService:
    return cache_service
