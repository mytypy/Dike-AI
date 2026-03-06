import redis.asyncio as aioredis
from constants import EXPIRE, MAX_REQUESTS


class Redis:
    
    __instance = None
    
    def __new__(cls, *args, **kwargs):
        if cls.__instance is None:
            cls.__instance = super().__new__(cls)
            cls.__instance.redis = aioredis.Redis(**kwargs)
        
        return cls.__instance
        
    async def check_or_set_limit(self, user_id: int):        
        key = f"rate_limit:{user_id}"
        count = await self.redis.incr(key)
        
        if count == 1:
            await self.redis.expire(key, EXPIRE)
            
        if count > MAX_REQUESTS:
            ttl = await self.redis.ttl(key)
            
            return ttl, False
        
        return 0, True