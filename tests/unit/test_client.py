"""Unit tests for Redmine API client."""

import pytest
import httpx
from redmine_mcp_server.client import RedmineClient
from redmine_mcp_server.config import RedmineConfig


@pytest.mark.asyncio
async def test_client_get_issues_success(valid_config, mock_redmine):
    """チケット一覧を正常に取得できる"""
    client = RedmineClient(valid_config)

    result = await client.get_issues()

    assert "issues" in result
    assert result["total_count"] == 2
    assert len(result["issues"]) == 2
    assert result["issues"][0]["subject"] == "Test issue 1"


@pytest.mark.asyncio
async def test_client_get_issues_with_filters(valid_config, mock_redmine):
    """フィルタ付きでチケット一覧を取得できる"""
    client = RedmineClient(valid_config)

    result = await client.get_issues(project_id=1, status_id="open", limit=10, offset=5)

    # モックではフィルタに関わらず同じレスポンスが返る
    assert "issues" in result


@pytest.mark.asyncio
async def test_client_get_issue_success(valid_config, mock_redmine):
    """チケット詳細を正常に取得できる"""
    client = RedmineClient(valid_config)

    result = await client.get_issue(1)

    assert "issue" in result
    assert result["issue"]["id"] == 1
    assert result["issue"]["subject"] == "Test issue"
    assert result["issue"]["description"] == "Test description"
    assert "journals" in result["issue"]
    assert "attachments" in result["issue"]


@pytest.mark.asyncio
async def test_client_get_issue_not_found(valid_config, mock_redmine):
    """存在しないチケットは404エラー"""
    client = RedmineClient(valid_config)

    with pytest.raises(httpx.HTTPStatusError) as exc_info:
        await client.get_issue(999)

    assert exc_info.value.response.status_code == 404


@pytest.mark.asyncio
async def test_client_get_projects_success(valid_config, mock_redmine):
    """プロジェクト一覧を正常に取得できる"""
    client = RedmineClient(valid_config)

    result = await client.get_projects()

    assert "projects" in result
    assert result["total_count"] == 1
    assert len(result["projects"]) == 1
    assert result["projects"][0]["name"] == "Test Project"


@pytest.mark.asyncio
async def test_client_get_user_success(valid_config, mock_redmine):
    """ユーザー詳細を正常に取得できる"""
    client = RedmineClient(valid_config)

    result = await client.get_user(1)

    assert "user" in result
    assert result["user"]["id"] == 1
    assert result["user"]["login"] == "jdoe"
    assert result["user"]["firstname"] == "John"


@pytest.mark.asyncio
async def test_client_get_users_success(valid_config, mock_redmine):
    """ユーザー一覧を正常に取得できる"""
    client = RedmineClient(valid_config)

    result = await client.get_users()

    assert "users" in result
    assert result["total_count"] == 1
    assert len(result["users"]) == 1
    assert result["users"][0]["login"] == "jdoe"


@pytest.mark.asyncio
async def test_client_api_key_header(valid_config):
    """APIキーヘッダーが正しく設定される"""
    client = RedmineClient(valid_config)

    assert "X-Redmine-API-Key" in client.headers
    assert client.headers["X-Redmine-API-Key"] == valid_config.api_key


@pytest.mark.asyncio
async def test_client_base_url(valid_config):
    """ベースURLが正しく設定される"""
    client = RedmineClient(valid_config)

    # 末尾のスラッシュが削除されているか確認
    assert not client.base_url.endswith("/")
    assert client.base_url == "https://redmine.example.com"
