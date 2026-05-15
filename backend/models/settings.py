from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    GATEWAY_SERVER_URL: str
    DOMAIN: str
    
    model_config = SettingsConfigDict(env_file='.env', env_prefix='APP_', extra='ignore')
    
    
class JWTSecret(BaseSettings):
    SECRET: str
    REFRESH_SECRET: str
    ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int
    REFRESH_TOKEN_EXPIRE_MINUTES: int
    
    model_config = SettingsConfigDict(env_prefix="JWT_", extra='ignore', env_file='.env')
    
    
class BotSecret(BaseSettings):
    TOKEN: str
    
    model_config = SettingsConfigDict(env_prefix="BOT_", extra='ignore', env_file='.env')


class DatabaseSettings(BaseSettings):
    USER: str
    PASSWORD: str
    HOST: str
    PORT: int
    DB: str

    model_config = SettingsConfigDict(env_prefix='POSTGRES_', env_file='.env', extra='ignore')