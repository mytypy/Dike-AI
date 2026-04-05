from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    DEFAULT_USER: str
    DEFAULT_PASS: str
    HOST: str
    QUEUE: str
    ROUTING_KEY: str
    EXCHANGE: str
    PORT: int
    
    model_config = SettingsConfigDict(env_file='.env', env_prefix='RABBITMQ_', extra='ignore')


class RedisSettings(BaseSettings):
    HOST: str
    PORT: int
    
    model_config = SettingsConfigDict(env_file='.env', env_prefix='RABBITMQ_', extra='ignore')