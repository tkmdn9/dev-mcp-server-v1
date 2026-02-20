"""Unit tests for MCP tools."""

import pytest
import json
from redmine_mcp_server.server import (
    list_issues,
    get_issue,
    list_projects,
    get_user,
    list_users,
)
from redmine_mcp_server.client import RedmineClient
import redmine_mcp_server.server as server_module


@pytest.mark.asyncio
async def test_list_issues_success(valid_config, mock_redmine):
    """list_issuesツールが正常に動作する"""
    server_module.redmine_client = RedmineClient(valid_config)

    result = await list_issues()

    # JSON文字列が返される
    assert isinstance(result, str)
    data = json.loads(result)
    assert "issues" in data
    assert len(data["issues"]) == 2


@pytest.mark.asyncio
async def test_list_issues_with_filters(valid_config, mock_redmine):
    """list_issuesツールがフィルタ付きで動作する"""
    server_module.redmine_client = RedmineClient(valid_config)

    result = await list_issues(project_id=1, status_id="open", limit=10)

    assert isinstance(result, str)
    data = json.loads(result)
    assert "issues" in data


@pytest.mark.asyncio
async def test_list_issues_client_not_initialized():
    """クライアント未初期化時はエラーを返す"""
    server_module.redmine_client = None

    result = await list_issues()

    assert "Error" in result
    assert "not initialized" in result


@pytest.mark.asyncio
async def test_get_issue_success(valid_config, mock_redmine):
    """get_issueツールが正常に動作する"""
    server_module.redmine_client = RedmineClient(valid_config)

    result = await get_issue(1)

    assert isinstance(result, str)
    data = json.loads(result)
    assert "issue" in data
    assert data["issue"]["id"] == 1


@pytest.mark.asyncio
async def test_get_issue_not_found(valid_config, mock_redmine):
    """存在しないチケットに対してエラーメッセージを返す"""
    server_module.redmine_client = RedmineClient(valid_config)

    result = await get_issue(999)

    assert "Error" in result
    assert "not found" in result
    assert "999" in result


@pytest.mark.asyncio
async def test_list_projects_success(valid_config, mock_redmine):
    """list_projectsツールが正常に動作する"""
    server_module.redmine_client = RedmineClient(valid_config)

    result = await list_projects()

    assert isinstance(result, str)
    data = json.loads(result)
    assert "projects" in data
    assert len(data["projects"]) == 1


@pytest.mark.asyncio
async def test_get_user_success(valid_config, mock_redmine):
    """get_userツールが正常に動作する"""
    server_module.redmine_client = RedmineClient(valid_config)

    result = await get_user(1)

    assert isinstance(result, str)
    data = json.loads(result)
    assert "user" in data
    assert data["user"]["id"] == 1


@pytest.mark.asyncio
async def test_list_users_success(valid_config, mock_redmine):
    """list_usersツールが正常に動作する"""
    server_module.redmine_client = RedmineClient(valid_config)

    result = await list_users()

    assert isinstance(result, str)
    data = json.loads(result)
    assert "users" in data
    assert len(data["users"]) == 1


@pytest.mark.asyncio
async def test_json_serialization(valid_config, mock_redmine):
    """JSON形式でのレスポンスが正しくパースできる"""
    server_module.redmine_client = RedmineClient(valid_config)

    result = await list_issues()

    # JSON文字列をパース
    data = json.loads(result)
    
    # ラウンドトリップできることを確認
    json_str = json.dumps(data)
    reparsed = json.loads(json_str)
    
    assert reparsed == data
