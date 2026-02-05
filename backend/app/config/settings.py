"""
Application Configuration Settings
"""
from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Backend Configuration
    backend_host: str = "localhost"
    backend_port: int = 8000
    debug: bool = True
    
    # Frontend Configuration
    frontend_url: str = "http://localhost:5173"
    frontend_prod_url: str = "https://yourdomain.com"
    
    # Database
    database_url: str = "sqlite:///./mcp_academic.db"
    mongodb_url: str = "mongodb://localhost:27017/mcp_academic"
    
    # LLM Configuration
    gemini_api_key: str = ""
    gemini_model: str = "gemini-pro"
    anthropic_api_key: Optional[str] = None
    
    # Security
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # MCP Configuration
    mcp_servers_config_path: str = "./config/mcp_servers.json"
    mcp_log_level: str = "INFO"
    
    # Email Configuration
    smtp_server: Optional[str] = None
    smtp_port: Optional[int] = None
    smtp_username: Optional[str] = None
    smtp_password: Optional[str] = None
    
    # Redis Configuration
    redis_url: Optional[str] = None
    
    # AWS Configuration
    aws_access_key_id: Optional[str] = None
    aws_secret_access_key: Optional[str] = None
    aws_s3_bucket_name: Optional[str] = None
    aws_region: str = "us-east-1"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
