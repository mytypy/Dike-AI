from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    LLM_URL: str
    HF_TOKEN: str
    API_TOKEN: str
    BOT_URL: str
    
    model_config = SettingsConfigDict(env_file='.env', env_prefix='APP_', extra='ignore')


class RabbitMqSettings(BaseSettings):
    DEFAULT_USER: str
    DEFAULT_PASS: str
    QUEUE: str
    HOST: str
    ROUTING_KEY: str
    EXCHANGE: str
    PORT: int
    
    model_config = SettingsConfigDict(env_file='.env', env_prefix='RABBITMQ_', extra='ignore')