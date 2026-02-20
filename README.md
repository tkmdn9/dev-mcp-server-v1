# Redmine MCP Server

Redmine MCP Serverは、Model Context Protocol (MCP)を通じてRedmineのREST APIにアクセスするためのPython製サーバーです。AIエージェント（Claude等）がRedmineのチケット情報を参照できるようにし、プロジェクト管理業務を効率化します。

## Features

- **参照系API**: チケット、プロジェクト、ユーザー情報の取得
- **FastMCP**: 高速なMCPサーバー実装
- **非同期処理**: httpxによる非同期HTTP通信
- **型安全**: Pydanticによるデータバリデーション

## Installation

### Prerequisites

- Python 3.10以上
- uv (推奨) または pip

### Setup

```bash
# プロジェクトのクローン
git clone <repository-url>
cd redmine-mcp-server

# 仮想環境の作成
uv venv

# 依存関係のインストール（仮想環境は自動的にアクティベートされます）
uv pip install -e ".[dev]"
```

## Configuration

`.env`ファイルを作成してRedmine接続情報を設定します：

```bash
# .env.exampleをコピー
cp .env.example .env

# .envファイルを編集
REDMINE_URL=https://your-redmine.example.com
REDMINE_API_KEY=your_api_key_here
REDMINE_VERIFY_SSL=true
REDMINE_TIMEOUT=30
```

### Redmine API Keyの取得方法

1. Redmineにログイン
2. 右上のアカウント設定に移動
3. 「APIアクセスキー」セクションで「表示」をクリック
4. APIキーをコピー

## Usage

### サーバーの起動

#### ステップ1: 仮想環境の作成（初回のみ）

```bash
# プロジェクトディレクトリに移動
cd /path/to/redmine-mcp-server

# 仮想環境を作成
uv venv

# 依存関係をインストール
uv pip install -e ".[dev]"
```

#### ステップ2: 設定ファイルの準備（初回のみ）

```bash
# .env.exampleをコピー
cp .env.example .env

# .envファイルを編集してRedmine接続情報を設定
# REDMINE_URL、REDMINE_API_KEYを設定
```

#### ステップ3: サーバーの起動

**方法1: uvコマンドで起動（推奨）**

```bash
# プロジェクトルートディレクトリで実行
uv run python -m redmine_mcp_server
```

**方法2: 仮想環境を直接使用**

```bash
# 仮想環境をアクティベート
source .venv/bin/activate  # Mac/Linux
# または
.venv\Scripts\activate  # Windows

# サーバーを起動
python -m redmine_mcp_server
```

### サーバーの終了

**Ctrl+C** を押してサーバーを停止します。

```bash
# ターミナルで Ctrl+C を押す
^C
# サーバーが正常に終了します
```

仮想環境をアクティベートしている場合は、以下で非アクティベートできます：

```bash
deactivate
```

### 動作確認

サーバーが正常に起動すると、以下のようなログが表示されます：

```
INFO - Loaded configuration for Redmine: https://your-redmine.example.com/
INFO - Starting Redmine MCP Server...
```

MCPクライアント（Claude Desktop等）から接続して、ツールが使用可能になります。

### MCP Client Configuration

Claude Desktop、Kiro等のMCPクライアント設定ファイルに追加：

