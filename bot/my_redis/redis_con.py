import logging
import redis.asyncio as aioredis
from settings.settings import RedisSettings


class Redis:
    
    def __init__(self):
        redis_settings = RedisSettings()
        self.redis = aioredis.Redis(host=redis_settings.HOST, port=redis_settings.PORT, decode_responses=True)

    async def init(self, retries_for_ping: int = 10):
        for i in range(1, retries_for_ping + 1):
            logging.info(f"Пробуем подклчюиться к Redis. Попытка №{i}")
            try:
                await redis.redis.ping()
                logging.info('Успешно подключились к Redis!')
                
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