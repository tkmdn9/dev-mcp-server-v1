"""Redmine API client for HTTP communication."""

import logging
from typing import Dict, Any, Optional
import httpx
from redmine_mcp_server.config import RedmineConfig

logger = logging.getLogger(__name__)


class RedmineClient:
    """Redmine API クライアント"""

    def __init__(self, config: RedmineConfig):
        self.config = config
        self.base_url = str(config.url).rstrip("/")
        self.headers = {
            "X-Redmine-API-Key": config.api_key,
            "Content-Type": "application/json",
        }

    async def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        json_data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """共通リクエストメソッド"""
        url = f"{self.base_url}{endpoint}"

        try:
            async with httpx.AsyncClient(
                verify=self.config.verify_ssl, timeout=self.config.timeout
            ) as client:
                response = await client.request(
                    method=method,
                    url=url,
                    headers=self.headers,
                    params=params,
                    json=json_data,
                )
                response.raise_for_status()
                return response.json()

        except httpx.HTTPStatusError as e:
            logger.error(
                f"HTTP error {e.response.status_code} for {method} {url}: {e.response.text}"
            )
            raise

        except httpx.ConnectError as e:
            logger.error(f"Connection error for {method} {url}: {str(e)}")
            raise

        except httpx.TimeoutException as e:
            logger.error(f"Timeout for {method} {url}: {str(e)}")
            raise

        except Exception as e:
            logger.error(f"Unexpected error for {method} {url}: {str(e)}")
            raise

    async def get_issues(
        self,
        project_id: Optional[int] = None,
        status_id: Optional[str] = None,
        limit: int = 25,
        offset: int = 0,
    ) -> Dict[str, Any]:
        """チケット一覧を取得"""
        params: Dict[str, Any] = {"limit": limit, "offset": offset}
        
        if project_id is not None:
            params["project_id"] = project_id
        if status_id is not None:
            params["status_id"] = status_id

        return await self._request("GET", "/issues.json", params=params)

    async def get_issue(self, issue_id: int) -> Dict[str, Any]:
        """チケット詳細を取得"""
        return await self._request(
            "GET",
            f"/issues/{issue_id}.json",
            params={"include": "journals,attachments"},
        )

    async def get_projects(self) -> Dict[str, Any]:
        """プロジェクト一覧を取得"""
        return await self._request("GET", "/projects.json")

    async def get_user(self, user_id: int) -> Dict[str, Any]:
        """ユーザー詳細を取得"""
        return await self._request("GET", f"/users/{user_id}.json")

    async def get_users(self) -> Dict[str, Any]:
        """ユーザー一覧を取得"""
        return await self._request("GET", "/users.json")
