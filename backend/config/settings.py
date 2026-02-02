"""
Configuration settings for LUMINA Chatbot - Snowflake Only
"""
import os
from typing import Optional
from datetime import datetime, date
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Snowflake Database settings (required)
    SNOWFLAKE_ACCOUNT: str = os.getenv("SNOWFLAKE_ACCOUNT", "")
    SNOWFLAKE_USER: str = os.getenv("SNOWFLAKE_USER", "")
    SNOWFLAKE_PASSWORD: str = os.getenv("SNOWFLAKE_PASSWORD", "")
    SNOWFLAKE_DATABASE: str = os.getenv("SNOWFLAKE_DATABASE", "DEVIATIONS_DEV")
    SNOWFLAKE_SCHEMA: str = os.getenv("SNOWFLAKE_SCHEMA", "PUBLISH_LAYER")
    SNOWFLAKE_WAREHOUSE: str = os.getenv("SNOWFLAKE_WAREHOUSE", "")
    
    # Dashboard Configuration
    DASHBOARD_REFERENCE_DATE: Optional[str] = os.getenv("DASHBOARD_REFERENCE_DATE", "")
    
    # Default Time Filters (in months back from reference date)
    DEFAULT_TRENDS_MONTHS_BACK: int = int(os.getenv("DEFAULT_TRENDS_MONTHS_BACK", "24"))
    DEFAULT_TABLE_MONTHS_BACK: int = int(os.getenv("DEFAULT_TABLE_MONTHS_BACK", "3"))
    
    # AI settings - OpenAI (primary)
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    USE_OPENAI: bool = os.getenv("USE_OPENAI", "True").lower() == "true"
    MAX_TOKENS: int = int(os.getenv("MAX_TOKENS", "2000"))
    
    # OLLAMA settings (fallback)
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3.2:latest")
    
    # API settings
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", "8000"))
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-here")
    
    def get_reference_date(self) -> date:
        """Get reference date for dashboard calculations"""
        if self.DASHBOARD_REFERENCE_DATE:
            try:
                return datetime.strptime(self.DASHBOARD_REFERENCE_DATE, "%Y-%m-%d").date()
            except ValueError:
                print(f"⚠️ Invalid DASHBOARD_REFERENCE_DATE format: {self.DASHBOARD_REFERENCE_DATE}. Using system date.")
                return date.today()
        return date.today()
    
    def get_reference_date_str(self) -> str:
        """Get reference date as string for SQL queries"""
        return self.get_reference_date().strftime("%Y-%m-%d")
    
    def get_trends_start_date(self) -> date:
        """Get start date for trends/time series (reference date - trends months back)"""
        ref_date = self.get_reference_date()
        # Calculate months back
        year = ref_date.year
        month = ref_date.month - self.DEFAULT_TRENDS_MONTHS_BACK
        
        # Handle year rollover
        while month <= 0:
            month += 12
            year -= 1
            
        try:
            return date(year, month, 1)  # First day of the month
        except ValueError:
            # Fallback if date calculation fails
            return date(year, month, 1) if month <= 12 else date(year-1, 12, 1)
    
    def get_trends_start_date_str(self) -> str:
        """Get trends start date as string for SQL queries"""
        return self.get_trends_start_date().strftime("%Y-%m-%d")
    
    def get_table_start_date(self) -> date:
        """Get start date for table data (reference date - table months back)"""
        ref_date = self.get_reference_date()
        # Calculate months back - for "last N months" we want N complete months back
        year = ref_date.year
        month = ref_date.month - self.DEFAULT_TABLE_MONTHS_BACK + 1  # +1 to include current month
        
        # Handle year rollover
        while month <= 0:
            month += 12
            year -= 1
            
        try:
            return date(year, month, 1)  # First day of the month
        except ValueError:
            # Fallback if date calculation fails
            return date(year, month, 1) if month <= 12 else date(year-1, 12, 1)
    
    def get_table_start_date_str(self) -> str:
        """Get table start date as string for SQL queries"""
        return self.get_table_start_date().strftime("%Y-%m-%d")
    
    def get_filter_description(self, query_type: str) -> str:
        """Get human-readable description of applied time filter"""
        if query_type in ["visualization", "trends", "time_series"]:
            months = self.DEFAULT_TRENDS_MONTHS_BACK
            return f"Showing data from last {months} months ({months//12} years)" if months >= 12 else f"Showing data from last {months} months"
        else:
            months = self.DEFAULT_TABLE_MONTHS_BACK
            return f"Showing data from last {months} months"
    
    class Config:
        env_file = ".env"


settings = Settings()