from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    DATABASE_URL: str
    COINGECKO_API_KEY: str
    COINPAPRIKA_API_KEY: str

    AWS_REGION: str
    AWS_ACCOUNT_ID: str

    ECR_REPO: str
    CLUSTER_NAME: str
    SERVICE_NAME: str
    TASK_FAMILY: str

    model_config = {
        "env_file": ".env",
        "case_sensitive": True
    }


settings = Settings()
