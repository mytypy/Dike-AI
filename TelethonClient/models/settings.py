from pydantic_settings import BaseSettings, SettingsConfigDict


class QdrantSettings(BaseSettings):
    HOST: str
    PORT: int
    
    model_config = SettingsConfigDict(env_file='.env', env_prefix='QDRANT_', extra='ignore')
    

class RelayerSettings(BaseSettings):
    API_HASH: str
    API_ID: int
    
    model_config = SettingsConfigDict(env_file='.env', env_prefix='TELETHON_', extra='ignore')


class DikeAISettings(BaseSettings):
    PASSWORD: str
    
    model_config = SettingsConfigDict(env_file='.env', env_prefix='DIKEAI_', extra='ignore')
    

class RunpodSettings(BaseSettings):
    URL: str
    PASSWORD: str
    
    model_config = SettingsConfigDict(env_file='.env', env_prefix='RUNPOD_', extra='ignore')


class RabbitMqSettings(BaseSettings):
    DEFAULT_USER: str
    DEFAULT_PASS: str
    HOST: str
    PORT: int

    EXCHANGE: str
    SET_NEWS_QUEUE: str
    SET_NEWS_ROUTING_KEY: str
    RETRY_NEWS_QUEUE: str
    RETRY_NEWS_ROUTING_KEY: str
    
    model_config = SettingsConfigDict(env_file='.env', env_prefix='RABBITMQ_', extra='ignore')