from pydantic import Field
from pydantic_settings import BaseSettings
from typing import List, Optional
import os


class Settings(BaseSettings):
    # Application settings
    APP_NAME: str = "Anti-Counterfeit Blockchain API"
    VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Database settings
    DATABASE_URL: str = "postgresql://postgres:root123@localhost/anticounterfeit"

    # Security settings
    SECRET_KEY: str = "secret-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # CORS settings
    ALLOWED_HOSTS: List[str] = ["http://localhost:3000", "http://localhost:3001"]

    # Blockchain settings
    ETHEREUM_NETWORK: str = "localhost"  # localhost, sepolia, mainnet
    CONTRACT_ADDRESS: Optional[str] = "0xe7f1725E7734CE288F8367e1Bb143E90bb3F0512"
    INFURA_URL: Optional[str] = None
    PRIVATE_KEY: Optional[str] = None

    CLOUDINARY_CLOUD_NAME: str = Field(..., env="CLOUDINARY_CLOUD_NAME")
    CLOUDINARY_API_KEY: str = Field(..., env="CLOUDINARY_API_KEY")
    CLOUDINARY_API_SECRET: str = Field(..., env="CLOUDINARY_API_SECRET")

    # QR Code settings
    QR_CODE_STORAGE_PATH: str = "./static/qr_codes"  # probably gonna change it

    # Redis settings
    REDIS_URL: str = "redis://localhost:6379"

    # File upload settings
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    UPLOAD_DIR: str = "./uploads"

    # Email settings (for notifications)
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None

    # Rate limiting
    RATE_LIMIT_PER_MINUTE: int = 60

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

os.makedirs(settings.QR_CODE_STORAGE_PATH, exist_ok=True)
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
