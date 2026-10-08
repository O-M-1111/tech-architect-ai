from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"
    app_name: str = "Tech Architect AI"
    log_level: str = "INFO"

    database_url: str = "postgresql+psycopg://pcai:pcai_dev_pw@localhost:5432/pc_architect_ai"

    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    allowed_hosts: str = "localhost,127.0.0.1,testserver"
    max_body_bytes: int = 1_000_000
    https_only: bool = False

    rate_limit_enabled: bool = True
    rate_limit_default_per_minute: int = 120
    rate_limit_auth_per_minute: int = 10
    rate_limit_heavy_per_minute: int = 30
    rate_limit_burst: int = 20

    jwt_secret_key: str = "change-me-in-env"
    jwt_algorithm: str = "HS256"
    jwt_expires_minutes: int = 1440
    password_min_length: int = 8
    password_common_blocklist: str = (
        "password,12345678,password1,qwerty123,letmein1,admin123,"
        "welcome1,iloveyou,123456789,abc12345"
    )

    llm_provider: str = "none"
    llm_api_key: str = ""
    llm_model: str = "gpt-4o-mini"
    llm_timeout_seconds: int = 30
    llm_max_tokens: int = 400

    knowledge_base_dir: str = "../data/knowledge_base"
    rag_artifacts_dir: str = "./artifacts/rag"
    embedding_provider: str = "deterministic"
    embedding_model: str = "text-embedding-3-small"
    embedding_dim: int = 256
    chunk_size: int = 500
    chunk_overlap: int = 80
    retrieval_top_k: int = 4
    retrieval_min_score: float = 0.20


@lru_cache
def get_settings() -> Settings:
    return Settings()
