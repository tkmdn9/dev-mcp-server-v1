"""Configuration management for Redmine MCP Server."""

import os
import logging
from typing import Optional
from pydantic import BaseModel, HttpUrl, Field, field_validator
from dotenv import load_dotenv

logger = logging.getLogger(__name__)


class RedmineConfig(BaseModel):
    """Redmine接続設定"""

    url: HttpUrl = Field(..., description="Redmine instance URL")
    api_key: str = Field(..., min_length=40, max_length=40, description="Redmine API key")
    verify_ssl: bool = Field(default=True, description="Verify SSL certificates")
    timeout: int = Field(default=30, description="Request timeout in seconds")

    @field_validator("url")
    @classmethod
    def validate_url_scheme(cls, v: HttpUrl) -> HttpUrl:
        """Validate that URL uses HTTP or HTTPS scheme."""
        scheme = str(v).split("://")[0].lower()
        if scheme not in ("http", "https"):
            raise ValueError("URL must use http or https scheme")
        return v

    @classmethod
    def from_env(cls) -> "RedmineConfig":
        """環境変数から設定を読み込む"""
        load_dotenv()

        # 必須フィールドの確認
        url = os.environ.get("REDMINE_URL")
        api_key = os.environ.get("REDMINE_API_KEY")

        if not url:
            raise KeyError("REDMINE_URL environment variable is required")
        if not api_key:
            raise KeyError("REDMINE_API_KEY environment variable is required")

        # オプションフィールド
        verify_ssl = os.getenv("REDMINE_VERIFY_SSL", "true").lower() == "true"
        timeout = int(os.getenv("REDMINE_TIMEOUT", "30"))

        # SSL検証無効化の警告
        if not verify_ssl:
            logger.warning(
                "SSL verification is disabled - this is insecure! "
                "Only use this in development environments."
            )

        return cls(
            url=url,
            api_key=api_key,
            verify_ssl=verify_ssl,
            timeout=timeout,
        )
