from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

class Settings(BaseSettings):
    PROJECT_NAME: str = "CreditBridge API"
    VERSION: str = "0.1.0"
    DESCRIPTION: str = "AI-Driven Alternative Credit Scoring Platform for the Underbanked"
    API_V1_STR: str = "/api/v1"
    
    ENVIRONMENT: str = "development"
    SECRET_KEY: str = "dev_secret_key_change_in_production_12345"
    
    # MySQL Database Connection
    DATABASE_URL: str = "mysql+pymysql://creditbridge_user:creditbridge_pass@localhost:3306/creditbridge_db"

    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]
    
    # Document Upload Security & Retention Settings
    MAX_FILE_SIZE_MB: int = 10
    MAX_DOCUMENTS_PER_REQUEST: int = 5
    DOCUMENT_RETENTION_HOURS: int = 24

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
