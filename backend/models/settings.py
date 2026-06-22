from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    GATEWAY_SERVER_URL: str
    DOMAIN: str
    SECRET_HEADER: str
    
    model_config = SettingsConfigDict(env_file='app/main/.env', env_prefix='APP_', extra='ignore')
    
    
class JWTSecret(BaseSettings):
    ACCESS_TOKEN_SECRET: str
    REFRESH_TOKEN_SECRET: str
    ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int
    REFRESH_TOKEN_EXPIRE_MINUTES: int
    
    model_config = SettingsConfigDict(env_prefix="JWT_", extra='ignore', env_file='app/main/.env')
    
    
class BotSecret(BaseSettings):
    TOKEN: str
    
    model_config = SettingsConfigDict(env_prefix="BOT_", extra='ignore', env_file='app/main/.env')


class DatabaseSettings(BaseSettings):
    USER: str
    PASSWORD: str
    HOST: str
    PORT: int
    DB: str
    PG_BOUNCER_PORT: int
    PG_BOUNCER_HOST: str

    model_config = SettingsConfigDict(env_prefix='POSTGRES_', env_file='app/main/.env', extra='ignore')
    

class RedisSettings(BaseSettings):
    HOST: str
    PORT: int
    
    model_config = SettingsConfigDict(env_prefix='REDIS_', env_file='app/main/.env', extra='ignore')
    

class RabbitMqSettings(BaseSettings):
    DEFAULT_USER: str
    DEFAULT_PASS: str
    HOST: str
    PORT: int
    
    SET_USER_QUEUE: str
    SET_USER_ROUTING_KEY: str
    SET_USER_EXCHANGE: str
    
    model_config = SettingsConfigDict(env_file='app/main/.env', env_prefix='RABBITMQ_', extra='ignore')