"""Application settings loaded from environment variables."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # LLM
    openai_api_key: str
    openai_model: str = "gpt-4o"
    openai_base_url: str = "https://api.openai.com/v1"

    # Neo4j
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "travel-agent-secret"
    neo4j_database: str = "neo4j"

    # OSRM (optional)
    osrm_server: str = "http://localhost:5000"

    # App
    app_name: str = "Travel Agent"
    debug: bool = False
    log_level: str = "info"

    # Rate limiting
    rate_limit_requests: int = 60
    rate_limit_window: int = 3600

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
