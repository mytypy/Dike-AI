from pydantic_settings import BaseSettings, SettingsConfigDict


class QdrantSettings(BaseSettings):
    HOST: str
    PORT: int
    
    model_config = SettingsConfigDict(env_file='TelethonClient/.env', env_prefix='QDRANT_', extra='ignore')
    

class RelayerSettings(BaseSettings):
    API_HASH: str
    API_ID: int
    
    model_config = SettingsConfigDict(env_file='TelethonClient/.env', env_prefix='TELETHON_', extra='ignore')


class DikeAISettings(BaseSettings):
    PASSWORD: str
    
    model_config = SettingsConfigDict(env_file='TelethonClient/.env', env_prefix='DIKEAI_', extra='ignore')
    

class RunpodSettings(BaseSettings):
    URL: str
    PASSWORD: str
    
    model_config = SettingsConfigDict(env_file='TelethonClient/.env', env_prefix='RUNPOD_', extra='ignore')