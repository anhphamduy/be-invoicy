from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Invoicy"
    debug: bool = True

    supabase_url: str
    supabase_service_key: str
    database_url: str

    openai_api_key: str
    openai_model: str = "gpt-4o"

    sap_mock_endpoint: str = "http://localhost:8000/api/sap/mock"

    log_dir: str = "logs"
    csv_log_file: str = "logs/invoice_processing.csv"


settings = Settings()

