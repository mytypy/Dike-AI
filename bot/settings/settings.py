from pydantic_settings import BaseSettings, SettingsConfigDict


class BotSettings(BaseSettings):
    TOKEN: str
    
    model_config = SettingsConfigDict(env_file='.env', env_prefix='BOT_', extra='ignore')


class AppSettings(BaseSettings):
    SERVER_URL: str
    WEBAPP_URL: str
    
    model_config = SettingsConfigDict(env_file='.env', env_prefix='APP_', extra='ignore')
    

class RedisSettings(BaseSettings):
    HOST: str
    PORT: int
    
    model_config = SettingsConfigDict(env_prefix='REDIS_', env_file='.env', extra='ignore')