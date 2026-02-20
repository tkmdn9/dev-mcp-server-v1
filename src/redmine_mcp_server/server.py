"""MCP server implementation with tools for Redmine API."""

import json
import logging
from typing import Optional
import httpx
from mcp.server.fastmcp import FastMCP
from redmine_mcp_server.client import RedmineClient

logger = logging.getLogger(__name__)

# サーバーインスタンス作成
mcp = FastMCP("redmine")

# グローバルクライアント（初期化時に設定）
redmine_client: Optional[RedmineClient] = None


@mcp.tool()
async def list_issues(
    project_id: Optional[int] = None,
    status_id: Optional[str] = None,
    limit: int = 25,
    offset: int = 0,
) -> str:
    """
    Redmineからチケット一覧を取得します。
    
    Args:
        project_id: プロジェクトIDでフィルタ（オプション）
        status_id: ステータスIDでフィルタ（オプション、'open'/'closed'/'*'）
        limit: 取得件数（デフォルト: 25、最大: 100）
        offset: オフセット（デフォルト: 0）
    
    Returns:
        チケット一覧のJSON文字列
    """
    if redmine_client is None:
        return "Error: Redmine client not initialized"
    
    try:
        result = await redmine_client.get_issues(
            project_id=project_id,
            status_id=status_id,
            limit=limit,
            offset=offset,
        )
        return json.dumps(result, ensure_ascii=False, indent=2)
    
    except httpx.HTTPStatusError as e:
        logger.error(f"HTTP error in list_issues: {e.response.status_code}")
        return f"Error: HTTP {e.response.status_code} - {e.response.text}"
    
    except httpx.ConnectError:
        logger.error("Connection error in list_issues")
        return "Error: Connection timeout - Could not reach Redmine server"
    
    except Exception as e:
        logger.error(f"Unexpected error in list_issues: {str(e)}")
        return f"Error: {str(e)}"


@mcp.tool()
async def get_issue(issue_id: int) -> str:
    """
    指定されたIDのチケット詳細を取得します。
    
    Args:
        issue_id: チケットID（正の整数）
    
    Returns:
        チケット詳細のJSON文字列
    """
    if redmine_client is None:
        return "Error: Redmine client not initialized"
    
    try:
        result = await redmine_client.get_issue(issue_id)
        return json.dumps(result, ensure_ascii=False, indent=2)
    
    except httpx.HTTPStatusError as e:
        logger.error(f"HTTP error in get_issue: {e.response.status_code}")
        if e.response.status_code == 404:
            return f"Error: Issue #{issue_id} not found"
        elif e.response.status_code == 403:
            return f"Error: Permission denied for issue #{issue_id}"
        return f"Error: HTTP {e.response.status_code} - {e.response.text}"
    
    except httpx.ConnectError:
        logger.error("Connection error in get_issue")
        return "Error: Connection timeout - Could not reach Redmine server"
    
    except Exception as e:
        logger.error(f"Unexpected error in get_issue: {str(e)}")
        return f"Error: {str(e)}"


@mcp.tool()
async def list_projects() -> str:
    """
    Redmineからプロジェクト一覧を取得します。
    
    Returns:
        プロジェクト一覧のJSON文字列
    """
    if redmine_client is None:
        return "Error: Redmine client not initialized"
    
    try:
        result = await redmine_client.get_projects()
        return json.dumps(result, ensure_ascii=False, indent=2)
    
    except httpx.HTTPStatusError as e:
        logger.error(f"HTTP error in list_projects: {e.response.status_code}")
        return f"Error: HTTP {e.response.status_code} - {e.response.text}"
    
    except httpx.ConnectError:
        logger.error("Connection error in list_projects")
        return "Error: Connection timeout - Could not reach Redmine server"
    
    except Exception as e:
        logger.error(f"Unexpected error in list_projects: {str(e)}")
        return f"Error: {str(e)}"


@mcp.tool()
async def get_user(user_id: int) -> str:
    """
    指定されたIDのユーザー情報を取得します。
    
    Args:
        user_id: ユーザーID（正の整数）
    
    Returns:
        ユーザー情報のJSON文字列
    """
    if redmine_client is None:
        return "Error: Redmine client not initialized"
    
    try:
        result = await redmine_client.get_user(user_id)
        return json.dumps(result, ensure_ascii=False, indent=2)
    
    except httpx.HTTPStatusError as e:
        logger.error(f"HTTP error in get_user: {e.response.status_code}")
        if e.response.status_code == 404:
            return f"Error: User #{user_id} not found"
        return f"Error: HTTP {e.response.status_code} - {e.response.text}"
    
    except httpx.ConnectError:
        logger.error("Connection error in get_user")
        return "Error: Connection timeout - Could not reach Redmine server"
    
    except Exception as e:
        logger.error(f"Unexpected error in get_user: {str(e)}")
        return f"Error: {str(e)}"


@mcp.tool()
async def list_users() -> str:
    """
    Redmineからユーザー一覧を取得します。
    
    Returns:
        ユーザー一覧のJSON文字列
    """
    if redmine_client is None:
        return "Error: Redmine client not initialized"
    
    try:
        result = await redmine_client.get_users()
        return json.dumps(result, ensure_ascii=False, indent=2)
    
    except httpx.HTTPStatusError as e:
        logger.error(f"HTTP error in list_users: {e.response.status_code}")
        return f"Error: HTTP {e.response.status_code} - {e.response.text}"
    
    except httpx.ConnectError:
        logger.error("Connection error in list_users")
        return "Error: Connection timeout - Could not reach Redmine server"
    
    except Exception as e:
        logger.error(f"Unexpected error in list_users: {str(e)}")
        return f"Error: {str(e)}"
