"""Unit tests for configuration module."""

import pytest
import logging
from pydantic import ValidationError
from redmine_mcp_server.config import RedmineConfig


def test_config_valid():
    """有効な設定でインスタンスを作成できる"""
    config = RedmineConfig(
        url="https://redmine.example.com",
        api_key="a" * 40,
        verify_ssl=True,
        timeout=30,
    )

    assert str(config.url) == "https://redmine.example.com/"
    assert config.api_key == "a" * 40
    assert config.verify_ssl is True
    assert config.timeout == 30


def test_config_http_url():
    """HTTP URLも受け付ける"""
    config = RedmineConfig(
        url="http://redmine.local",
        api_key="a" * 40,
    )

    assert str(config.url).startswith("http://")


def test_config_invalid_url_scheme():
    """無効なURLスキームを拒否"""
    with pytest.raises(ValidationError):
        RedmineConfig(
            url="ftp://redmine.example.com",
            api_key="a" * 40,
        )


def test_config_api_key_too_short():
    """APIキーが短すぎる場合はエラー"""
    with pytest.raises(ValidationError):
        RedmineConfig(
            url="https://redmine.example.com",
            api_key="short",
        )


def test_config_api_key_too_long():
    """APIキーが長すぎる場合はエラー"""
    with pytest.raises(ValidationError):
        RedmineConfig(
            url="https://redmine.example.com",
            api_key="a" * 41,
        )


def test_config_from_env_success(monkeypatch):
    """環境変数から正常に設定を読み込む"""
    monkeypatch.setenv("REDMINE_URL", "https://redmine.example.com")
    monkeypatch.setenv("REDMINE_API_KEY", "a" * 40)

    config = RedmineConfig.from_env()

    assert str(config.url) == "https://redmine.example.com/"
    assert config.api_key == "a" * 40
    assert config.verify_ssl is True
    assert config.timeout == 30


def test_config_from_env_with_optional_params(monkeypatch):
    """環境変数からオプションパラメータも読み込む"""
    monkeypatch.setenv("REDMINE_URL", "https://redmine.example.com")
    monkeypatch.setenv("REDMINE_API_KEY", "a" * 40)
    monkeypatch.setenv("REDMINE_VERIFY_SSL", "false")
    monkeypatch.setenv("REDMINE_TIMEOUT", "60")

    config = RedmineConfig.from_env()

    assert config.verify_ssl is False
    assert config.timeout == 60


def test_config_from_env_missing_url(monkeypatch):
    """URLが欠けている場合はエラー"""
    monkeypatch.delenv("REDMINE_URL", raising=False)
    monkeypatch.setenv("REDMINE_API_KEY", "a" * 40)

    with pytest.raises(KeyError, match="REDMINE_URL"):
        RedmineConfig.from_env()


def test_config_from_env_missing_api_key(monkeypatch):
    """APIキーが欠けている場合はエラー"""
    monkeypatch.setenv("REDMINE_URL", "https://redmine.example.com")
    monkeypatch.delenv("REDMINE_API_KEY", raising=False)

    with pytest.raises(KeyError, match="REDMINE_API_KEY"):
        RedmineConfig.from_env()


def test_config_from_env_ssl_warning(monkeypatch, caplog):
    """SSL検証無効化時に警告をログ出力する"""
    monkeypatch.setenv("REDMINE_URL", "https://redmine.example.com")
    monkeypatch.setenv("REDMINE_API_KEY", "a" * 40)
    monkeypatch.setenv("REDMINE_VERIFY_SSL", "false")

    with caplog.at_level(logging.WARNING):
        config = RedmineConfig.from_env()

    assert config.verify_ssl is False
    assert "SSL verification is disabled" in caplog.text
    assert "insecure" in caplog.text.lower()
