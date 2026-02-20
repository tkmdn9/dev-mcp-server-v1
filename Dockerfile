FROM python:3.11-slim

WORKDIR /app

# uvをインストール
RUN pip install --no-cache-dir uv

# プロジェクトファイルをコピー
COPY pyproject.toml .
COPY src/ ./src/

# 依存関係をインストール
RUN uv pip install --system -e .

# ポートを公開
EXPOSE 8932

# ヘルスチェック
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import sys; sys.exit(0)"

# サーバーを起動
CMD ["python", "-m", "redmine_mcp_server"]
