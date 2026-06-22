import logging
from models.settings import RedisSettings
import redis.asyncio as aioredis
from constants import EXPIRE, MAX_REQUESTS


class Redis:
    
    def __init__(self):
        self.redis_settings = RedisSettings()
        self.redis = aioredis.Redis(host=self.redis_settings.HOST, port=self.redis_settings.PORT, decode_responses=True)
        
    async def check_or_set_limit(self, user_id: int):        
        key = f"rate_limit:{user_id}"
        count = await self.redis.incr(key)
        
        if count == 1:
            await self.redis.expire(key, EXPIRE)
            
        if count > MAX_REQUESTS:
            ttl = await self.redis.ttl(key)
            
            return ttl, False
        
        return 0, True

    async def init(self, retries_for_ping: int = 10):
        for i in range(1, retries_for_ping + 1):
            logging.info(f"Пробуем подклчюиться к Redis. Попытка №{i}")
            try:
                await redis.redis.ping()
                break
            except Exception as er:
                logging.error(f'Неудалось подключиться к Redis: {er}')
        else:
            raise RuntimeError('Неудалось подключиться к Redis')
            
        logging.info('Успешно подключились к Redis!')
        
    @property
    async def get_redis(self) -> aioredis.Redis:
        return self.redis
        
    async def close(self):
        await self.redis.aclose()


redis = Redis()