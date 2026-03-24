# Configuration

## Environment Variables

| 环境变量 | 说明 | 是否必需 | 默认值 |
| --- | --- | --- | --- |
| `FEISHU_APP_ID` | 飞书应用 ID | 必需 | - |
| `FEISHU_APP_SECRET` | 飞书应用密钥 | 必需 | - |
| `FEISHU_DEFAULT_RECEIVE_ID` | 默认接收者 ID | 可选 | - |
| `FEISHU_DEFAULT_TEMPLATE_ID` | 默认消息模板 ID | 可选 | - |
| `FEISHU_RECEIVE_ID_TYPE` | 接收者 ID 类型 | 可选 | `open_id` |
| `FEISHU_TEMPLATE_VERSION` | 模板版本 | 可选 | `1.0.0` |

## Supported Clients

- Claude Code
- Cline (VS Code)
- OpenCode
- Crush
- Roo Code, Kilo Code 等其它支持 MCP 协议的客户端

## Installation

### Method 1: Command Line (Claude Code)

```bash
claude mcp add feishu-notifier \
  --type stdio \
  --command python3 \
  --arg /absolute/path/to/feishu-notifier-mcp/skill/feishu-notifier/scripts/server.py \
  --env FEISHU_APP_ID=cli_xxx \
  --env FEISHU_APP_SECRET=xxx \
  --env FEISHU_DEFAULT_RECEIVE_ID=ou_xxx \
  --env FEISHU_DEFAULT_TEMPLATE_ID=AA_xxx
```

### Method 2: Manual Configuration

#### Claude Code (TOML format)

Edit `~/.claude.json` or your project's `.claude.json`:

```toml
[mcp_servers.feishu-notifier]
type = "stdio"
command = "python3"
args = ["/absolute/path/to/feishu-notifier-mcp/skill/feishu-notifier/scripts/server.py"]

[mcp_servers.feishu-notifier.env]
FEISHU_APP_ID = "cli_xxx"
FEISHU_APP_SECRET = "xxx"
FEISHU_DEFAULT_RECEIVE_ID = "ou_xxx"
FEISHU_DEFAULT_TEMPLATE_ID = "AA_xxx"
FEISHU_RECEIVE_ID_TYPE = "open_id"
FEISHU_TEMPLATE_VERSION = "1.0.0"
```

#### Claude Code (JSON format)

Edit `~/.claude.json`:

```json
{
  "mcpServers": {
    "feishu-notifier": {
      "type": "stdio",
      "command": "python3",
      "args": ["/absolute/path/to/feishu-notifier-mcp/skill/feishu-notifier/scripts/server.py"],
      "env": {
        "FEISHU_APP_ID": "cli_xxx",
        "FEISHU_APP_SECRET": "xxx",
        "FEISHU_DEFAULT_RECEIVE_ID": "ou_xxx",
        "FEISHU_DEFAULT_TEMPLATE_ID": "AA_xxx",
        "FEISHU_RECEIVE_ID_TYPE": "open_id",
        "FEISHU_TEMPLATE_VERSION": "1.0.0"
      }
    }
  }
}
```

#### Cline (VS Code)

In VS Code settings, add MCP server configuration:

```json
{
  "mcpServers": {
    "feishu-notifier": {
      "type": "stdio",
      "command": "python3",
      "args": ["/absolute/path/to/feishu-notifier-mcp/skill/feishu-notifier/scripts/server.py"],
      "env": {
        "FEISHU_APP_ID": "cli_xxx",
        "FEISHU_APP_SECRET": "xxx",
        "FEISHU_DEFAULT_RECEIVE_ID": "ou_xxx",
        "FEISHU_DEFAULT_TEMPLATE_ID": "AA_xxx"
      }
    }
  }
}
```

#### OpenCode

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "feishu-notifier": {
      "type": "local",
      "command": ["python3", "/absolute/path/to/feishu-notifier-mcp/skill/feishu-notifier/scripts/server.py"],
      "environment": {
        "FEISHU_APP_ID": "cli_xxx",
        "FEISHU_APP_SECRET": "xxx",
        "FEISHU_DEFAULT_RECEIVE_ID": "ou_xxx",
        "FEISHU_DEFAULT_TEMPLATE_ID": "AA_xxx"
      }
    }
  }
}
```

#### Crush

```json
{
  "$schema": "https://charm.land/crush.json",
  "mcp": {
    "feishu-notifier": {
      "type": "stdio",
      "command": "python3",
      "args": ["/absolute/path/to/feishu-notifier-mcp/skill/feishu-notifier/scripts/server.py"],
      "env": {
        "FEISHU_APP_ID": "cli_xxx",
        "FEISHU_APP_SECRET": "xxx",
        "FEISHU_DEFAULT_RECEIVE_ID": "ou_xxx",
        "FEISHU_DEFAULT_TEMPLATE_ID": "AA_xxx"
      }
    }
  }
}
```

#### Other MCP Clients (Generic JSON)

For Roo Code, Kilo Code, and other MCP-compatible clients:

```json
{
  "mcpServers": {
    "feishu-notifier": {
      "type": "stdio",
      "command": "python3",
      "args": ["/absolute/path/to/feishu-notifier-mcp/skill/feishu-notifier/scripts/server.py"],
      "env": {
        "FEISHU_APP_ID": "cli_xxx",
        "FEISHU_APP_SECRET": "xxx",
        "FEISHU_DEFAULT_RECEIVE_ID": "ou_xxx",
        "FEISHU_DEFAULT_TEMPLATE_ID": "AA_xxx"
      }
    }
  }
}
```

## Installing the Skill

Symlink the skill to your AI assistant:

**Claude Code:**
```bash
ln -s "/absolute/path/to/feishu-notifier-mcp/skill/feishu-notifier" "$HOME/.claude/skills/feishu-notifier"
```

Then restart your AI assistant.

## Remote MCP Configuration (Optional)

If you host this behind your own HTTP gateway:

```json
{
  "mcpServers": {
    "feishu-notifier": {
      "type": "http",
      "url": "https://example.com/mcp/feishu-notifier",
      "headers": {
        "Authorization": "Bearer your_api_key"
      }
    }
  }
}
```

## Why Env-Based Auth

The server authenticates to Feishu directly:

- App credentials stay in the MCP server environment
- A temporary `tenant_access_token` is obtained on each send
- The token is never stored or logged

## Troubleshooting

### Missing `FEISHU_APP_ID` or `FEISHU_APP_SECRET`

The tool fails immediately with a clear error message. Add those values to your MCP configuration's `env` section.

### Missing `receive_id` or `template_id`

Either:
- Set `FEISHU_DEFAULT_RECEIVE_ID` and `FEISHU_DEFAULT_TEMPLATE_ID` in environment, or
- Pass `receive_id` and `template_id` in the tool call

### Feishu API failure

The server returns the raw Feishu error as an MCP tool error. Fix the underlying credential, template, or target issue.
