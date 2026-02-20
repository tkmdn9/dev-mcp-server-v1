"""Main entry point for Redmine MCP Server."""

import logging
import sys
from redmine_mcp_server.config import RedmineConfig
from redmine_mcp_server.client import RedmineClient
from redmine_mcp_server.server import mcp
import redmine_mcp_server.server as server_module

logger = logging.getLogger(__name__)


def main():
    """メインエントリポイント"""
    # ロギング設定
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    try:
        # 設定読み込み
        config = RedmineConfig.from_env()
        logger.info(f"Loaded configuration for Redmine: {config.url}")

        if not config.verify_ssl:
            logger.warning(
                "SSL verification is disabled - this is insecure! "
                "Only use this in development environments."
            )

        # グローバルクライアント初期化
        server_module.redmine_client = RedmineClient(config)
        logger.info("Redmine client initialized")

        # MCPサーバー起動（同期的に呼び出す - 内部でasyncioを実行）
        logger.info("Starting Redmine MCP Server...")
        mcp.run()

    except KeyError as e:
        logger.error(f"Missing required environment variable: {e}")
        sys.exit(1)

    except Exception as e:
        logger.error(f"Failed to start server: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
