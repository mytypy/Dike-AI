import redis.asyncio as aioredis
from models.settings import RedisSettings


class Redis:
    
    def __init__(self):
        redis_settings = RedisSettings()
        self.redis = aioredis.Redis(host=redis_settings.HOST, port=redis_settings.PORT, decode_responses=True)


redis = Redis()