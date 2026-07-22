"""Application configuration.

Values come from the environment, or from a file when the corresponding ``*_FILE``
variable is set. The ``_FILE`` indirection is what lets the app consume Docker Swarm
secrets mounted at ``/run/secrets/...`` without an entrypoint shim, per cluster policy
(secrets are never passed in ``environment:``).
"""

import os
from functools import lru_cache
from pathlib import Path
from typing import List, Optional

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Values that must never survive into a running deployment.
_PLACEHOLDER_SECRETS = {
    "your-secret-key",
    "your-secret-key-change-in-production",
    "change-me",
    "",
}


def _read_secret_file(env_var: str) -> Optional[str]:
    """Return the stripped contents of the file named by ``env_var``, if set."""
    path = os.environ.get(env_var)
    if not path:
        return None
    try:
        return Path(path).read_text(encoding="utf-8").strip()
    except OSError as exc:
        raise RuntimeError(f"Could not read secret file from {env_var}={path}: {exc}") from exc


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Security
    secret_key: str = ""
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 10080  # 7 days

    # Database
    database_url: str = "sqlite+aiosqlite:///biodatafuse.db"

    # Comma-separated in the environment, list in code.
    cors_origins: List[str] = ["http://localhost:3000"]

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _split_origins(cls, value):
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    @model_validator(mode="after")
    def _resolve_and_validate_secrets(self):
        # A *_FILE variable wins over the plain variable: on the cluster the secret is a
        # file, and we never want a stale env value to shadow it.
        file_secret = _read_secret_file("SECRET_KEY_FILE")
        if file_secret:
            self.secret_key = file_secret

        if self.secret_key.strip() in _PLACEHOLDER_SECRETS:
            raise RuntimeError(
                "SECRET_KEY is unset or still a placeholder. Set SECRET_KEY, or point "
                "SECRET_KEY_FILE at a secret file (e.g. /run/secrets/biodatafuse_secret_key). "
                "Generate one with: python -c 'import secrets; print(secrets.token_urlsafe(64))'"
            )

        file_db_url = _read_secret_file("DATABASE_URL_FILE")
        if file_db_url:
            self.database_url = file_db_url

        return self


@lru_cache
def get_settings() -> Settings:
    """Cached settings instance. Raises at first call if the configuration is invalid."""
    return Settings()
