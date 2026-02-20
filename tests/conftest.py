"""Shared pytest fixtures for testing."""

import pytest
import httpx
import respx
from redmine_mcp_server.config import RedmineConfig


@pytest.fixture
def valid_config():
    """有効なRedmine設定"""
    return RedmineConfig(
        url="https://redmine.example.com",
        api_key="a" * 40,
        verify_ssl=True,
        timeout=30,
    )


@pytest.fixture
def mock_redmine():
    """Redmine API のモック"""
    with respx.mock:
        # チケット一覧の成功レスポンス
        respx.get("https://redmine.example.com/issues.json").mock(
            return_value=httpx.Response(
                200,
                json={
                    "issues": [
                        {
                            "id": 1,
                            "subject": "Test issue 1",
                            "status": {"id": 1, "name": "New"},
                            "priority": {"id": 2, "name": "Normal"},
                        },
                        {
                            "id": 2,
                            "subject": "Test issue 2",
                            "status": {"id": 2, "name": "In Progress"},
                            "priority": {"id": 3, "name": "High"},
                        },
                    ],
                    "total_count": 2,
                    "offset": 0,
                    "limit": 25,
                }
            )
        )

        # チケット詳細の成功レスポンス
        respx.get("https://redmine.example.com/issues/1.json").mock(
            return_value=httpx.Response(
                200,
                json={
                    "issue": {
                        "id": 1,
                        "subject": "Test issue",
                        "description": "Test description",
                        "status": {"id": 1, "name": "New"},
                        "priority": {"id": 2, "name": "Normal"},
                        "project": {"id": 1, "name": "Test Project"},
                        "author": {"id": 1, "name": "John Doe"},
                        "created_on": "2024-01-01T00:00:00Z",
                        "updated_on": "2024-01-02T00:00:00Z",
                        "journals": [],
                        "attachments": [],
                    }
                }
            )
        )

        # チケット404エラー
        respx.get("https://redmine.example.com/issues/999.json").mock(
            return_value=httpx.Response(404, json={"error": "Not found"})
        )

        # プロジェクト一覧の成功レスポンス
        respx.get("https://redmine.example.com/projects.json").mock(
            return_value=httpx.Response(
                200,
                json={
                    "projects": [
                        {
                            "id": 1,
                            "name": "Test Project",
                            "identifier": "test-project",
                            "description": "Test description",
                            "status": 1,
                        }
                    ],
                    "total_count": 1,
                }
            )
        )

        # ユーザー詳細の成功レスポンス
        respx.get("https://redmine.example.com/users/1.json").mock(
            return_value=httpx.Response(
                200,
                json={
                    "user": {
                        "id": 1,
                        "login": "jdoe",
                        "firstname": "John",
                        "lastname": "Doe",
                        "mail": "jdoe@example.com",
                        "created_on": "2024-01-01T00:00:00Z",
                    }
                }
            )
        )

        # ユーザー一覧の成功レスポンス
        respx.get("https://redmine.example.com/users.json").mock(
            return_value=httpx.Response(
                200,
                json={
                    "users": [
                        {
                            "id": 1,
                            "login": "jdoe",
                            "firstname": "John",
                            "lastname": "Doe",
                            "mail": "jdoe@example.com",
                        }
                    ],
                    "total_count": 1,
                }
            )
        )

        # 認証エラー
        respx.get("https://redmine.example.com/auth-error.json").mock(
            return_value=httpx.Response(401, json={"error": "Unauthorized"})
        )

        # 権限エラー
        respx.get("https://redmine.example.com/issues/403.json").mock(
            return_value=httpx.Response(403, json={"error": "Forbidden"})
        )

        yield
