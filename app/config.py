# app/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    
    # Core Server Config
    environment: str = "development"
    
    # Third-Party Keys (Left completely blank for safety)
    openai_api_key: str = Field(default="")
    vapi_api_key: str = Field(default="")
    twilio_account_sid: str = Field(default="")
    twilio_auth_token: str = Field(default="")

settings = Settings()