**Claude Desktop** (`~/Library/Application Support/Claude/claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "redmine": {
      "command": "uv",
      "args": [
        "--directory",
        "/absolute/path/to/redmine-mcp-server",
        "run",
        "python",
        "-m",
        "redmine_mcp_server"
      ],
      "env": {
        "REDMINE_URL": "http://localhost:3001/",
        "REDMINE_API_KEY": "your_api_key_her"
      }
    }
  }
}
```

## Available Tools

### list_issues

チケット一覧を取得します。

**Parameters:**
- `project_id` (optional): プロジェクトIDでフィルタ
- `status_id` (optional): ステータスIDでフィルタ (`open`/`closed`/`*`)
- `limit` (default: 25): 取得件数
- `offset` (default: 0): オフセット

**Example:**
```
チケット一覧を取得して
```

### get_issue

指定されたIDのチケット詳細を取得します。

**Parameters:**
- `issue_id` (required): チケットID

**Example:**
```
チケット#123の詳細を教えて
```

### list_projects

プロジェクト一覧を取得します。

**Example:**
```
プロジェクト一覧を取得して
```

### get_user

指定されたIDのユーザー情報を取得します。

**Parameters:**
- `user_id` (required): ユーザーID

**Example:**
```
ユーザー#5の情報を教えて
```

### list_users

ユーザー一覧を取得します。

**Example:**
```
ユーザー一覧を取得して
```

## Development

### Running Tests

```bash
# すべてのテストを実行
uv run pytest

# カバレッジ付き
uv run pytest --cov=redmine_mcp_server --cov-report=html

# 詳細出力
uv run pytest -v
```

### Project Structure

```
redmine-mcp-server/
├── src/
│   └── redmine_mcp_server/
│       ├── __init__.py
│       ├── __main__.py      # エントリポイント
│       ├── config.py        # 設定管理
│       ├── client.py        # Redmine APIクライアント
│       └── server.py        # MCPツール定義
├── tests/
│   ├── unit/                # ユニットテスト
│   ├── property/            # プロパティベーステスト
│   └── conftest.py          # 共有フィクスチャ
├── specs/                   # 仕様書
├── .env.example
├── pyproject.toml
└── README.md
```

## Troubleshooting

### Connection Error

```
Error: Connection timeout - Could not reach Redmine server
```

- Redmine URLが正しいか確認
- ネットワーク接続を確認
- ファイアウォール設定を確認

### Authentication Error

```
Error: HTTP 401 - Authentication failed
```

- API Keyが正しいか確認
- API Keyが有効期限内か確認
- Redmineで「REST APIを有効にする」設定がONになっているか確認

### SSL Certificate Error

SSL証明書の検証エラーが発生する場合：

```bash
# .envファイル
REDMINE_VERIFY_SSL=false
```

⚠️ **注意**: SSL検証を無効にするのはセキュリティリスクがあります。開発環境のみでの使用を推奨します。

## Docker Deployment

### Dockerイメージのビルド

```bash
# イメージをビルド
docker build -t redmine-mcp-server .

# コンテナを起動
docker run -d \
  --name redmine-mcp \
  -e REDMINE_URL=https://your-redmine.example.com \
  -e REDMINE_API_KEY=your_api_key_here \
  redmine-mcp-server
```

### Open WebUIとの統合

Open WebUIでMCPサーバーを使用する場合：

1. **docker-compose.ymlの設定**

Open WebUIのdocker-compose.ymlにredmine-mcpサービスを追加：

```yaml
services:
  openwebui:
    image: ghcr.io/open-webui/open-webui:main
    ports:
      - "3111:8080"
    volumes:
      - openwebui:/app/backend/data
    environment:
      - ENABLE_MCP_SERVERS=true

  redmine-mcp:
    build:
      context: /path/to/redmine-mcp-server
      dockerfile: Dockerfile
    environment:
      - REDMINE_URL=${REDMINE_URL}
      - REDMINE_API_KEY=${REDMINE_API_KEY}
      - REDMINE_VERIFY_SSL=true
    restart: unless-stopped
```

2. **.envファイルの作成**

Open WebUIのディレクトリに`.env`ファイルを作成：

```bash
REDMINE_URL=https://your-redmine.example.com
REDMINE_API_KEY=your_api_key_here
```

3. **Open WebUI設定でMCPサーバーを登録**

Open WebUIの管理画面で以下の設定を追加：

- Server Name: `Redmine MCP`
- Connection Type: `stdio`
- Command: `/usr/local/bin/python`
- Args: `["-m", "redmine_mcp_server"]`
- Working Directory: `/app`

4. **起動と確認**

```bash
# コンテナをビルド＆起動
docker-compose up --build -d

# ログを確認
docker-compose logs -f redmine-mcp

# 停止
docker-compose down
```

詳細な統合例は[docker-compose.example.yml](docker-compose.example.yml)を参照してください。

## License

MIT License

## Contributing

プルリクエストを歓迎します。大きな変更の場合は、まずissueを開いて変更内容を議論してください。
