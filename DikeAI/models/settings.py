from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    LLM_URL: str
    HF_TOKEN: str
    API_TOKEN: str
    BOT_URL: str
    TELEGRAM_ADMIN: str
    BACKEND_URL: str
    SECRET_HEADER: str
    TELETHON_URL: str
    TELETHON_SECRET: str
    
    model_config = SettingsConfigDict(env_file='.env', env_prefix='APP_', extra='ignore')


class RabbitMqSettings(BaseSettings):
    DEFAULT_USER: str
    DEFAULT_PASS: str
    HOST: str
    PORT: int
    
    QUEUE: str
    ROUTING_KEY: str
    EXCHANGE: str
    
    SET_USER_ROUTING_KEY: str
    SET_USER_EXCHANGE: str
    
    model_config = SettingsConfigDict(env_file='.env', env_prefix='RABBITMQ_', extra='ignore')


class DatabaseSettings(BaseSettings):
    USER: str
    PASSWORD: str
    HOST: str
    PORT: int
    DB: str

    model_config = SettingsConfigDict(env_prefix='POSTGRES_', env_file='.env', extra='ignore')


class RedisSettings(BaseSettings):
    HOST: str
    PORT: int
    
    model_config = SettingsConfigDict(env_prefix='REDIS_', env_file='.env', extra='ignore')
    

class SearXNGSettings(BaseSettings):
    HOST: str
    PORT: int
    
    model_config = SettingsConfigDict(env_prefix='SEARXNG_', env_file='.env', extra='ignore')