from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database
    database_url: str
    
    # Vapi API Keys
    vapi_public_key: str
    vapi_private_key: str
    
    # Server
    port: int = 8000
    environment: str = "development"
    debug: bool = True
    
    # Webhook
    webhook_path: str = "/webhook/vapi"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

