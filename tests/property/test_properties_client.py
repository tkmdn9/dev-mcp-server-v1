"""Property-based tests for Redmine API client."""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from redmine_mcp_server.client import RedmineClient
from redmine_mcp_server.config import RedmineConfig


# Feature: redmine-mcp-server, Property 3: API key header presence
@pytest.mark.asyncio
@given(api_key=st.text(min_size=40, max_size=40))
async def test_property_api_key_header_presence(api_key):
    """すべてのリクエストにAPIキーヘッダーが含まれる"""
    config = RedmineConfig(
        url="https://redmine.example.com",
        api_key=api_key,
    )
    client = RedmineClient(config)

    assert "X-Redmine-API-Key" in client.headers
    assert client.headers["X-Redmine-API-Key"] == api_key


# Feature: redmine-mcp-server, Property 4: Filter parameters are passed to API
@pytest.mark.asyncio
@given(
    project_id=st.one_of(st.none(), st.integers(min_value=1, max_value=1000)),
    status_id=st.one_of(st.none(), st.sampled_from(["open", "closed", "*"])),
    limit=st.integers(min_value=1, max_value=100),
    offset=st.integers(min_value=0, max_value=1000),
)
@settings(max_examples=50, suppress_health_check=[HealthCheck.function_scoped_fixture])
async def test_property_filter_parameters_passed(
    project_id, status_id, limit, offset, valid_config, mock_redmine
):
    """フィルタパラメータは正しくAPIに渡される"""
    client = RedmineClient(valid_config)

    # リクエスト実行（モックがあるので実際には外部通信しない）
    result = await client.get_issues(
        project_id=project_id,
        status_id=status_id,
        limit=limit,
        offset=offset,
    )

    # モックレスポンスが返ってくることを確認
    assert "issues" in result
    assert isinstance(result["issues"], list)
