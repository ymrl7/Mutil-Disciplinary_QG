from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional, List
import json


class Settings(BaseSettings):
    app_name: str = "多学科问题生成系统"
    app_version: str = "1.0.0"
    debug: bool = True
    
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    
    cors_origins: str = '["*"]'
    
    qwen_api_key: Optional[str] = None
    qwen_api_url: str = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
    qwen_model: str = "qwen3-max"
    
    secret_key: str = "your-secret-key-change-in-production-please"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24 * 7
    
    smtp_server: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: Optional[str] = None
    smtp_password: Optional[str] = None
    from_email: str = "noreply@example.com"
    
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)
    
    def get_cors_origins(self) -> List[str]:
        try:
            return json.loads(self.cors_origins)
        except json.JSONDecodeError:
            return self.cors_origins.split(",")


settings = Settings()
