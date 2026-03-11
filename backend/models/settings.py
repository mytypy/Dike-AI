from pydantic_settings import BaseSettings, SettingsConfigDict


class JWTSecret(BaseSettings):
    SECRET: str
    ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int
    
    model_config = SettingsConfigDict(env_prefix="JWT_", extra='ignore', env_file='backend/.env')
    
    
class BotSecret(BaseSettings):
    TOKEN: str
    
    model_config = SettingsConfigDict(env_prefix="BOT_", extra='ignore', env_file='backend/.env')


class DatabaseSettings(BaseSettings):
    USER: str
    PASSWORD: str
    HOST: str
    PORT: int
    DB: str

    model_config = SettingsConfigDict(env_prefix='POSTGRES_', env_file='backend/.env', extra='ignore')