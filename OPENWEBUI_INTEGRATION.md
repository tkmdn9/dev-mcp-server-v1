# Open WebUI Integration Guide

## Open WebUIでRedmine MCPサーバーを使用する

### セットアップ手順

#### 1. Redmine MCP Serverの準備

```bash
# Redmine MCPプロジェクトディレクトリに移動
cd /path/to/redmine-mcp-server

# .envファイルを作成（必要に応じて）
cp .env.example .env

# .envファイルを編集してRedmine接続情報を設定
# REDMINE_URL=https://your-redmine.example.com
# REDMINE_API_KEY=your_api_key_here
```

#### 2. Open WebUIのdocker-compose.ymlを編集

Open WebUIがインストールされているディレクトリで、`docker-compose.yml`にredmine-mcpサービスを追加：

```yaml
version: "3.8"

services:
  openwebui:
    image: ghcr.io/open-webui/open-webui:main
    ports:
      - "3111:8080"
    volumes:
      - openwebui:/app/backend/data
    environment:
      - ENABLE_MCP_SERVERS=true

  # 既存のplaywright-mcpなど...

  # Redmine MCPサーバーを追加
  redmine-mcp:
    build:
      context: /absolute/path/to/redmine-mcp-server
      dockerfile: Dockerfile
    environment:
      - REDMINE_URL=${REDMINE_URL}
      - REDMINE_API_KEY=${REDMINE_API_KEY}
      - REDMINE_VERIFY_SSL=${REDMINE_VERIFY_SSL:-true}
      - REDMINE_TIMEOUT=${REDMINE_TIMEOUT:-30}
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "python", "-c", "import sys; sys.exit(0)"]
      interval: 30s
      timeout: 3s
      retries: 3

volumes:
  openwebui:
```

#### 3. Open WebUIディレクトリに.envファイルを作成

```bash
cd /path/to/openwebui
cat > .env << EOF
REDMINE_URL=https://your-redmine.example.com
REDMINE_API_KEY=your_40_character_api_key_here
REDMINE_VERIFY_SSL=true
REDMINE_TIMEOUT=30
EOF
```

#### 4. コンテナを起動

```bash
# Open WebUIディレクトリで実行
cd /path/to/openwebui

# コンテナをビルド＆起動
docker-compose up --build -d

# ログを確認
docker-compose logs -f redmine-mcp
```

#### 5. Open WebUIでMCPサーバーを設定

1. ブラウザで `http://localhost:3111` にアクセス
2. 管理画面にログイン
3. Settings → MCP Servers に移動
4. 新しいMCPサーバーを追加：
   - **Name**: `Redmine MCP`
   - **Type**: `stdio`
   - **Command**: `docker`
   - **Args**: `["exec", "-i", "redmine-mcp", "python", "-m", "redmine_mcp_server"]`

または、Open WebUIの設定ファイル（通常は`~/.config/open-webui/config.json`）に直接追加：

```json
{
  "mcp_servers": {
    "redmine": {
      "command": "docker",
      "args": ["exec", "-i", "redmine-mcp", "python", "-m", "redmine_mcp_server"]
    }
  }
}
```

#### 6. 動作確認

Open WebUIのチャットで以下のように質問してみてください：

- "Redmineのチケット一覧を取得して"
- "チケット#123の詳細を教えて"
- "プロジェクト一覧を表示して"

### トラブルシューティング

#### コンテナが起動しない

```bash
# ログを確認
docker-compose logs redmine-mcp

# コンテナの状態を確認
docker-compose ps

# コンテナ内で直接テスト
docker exec -it redmine-mcp python -c "from redmine_mcp_server.config import RedmineConfig; print(RedmineConfig.from_env())"
```

#### 接続エラー

1. .envファイルの設定を確認
2. Redmine URLとAPI Keyが正しいか確認
3. RedmineサーバーがDockerコンテナからアクセス可能か確認

```bash
# コンテナからRedmineへの接続テスト
docker exec -it redmine-mcp curl -I $REDMINE_URL
```

#### SSL証明書エラー

開発環境で自己署名証明書を使用している場合：

```bash
# .envファイルに追加
REDMINE_VERIFY_SSL=false
```

### 停止と削除

```bash
# コンテナを停止
docker-compose stop redmine-mcp

# コンテナを削除
docker-compose down redmine-mcp

# イメージも含めて削除
docker-compose down --rmi local
```
