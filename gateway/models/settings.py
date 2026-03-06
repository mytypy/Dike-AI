from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    DEFAULT_USER: str
    DEFAULT_PASS: str
    
    model_config = SettingsConfigDict(env_file='.env', env_prefix='RABBITMQ_')