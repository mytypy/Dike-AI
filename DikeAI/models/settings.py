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
    
    model_config = SettingsConfigDict(env_file='.env', env_prefix='RABBITMQ_', extra='ignore')


class DatabaseSettings(BaseSettings):
    USER: str
    PASSWORD: str
    HOST: str
    PORT: int
    DB: str

    model_config = SettingsConfigDict(env_prefix='POSTGRES_', env_file='.env', extra='ignore')