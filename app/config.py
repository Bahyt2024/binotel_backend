from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    # Binotel API Configuration
    binotel_api_key: str = "a0658b-a688366"
    binotel_secret: str = "8fa44c-9dd53c-2f890c-37d5c3-22d8765e"
    binotel_company_id: str = "14493"
    binotel_ip: str = "88.204.156.252"
    binotel_base_url: str = "https://api.binotel.com/api/4.0"  # Используем только API 4.0
    
    # WhatsApp 360dialog Configuration
    whatsapp_api_key: str = "y0zPqGCEHCMSTtTxIqsgVxuzAK"
    whatsapp_webhook_url: str = "https://waba-v2.360dialog.io"
    whatsapp_phone_number: str = "77714862464"
    whatsapp_base_url: str = "https://waba-v2.360dialog.io"
    whatsapp_api_url: str = "https://waba-v2.360dialog.io"
    
    # Google Sheets Configuration
    google_sheets_credentials_file: str = "credentials.json"
    google_sheets_spreadsheet_id: str = "1AJ92hgazKlE_LYo6HafOZATlEHWlnxrMdEhRlS2E_Lc"  # ID таблицы Google Sheets
    google_sheets_sheet_name: str = "clients"
    
    # Application Configuration
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    debug: bool = True
    timezone: str = "Asia/Almaty"
    
    # Workflow Configuration
    workflow1_interval_minutes: int = 5
    workflow2_hour: int = 10
    workflow2_minute: int = 0
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Создаем экземпляр настроек
settings = Settings() 