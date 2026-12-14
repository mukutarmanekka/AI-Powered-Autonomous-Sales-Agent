from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_env: str = "development"
    database_url: str = "sqlite:///./sales_agent.db"
    frontend_origin: str = "http://localhost:3000"
    deepseek_api_key: str = ""
    deepseek_model: str = "deepseek-flash"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
