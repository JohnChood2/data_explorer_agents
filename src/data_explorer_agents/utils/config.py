"""Load hosts, ports, and database URLs from config.yaml.

Every value can be overridden by an environment variable named
``DATA_EXPLORER_<APP>_<FIELD>``, for example ``DATA_EXPLORER_AI_PORT``. The
fields are ``HOST``, ``PORT``, ``DATABASE_URL``, and ``BASE_URL``. Set
``DATA_EXPLORER_CONFIG`` to read a different YAML file.
"""

from __future__ import annotations

import os
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator

ENV_PREFIX = "DATA_EXPLORER"
DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.yaml"
CONFIG_PATH = Path(os.environ.get(f"{ENV_PREFIX}_CONFIG", DEFAULT_CONFIG_PATH))


class ServiceConfig(BaseModel):
    """Where one app listens, how others reach it, and the database it can call."""

    model_config = ConfigDict(extra="forbid")

    host: str = Field(min_length=1)
    port: int = Field(ge=1, le=65535)
    database_url: str = Field(min_length=1)
    base_url: str | None = None

    @field_validator("host")
    @classmethod
    def strip_host(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("host must not be blank")
        return stripped

    @field_validator("database_url")
    @classmethod
    def strip_database_url(cls, value: str) -> str:
        stripped = value.strip().rstrip("/")
        if not stripped:
            raise ValueError("database_url must not be blank")
        return stripped

    @field_validator("base_url")
    @classmethod
    def strip_base_url(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip().rstrip("/")
        return stripped or None

    @property
    def url(self) -> str:
        """HTTP origin other apps use to reach this app.

        ``base_url`` when set, such as a Kubernetes service name. Otherwise it is
        built from the host and port the app listens on.
        """
        return self.base_url or f"http://{self.host}:{self.port}"


class Config(BaseModel):
    """Settings for the four apps."""

    model_config = ConfigDict(extra="forbid")

    ai: ServiceConfig
    backend: ServiceConfig
    database: ServiceConfig
    ui: ServiceConfig


def _apply_env_overrides(raw: dict) -> None:
    """Replace values in ``raw`` with any ``DATA_EXPLORER_<APP>_<FIELD>`` variables."""
    for app, section in raw.items():
        if not isinstance(section, dict):
            continue
        for field in ("host", "port", "database_url", "base_url"):
            value = os.environ.get(f"{ENV_PREFIX}_{str(app).upper()}_{field.upper()}")
            if value is not None:
                section[field] = value


def load_config(path: Path = CONFIG_PATH) -> Config:
    """Read ``config.yaml``, apply environment overrides, and return the four sections."""
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"config file not found: {path}") from exc
    raw = yaml.safe_load(text)
    if not isinstance(raw, dict):
        raise ValueError(f"{path} must contain a mapping of services")
    _apply_env_overrides(raw)
    return Config.model_validate(raw)


config = load_config()
