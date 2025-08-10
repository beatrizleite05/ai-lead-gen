from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql://leadgen_user:leadgen_password@localhost:5434/leadgen_db"
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    
    # JWT
    secret_key: str = "your-secret-key-here"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # LinkedIn API
    linkedin_client_id: str = ""
    linkedin_client_secret: str = ""
    linkedin_redirect_uri: str = "http://localhost:8000/auth/linkedin/callback"
    linkedin_access_token: str = ""
    
    # MCP Server
    linkedin_mcp_host: str = "localhost"
    linkedin_mcp_port: int = 3001
    
    # AI Services
    openai_api_key: str = ""
    openai_api_base: str = "https://api.openai.com/v1"
    scraperapi_key: str = ""
    
    # Email Verification Services
    hunter_api_key: str = ""
    zerobounce_api_key: str = ""
    
    # Application Settings
    environment: str = "development"
    debug: bool = True
    log_level: str = "INFO"
    
    # CORS
    allowed_origins: List[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

    # API
    api_v1_str: str = "/api/v1"
    project_name: str = "AI Lead Generation Platform"
    
    # Rate Limiting
    linkedin_rate_limit_per_minute: int = 30
    linkedin_rate_limit_per_hour: int = 500
    linkedin_rate_limit_per_day: int = 5000
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()