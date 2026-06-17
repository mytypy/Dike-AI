import redis.asyncio as aioredis
from settings.settings import RedisSettings


redis_settings = RedisSettings()

redis = aioredis.Redis(host=redis_settings.HOST, port=redis_settings.PORT, decode_responses=True)